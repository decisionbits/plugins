#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 1: el seguimiento los lista (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

1. El seguimiento los lista (esencial). Dado un repositorio de «Repositorios» con pull requests abiertos hacia su rama
   principal hechos por un bot (cuenta de tipo Bot o terminada en «[bot]»), cuando corre el seguimiento, entonces su
   entrada lleva, después de «Evals» (o de «Escenarios aprobados» si no hay evals), un bloque «**Bots y alertas:**» con
   una línea por repositorio en el orden de «Repositorios»: «2 pull requests de bots abiertos, el más antiguo #201 de
   hace 9 días» o «ninguno abierto». Usa la lista de pull requests que ya lee: no pide nada más a GitHub para esto.

How: follow_up.py --save against P97's fake GitHub with two repositories: `muestra/portal` with two open pull requests
by bots (#21 by «dependabot[bot]», type Bot, created 9 days ago; #22 by «renovate» of type Bot, 2 days ago), one open
by a person and one merged by a bot; `muestra/api` with none. The newest entry has «**Bots y alertas:**» once, as the
next «**…**» after «**Escenarios aprobados:**», and its lines begin «`muestra/portal` — 2 pull requests de bots
abiertos, el más antiguo #21 de hace 9 días» and «`muestra/api` — ninguno abierto», in that order. With a step 5 that
declares «Evals:», the block comes right after «**Evals:**». No request to GitHub has «pulls» in its path other than
the list (and, as before, each merged pull request's «merged_by»). With one open, «1 pull request de bot abierto, #21
de hace 9 días».
This file also keeps what P114's tests share: the other P114_* import it.
Usage, from the repository root: python3 -I tests/acceptance/P114_follow_up_lists_them.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import datetime, re  # noqa: E402

BLOCK = "**Bots y alertas:**"
SCEN = "**Escenarios aprobados:**"
EVALS = "**Evals:**"
CONFIG = "ventas/portal/entregables/configuracion.md"


def ago(days, hour=10):
    """An ISO time «days» days before now (UTC), as GitHub writes it."""
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    return t.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def pr(n, title, created_days, user="luis", typ="User", merged_days=None, state=None, body=""):
    """A pull request to the default branch: open unless merged_days (merged then) or state «closed»."""
    merged = ago(merged_days, 12) if merged_days is not None else None
    p = G.pr(n, title, merged, state=state or ("closed" if merged else "open"), user=user, typ=typ)
    p["created_at"], p["body"] = ago(created_days), body
    return p


def bot(n, title, created_days, **kw):
    return pr(n, title, created_days, user="dependabot[bot]", typ="Bot", **kw)


PORTAL_PULLS = [bot(21, "Bump actions/checkout from 6 to 7", 9), pr(22, "Bump node", 2, user="renovate", typ="Bot"),
                pr(23, "P01 · Lista", 1), bot(24, "Bump x", 30, merged_days=20)]


def repository(repo, pulls=(), alerts=None):
    """P93's repository with the kit's CLAUDE.md and control, these pull requests (who merged each: «ana») and, if given,
    the answer of its Dependabot alerts (a list, or a K.Refusal)."""
    merged = {p["number"]: "ana" for p in pulls if p.get("merged_at")}
    r = K.repository(repo, K.claude_md(), S.control_in("tests/acceptance"), pulls=list(pulls), merged_by=merged)
    if alerts is not None:
        r[f"repos/{repo}/dependabot/alerts"] = alerts
    return r


def run(repos, step5=None, previous=None, save=True):
    """follow_up.py over P81's root with these repositories (in order) and, with step5, a configuracion.md whose step 5
    says it. (code, output, the saved text or None, the fake GitHub)."""
    routes = {}
    for r in repos.values():
        routes.update(r)
    gh = K.KitGitHub(routes)
    extra = {"ventas/portal/proyecto.md": K.project_with(list(repos))}
    if step5 is not None:
        extra[CONFIG] = H.configuration(step5)
    root = G.follow_up_root(previous, extra=extra)
    rc, out, err, ran, asked = G.follow_up(root, api=gh.url, save=save)
    f = root / G.FOLLOW_UP_PATH
    return rc, out + err, (f.read_text(encoding="utf-8") if f.is_file() else None), gh


def block(text):
    """The newest entry's block «**Bots y alertas:**» as [(repo, its line after «— », [sub-lines])], or None."""
    e = S.newest(text or "")
    i = e.find(BLOCK)
    if i < 0:
        return None
    out = []
    for l in e[i + len(BLOCK):].split("\n")[1:]:
        if l.startswith("**") or l.startswith("## "):
            break
        if not l.strip():
            continue
        m = re.match(r"^-\s+`([^`]+)`\s+—\s+(.*?)\s*$", l)
        if m:
            out.append((m.group(1), m.group(2).rstrip("."), []))
        elif out and re.match(r"^\s+[-*]\s+", l):
            out[-1][2].append(re.sub(r"^\s+[-*]\s+", "", l).rstrip(" ."))
    return out


def next_heading(text, after):
    e = S.newest(text or "")
    i = e.find(after)
    m = re.search(r"(?m)^\*\*[^*\n]+\*\*", e[i + len(after):]) if i >= 0 else None
    return m.group(0) if m else None


def saved(what, rc, out, text, problems):
    if rc != 0 or text is None:
        problems.append(f"{what}: follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
        return False
    if block(text) is None:
        problems.append(f"{what}: the entry has no block «{BLOCK}»: {G.short(S.newest(text), 300)}")
        return False
    return True


def scenarios(rep):
    problems = []
    repos = {"muestra/portal": repository("muestra/portal", PORTAL_PULLS), "muestra/api": repository("muestra/api")}
    rc, out, text, gh = run(repos)
    if saved("two repositories", rc, out, text, problems):
        if S.newest(text).count(BLOCK) != 1:
            problems.append(f"the entry has «{BLOCK}» {S.newest(text).count(BLOCK)} times")
        if next_heading(text, SCEN) != BLOCK:
            problems.append(f"the block after «{SCEN}» is «{next_heading(text, SCEN)}», not «{BLOCK}»")
        b = block(text)
        if [r for r, _, _ in b] != list(repos):
            problems.append(f"the block's repositories are {[r for r, _, _ in b]}, not {list(repos)}")
        lines = {r: l for r, l, _ in b}
        want = "2 pull requests de bots abiertos, el más antiguo #21 de hace 9 días"
        if not (lines.get("muestra/portal") or "").startswith(want):
            problems.append(f"the line of muestra/portal is «{lines.get('muestra/portal')}», not «{want} …»")
        if not (lines.get("muestra/api") or "").startswith("ninguno abierto"):
            problems.append(f"the line of muestra/api is «{lines.get('muestra/api')}», not «ninguno abierto …»")
        extra = [p for p, _ in gh.requests if "/pulls" in p and not re.search(r"/pulls(\?|$)|/pulls/\d+(\?|$)", p)]
        if extra:
            problems.append(f"the follow-up asked GitHub for more than the list of pull requests: {extra[:3]}")
    rc, out, text, gh = run({"muestra/portal": repository("muestra/portal", [bot(21, "Bump y", 9)])})
    if saved("one open", rc, out, text, problems):
        got = block(text)[0][1]
        if not got.startswith("1 pull request de bot abierto, #21 de hace 9 días"):
            problems.append(f"with one open, the line is «{got}»")
    step5 = f"{H.ONLY_COMMENTS}; Evals: `tests/evals` antes del sí; no bloquean"
    rc, out, text, gh = run({"muestra/portal": repository("muestra/portal", PORTAL_PULLS)}, step5=step5)
    if saved("with evals", rc, out, text, problems) and next_heading(text, EVALS) != BLOCK:
        problems.append(f"with «Evals:» in step 5, the block after «{EVALS}» is «{next_heading(text, EVALS)}», not «{BLOCK}»")
    rep.escenario("El seguimiento los lista (esencial)", problems)


if __name__ == "__main__":   # the other P114_* import what they share from here
    flow.principal("P114", scenarios)
