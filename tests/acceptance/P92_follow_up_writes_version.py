#!/usr/bin/env python3
"""P92 · The follow-up writes each piece's version (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06,
«Sí, los dos», decisionbits-product/plugin#2026-12-06-4).

4. (esencial) The follow-up writes each piece's version. Given a piece delivered by a merged pull request titled
   «P81 + P91 · 2.2.0», when `follow_up.py` writes its entry, then the piece's row carries «2.2.0» in a new column
   «Versión», after «Pull request».

How it is called (decided in the scenarios' brief): follow_up.py <root> <area/project> --asked-by "<Name>" --save, as P81
runs it (P81_never_gh.py: the fake GitHub at DECISIONBITS_GITHUB_API, a fake `gh` that must not run, no token), over
P81's sample root (the plan's pieces P01 to P04, no releases: merging publishes). The pull requests are this test's:
«P01 + P02 · 2.2.0» merged, which delivers both; «P03 · Pedido · 2.1.0» merged and, later, «P03 · Pedido, arreglo ·
2.2.1» merged (the newest merged pull request that names the piece gives its version); P04 with nothing. The saved
entry's table is `| Pieza | Estado | Pull request | Versión |`, and the rows say P01 and P02 «entregada» «2.2.0», P03
«entregada» «2.2.1», P04 «pendiente» «—»; the «Pull request» column keeps what it says today (P01 «muestra/portal#1»).

This file also keeps what P92's script-side tests share (how follow_up.py is run against pull requests of their own, how
the saved table is read, and how context_core.dev_view is imported inside a test): the other P92_* import it. How each
scenario is read is in SUMMARY.md.
Usage, from the repository root: python3 -I tests/acceptance/P92_follow_up_writes_version.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P81_never_gh as G  # noqa: E402  (the fake GitHub, the sample root and how follow_up.py is run)
import re  # noqa: E402

REPO = G.REPO
CONTEXT_CORE = REPO / "plugins" / "decisionbits-local" / "lib"
HEADER = ["Pieza", "Estado", "Pull request", "Versión"]
# 2.2.5 (P97, scenario 6, approved by Juanjo Jiménez-Alfaro on 2026-12-07): the table gains «Escenarios» after «Versión»;
# the check narrows to the first four columns being these, with «Escenarios» as the only fifth allowed
# 2.3.0 (P109, scenario 10): the table gains «Verificación» after «Escenarios»; the check narrows once more, to that
# sixth column as the only one allowed after them
HEADERS = (HEADER, HEADER + ["Escenarios"], HEADER + ["Escenarios", "Verificación"])
NONE = "—"
ID = r"[A-Za-z]+\d+[A-Za-z]?"


def merged(n, title, when):
    """A merged pull request (closed, merged_at «when»; created_at the same, so newer by both)."""
    p = G.pr(n, title, when)
    p["created_at"] = when
    return p


def opened(n, title, when="2026-11-25T10:00:00Z"):
    p = G.pr(n, title, state="open")
    p["created_at"] = when
    return p


def closed(n, title, when="2026-11-25T10:00:00Z"):
    """Closed without merging."""
    p = G.pr(n, title, None)
    p["created_at"] = when
    return p


def run_follow_up(pulls, previous=None):
    """follow_up.py --save over P81's sample root against a fake GitHub that answers these pull requests (each merged
    one with who merged it, so that nothing is left unread). Returns (code, stdout, stderr, root, the saved text or
    None, the fake GitHub)."""
    who = {p["number"]: "ana" for p in pulls if p.get("merged_at")}
    gh = G.FakeGitHub(G.routes(pulls=pulls, merged_by=who))
    r = G.follow_up_root(previous)
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url)
    if ran:
        out += f"\n(a `gh` process was started: «{asked[:120]}»)"
    f = r / G.FOLLOW_UP_PATH
    return rc, out, err, r, (f.read_text(encoding="utf-8") if f.is_file() else None), gh


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def pieces_table(text):
    """(the header's cells, {piece: its row's cells}, [every row's cells]) of the table «| Pieza | …» of the newest entry
    of a follow-up; (None, {}, []) without one."""
    lines = (text or "").split("\n")
    first = next((i for i, l in enumerate(lines) if re.match(r"^##\s+\d{4}-\d{2}-\d{2}", l)), None)
    if first is None:
        return None, {}, []
    for i in range(first, len(lines)):
        if lines[i].startswith("## ") and i > first:
            break
        if lines[i].startswith("|") and cells(lines[i])[0] == "Pieza":
            head, rows, by_id = cells(lines[i]), [], {}
            for l in lines[i + 2:]:
                if not l.startswith("|"):
                    break
                c = cells(l)
                rows.append(c)
                m = re.match(ID, c[0])
                if m:
                    by_id[m.group(0)] = c
            return head, by_id, rows
    return None, {}, []


def check_rows(what, text, expected, problems):
    """That the saved entry's table has the four columns and each piece the state and version expected
    ({piece: (state, version)})."""
    if text is None:
        problems.append(f"{what}: follow_up.py --save left no {G.FOLLOW_UP_PATH}")
        return None
    head, by_id, rows = pieces_table(text)
    if head is None:
        problems.append(f"{what}: the saved entry has no table «| Pieza | …»: {G.short(text, 300)}")
        return None
    if head not in HEADERS:
        problems.append(f"{what}: the table's header is «| {' | '.join(head)} |», not «| {' | '.join(HEADER)} |» (or with «Escenarios», and «Verificación», after it)")
    bad = [r for r in rows if len(r) != len(head)]
    if bad:
        problems.append(f"{what}: {len(bad)} rows do not have the header's {len(head)} cells: «| {' | '.join(bad[0])} |»")
    for pid, (state, version) in expected.items():
        row = by_id.get(pid)
        if row is None:
            problems.append(f"{what}: the table has no row for {pid}")
            continue
        if len(row) < 2 or row[1] != state:
            problems.append(f"{what}: {pid}'s state is «{row[1] if len(row) > 1 else ''}», not «{state}»")
        got = row[3] if len(row) > 3 and head in HEADERS else None
        if got != version:
            problems.append(f"{what}: {pid}'s «Versión» is «{got if got is not None else '(no column)'}», not «{version}» "
                            f"(its row: «| {' | '.join(row)} |»)")
    return by_id


def exit_problems(what, rc, out, err, problems):
    if rc != 0:
        problems.append(f"{what}: follow_up.py --save exited with {rc}, not 0: {G.short(out + err, 300)}")


# ---------- the reader's side: context_core.dev_view, imported inside the test ----------
def dev_view():
    """The context_core.dev_view module of the plugin's lib/, imported here and not at the top of the file."""
    if not (CONTEXT_CORE / "context_core").is_dir():
        raise flow.Montaje(f"the context_core package is not at {CONTEXT_CORE}")
    if str(CONTEXT_CORE) not in sys.path:
        sys.path.insert(0, str(CONTEXT_CORE))
    import context_core.dev_view as m
    return m


def reader(name, problems):
    """The function `name` of context_core.dev_view, or None with the reason in problems."""
    f = getattr(dev_view(), name, None)
    if not callable(f):
        problems.append(f"context_core.dev_view has no function {name}")
        return None
    return f


def call(f, args, problems, what):
    """f(*args), or None with what it raised in problems."""
    try:
        return f(*args)
    except Exception as e:   # the piece's error, not the test's: it is said and the test fails
        problems.append(f"{what} raised {type(e).__name__}: {e}")
        return None


# a follow-up entry with the «Versión» column, written as follow_up.py writes it (for the reader's side)
FOLLOW_UP_DATE = "2026-11-20"


def entry_with_versions(rows, date=FOLLOW_UP_DATE, four=True):
    """A seguimiento.md with one entry; rows: [(piece cell, state, pull request, version)]."""
    head = ("| Pieza | Estado | Pull request | Versión |\n|---|---|---|---|\n" if four
            else "| Pieza | Estado | Pull request |\n|---|---|---|\n")
    body = "".join(f"| {a} | {b} | {c} |{' ' + d + ' |' if four else ''}\n" for a, b, c, d in rows)
    return (f"---\nestado: vigente\nactualizado: {date}\n---\n\n# Seguimiento\n\n## {date}\n"
            f"Pidió: Ana Pérez · desde: 2026-11-10\n\n{head}{body}\n**Publicado por quien no acepta:**\n- nada\n\n"
            "**Unido fuera del plan:**\n- nada\n")


def scenarios(inf):
    problems = []
    pulls = [merged(1, "P01 + P02 · 2.2.0", "2026-11-18T10:00:00Z"),
             merged(3, "P03 · Pedido · 2.1.0", "2026-11-16T10:00:00Z"),
             merged(4, "P03 · Pedido, arreglo · 2.2.1", "2026-11-19T10:00:00Z")]
    rc, out, err, r, text, gh = run_follow_up(pulls)
    what = "follow_up.py --save with «P01 + P02 · 2.2.0» merged"
    exit_problems(what, rc, out, err, problems)
    by_id = check_rows(what, text, {"P01": ("entregada", "2.2.0"), "P02": ("entregada", "2.2.0"),
                                    "P03": ("entregada", "2.2.1"), "P04": ("pendiente", NONE)}, problems)
    if by_id and "P01" in by_id and (len(by_id["P01"]) < 3 or by_id["P01"][2] != "muestra/portal#1"):
        problems.append(f"{what}: P01's «Pull request» is not «muestra/portal#1» as today: «| {' | '.join(by_id['P01'])} |»")
    inf.escenario("The follow-up writes each piece's version (esencial)", problems)


if __name__ == "__main__":   # the other P92_* import what they share from here
    flow.principal("P92", scenarios)
