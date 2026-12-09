#!/usr/bin/env python3
"""P97 · It finds the summary (esencial) (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»; F15, decision decisionbits-product/plugin#2026-12-06-5).

1. (esencial) It finds the summary. Given a repository of «Repositorios» whose acceptance control
   (`.github/workflows/pruebas-aceptacion.yml`, already read for P93) says `ACEPTACION: tests/acceptance`, when
   `follow_up.py` runs, then it reads `tests/acceptance/SUMMARY.md` from the default branch; if GitHub answers 404,
   `tests/acceptance/RESUMEN.md`.

How it is called: follow_up.py <root> <area/project> --asked-by "<Name>" --save, as P93 runs it
(P93_follow_up_reads_rules.py: P81's sample root, with the plan's pieces P01 to P04, a fake `gh` that must not run, no
token, the network closed but for 127.0.0.1), against P93's fake GitHub with the contents API, which here also answers
`repos/{repo}/contents/<folder>/SUMMARY.md` and `…/RESUMEN.md` when a test gives them (base64 in «content», 404 when
not there, or a refusal). The control is the kit's workflow template with its line «ACEPTACION:» set to the folder.
Three repositories in «Repositorios»: `muestra/portal` (default branch «trunk», `ACEPTACION: tests/acceptance`, a
SUMMARY.md), `muestra/resumen` (`ACEPTACION: tests/acceptance`, SUMMARY.md 404 and a RESUMEN.md) and `muestra/otra`
(`ACEPTACION: tests/aceptacion`, a SUMMARY.md there and a decoy with other counts in `tests/acceptance/SUMMARY.md`).
The saved entry's block «**Escenarios aprobados:**» has, for each, exactly
`` `<repo>` — <N> escenarios en <M> piezas, <E> esenciales · <path> `` with the path it read and the counts of that
file (a «- » before it is allowed, a final period is not looked at); the summary requests of `muestra/portal` ask
`ref=trunk` or no `ref`. Added: `muestra/otra` reads the folder its control names, not `tests/acceptance`.

This file also keeps what P97's script-side tests share (the summaries served by the fake GitHub, the control with its
folder, how the block «**Escenarios aprobados:**» and the column «Escenarios» are read): the other P97_* import it.
How each scenario is read is in SUMMARY.md.
Usage, from the repository root: python3 -I tests/acceptance/P97_finds_the_summary.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the sample root, how follow_up.py is run)
import P92_follow_up_writes_version as V  # noqa: E402  (how the pieces' table is read)
import P93_follow_up_reads_rules as K  # noqa: E402  (the fake GitHub with contents and refusals, the files, the rules' block)
import re  # noqa: E402

BLOCK = "**Escenarios aprobados:**"
HEADER = ["Pieza", "Estado", "Pull request", "Versión", "Escenarios"]
HEADERS = (HEADER, HEADER + ["Verificación"])   # 2.3.0 (P109): the sixth column, approved with its scenario 10
NONE = "—"
SUMMARY, RESUMEN = "SUMMARY.md", "RESUMEN.md"
TEMPLATE_FOLDER = "tests/aceptacion"   # what the kit's workflow template says in ACEPTACION


# ---------- the files ----------
def control_in(folder):
    """The kit's acceptance control (P93's) with «ACEPTACION: <folder>»."""
    t = K.control()
    t, n = re.subn(r"(?m)^(\s+ACEPTACION:\s*)\S+", lambda m: m.group(1) + folder, t, count=1)
    if n != 1:
        raise flow.Montaje("the workflow template has no line «ACEPTACION:»")
    return t


def table(rows, header="| Title it prints | Situation | Must happen |"):
    """A summary table: its header and one row per title."""
    n = header.count("|") - 1
    return header + "\n" + "|" + "---|" * n + "\n" + "".join(f"| {t} |" + " x |" * (n - 1) + "\n" for t in rows)


# a small summary: P01 with two scenarios (one essential) and a control case, P02 with one essential
SMALL = ("# Acceptance tests · summary\n\n## P01 · Lista\n\n" + table(["Se ve la lista (esencial)", "Un catálogo vacío se dice",
                                                                      "**Added:** Con dos listas"])
         + "\n## P02 · Precios\n\n" + table(["Cada producto muestra su precio (esencial)"]) + "\n")
SMALL_LINE = "3 escenarios en 2 piezas, 2 esenciales"
SMALL_PIECES = {"P01": "2", "P02": "1", "P03": NONE, "P04": NONE}
# another, for the second repository
OTHER = ("# Resumen\n\n## P03 · Pedido\n\n" + table(["Se pide (esencial)", "Se pide dos veces", "Se cancela"],
                                                   "| Título | Situación | Qué pasa |")
         + "\n## P04 · Pago\n\n" + table(["Se paga (esencial)"], "| Título | Situación | Qué pasa |") + "\n")
OTHER_LINE = "4 escenarios en 2 piezas, 2 esenciales"
# a decoy, with counts nobody expects (9 in 3 pieces, 3 essential)
DECOY = ("# Decoy\n\n" + "".join(f"## {p} · Señuelo\n\n" + table([f"Señuelo {i} (esencial)", f"Otro {i}", f"Y otro {i}"]) + "\n"
                                 for i, p in enumerate(("P02", "P03", "P04"))))


def repository(repo, summaries=None, folder="tests/acceptance", branch="main", ctrl=True, claude=True, p81_pulls=False):
    """P93's routes of a repository (CLAUDE.md of the kit, the control with ACEPTACION: folder, or none with ctrl False;
    P81's pull requests with p81_pulls, none otherwise), plus the summaries: {path in the repository: text, a K.Refusal
    or a dict answered as it is}."""
    r = K.repository(repo, K.claude_md() if claude else None, control_in(folder) if ctrl else None, branch=branch,
                     pulls=None if p81_pulls else [])
    for path, v in (summaries or {}).items():
        r[f"repos/{repo}/contents/{path}"] = v if isinstance(v, (K.Refusal, dict)) else K.contents(path, v)
    return r


def too_big(path):
    """What GitHub answers for a file over 1 MB: no content, «encoding: none»."""
    d = dict(K.TOO_BIG)
    d.update(name=path.rsplit("/", 1)[-1], path=path, size=1500000)
    return d


def run(repos, previous=None):
    """follow_up.py --save over P81's sample root with these repositories (in order). As K.run: (code, output, root,
    the saved text or None, the fake GitHub)."""
    return K.run(repos, previous)


# ---------- reading the entry ----------
LINE = K.LINE   # `owner/repo` — rest
COUNTS = re.compile(r"^(\d+) escenarios en (\d+) piezas, (\d+) esenciales · (\S+?)\.?$")
WITHOUT = re.compile(r"^sin escenarios aprobados\.?$")


def newest(text):
    """The newest entry of a seguimiento.md (from the first «## <date>» to the next «## »)."""
    lines = (text or "").split("\n")
    first = next((i for i, l in enumerate(lines) if re.match(r"^##\s+\d{4}-\d{2}-\d{2}", l)), None)
    if first is None:
        return ""
    out = [lines[first]]
    for l in lines[first + 1:]:
        if l.startswith("## "):
            break
        out.append(l)
    return "\n".join(out)


def block(text):
    """(where the block starts in the newest entry, its lines up to the next «**…**», «## » or the end), or (-1, [])."""
    e = newest(text)
    i = e.find(BLOCK)
    if i < 0:
        return -1, []
    out = []
    for l in e[i + len(BLOCK):].split("\n")[1:]:
        if l.startswith("**") or l.startswith("## "):
            break
        if l.strip():
            out.append(l.rstrip())
    return i, out


def repo_lines(text):
    """[(repo, what its line says after «— »)] of the block, in order."""
    return [(m.group(1), m.group(2)) for m in (LINE.match(l) for l in block(text)[1]) if m]


def saved_problems(what, rc, out, text, problems):
    """That follow_up.py --save exited with 0 and the entry has the block; False if there is nothing to look at."""
    if rc != 0:
        problems.append(f"{what}: follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if text is None or BLOCK not in newest(text):
        problems.append(f"{what}: the saved entry has no block «{BLOCK}»"
                        + (f": {G.short(newest(text), 300)}" if text else " (nothing was saved)"))
        return False
    return True


def line_is(what, text, repo, expected, problems):
    """That the line of repo in the block says exactly expected (a final period is not looked at)."""
    got = dict(repo_lines(text)).get(repo)
    if got is None:
        problems.append(f"{what}: the block «{BLOCK}» has no line for `{repo}`: {block(text)[1]}")
    elif got.rstrip(".") != expected:
        problems.append(f"{what}: the line of `{repo}` says «{got[:200]}», not «{expected}»")


def column_is(what, text, expected, problems):
    """That the pieces' table of the newest entry has the five columns and each piece the «Escenarios» expected
    ({piece: count or «—»})."""
    head, by_id, rows = V.pieces_table(text)
    if head is None:
        problems.append(f"{what}: the saved entry has no table «| Pieza | …»")
        return
    if head not in HEADERS:   # 2.3.0 (P109, scenario 10): «Verificación» after them is the only column allowed
        problems.append(f"{what}: the pieces' table header is «| {' | '.join(head)} |», not «| {' | '.join(HEADER)} |» "
                        "(or with «Verificación» after it)")
        return
    bad = [r for r in rows if len(r) != len(head)]
    if bad:
        problems.append(f"{what}: {len(bad)} rows do not have {len(head)} cells: «| {' | '.join(bad[0])} |»")
    for pid, n in expected.items():
        row = by_id.get(pid)
        got = row[4] if row and len(row) > 4 else None
        if got != n:
            problems.append(f"{what}: {pid}'s «Escenarios» is «{got}», not «{n}»")


def asked(gh, repo, path):
    return gh.asked(repo, path)


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": repository("muestra/portal", {"tests/acceptance/SUMMARY.md": SMALL}, branch="trunk",
                                          p81_pulls=True),
             "muestra/resumen": repository("muestra/resumen", {"tests/acceptance/RESUMEN.md": OTHER}),
             "muestra/otra": repository("muestra/otra", {"tests/aceptacion/SUMMARY.md": OTHER, "tests/acceptance/SUMMARY.md": DECOY},
                                        folder="tests/aceptacion")}
    rc, out, root, text, gh = run(repos)
    for q in asked(gh, "muestra/portal", "tests/acceptance/SUMMARY.md"):
        if "ref" in q and q["ref"] != "trunk":
            problems.append(f"follow_up.py asked for tests/acceptance/SUMMARY.md of muestra/portal at ref={q['ref']}, not its default branch «trunk»")
    if not asked(gh, "muestra/portal", "tests/acceptance/SUMMARY.md"):
        problems.append("follow_up.py did not ask GitHub for tests/acceptance/SUMMARY.md of muestra/portal")
    if not asked(gh, "muestra/resumen", "tests/acceptance/RESUMEN.md"):
        problems.append("with SUMMARY.md answering 404, follow_up.py did not ask for tests/acceptance/RESUMEN.md of muestra/resumen")
    if saved_problems("three repositories with a summary", rc, out, text, problems):
        line_is("SUMMARY.md in tests/acceptance, branch «trunk»", text, "muestra/portal",
                f"{SMALL_LINE} · tests/acceptance/SUMMARY.md", problems)
        line_is("SUMMARY.md 404, RESUMEN.md there", text, "muestra/resumen", f"{OTHER_LINE} · tests/acceptance/RESUMEN.md", problems)
        line_is("(added) ACEPTACION: tests/aceptacion, a decoy in tests/acceptance", text, "muestra/otra",
                f"{OTHER_LINE} · tests/aceptacion/SUMMARY.md", problems)
    inf.escenario("It finds the summary (esencial)", problems)


if __name__ == "__main__":   # the other P97_* import what they share from here
    flow.principal("P97", scenarios)
