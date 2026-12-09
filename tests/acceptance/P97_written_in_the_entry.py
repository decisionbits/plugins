#!/usr/bin/env python3
"""P97 · Written in the entry (esencial) (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

6. (esencial) Written in the entry. The table of pieces gains a column «Escenarios» after «Versión»: the piece's count,
   or «—» when the summary has none for it. After «Las reglas de cada repositorio», a block «**Escenarios aprobados:**»,
   one line per repository in the order of «Repositorios»: `` `decisionbits/plugins` — 349 escenarios en 56 piezas, 40
   esenciales · tests/acceptance/SUMMARY.md ``, or `` `x/y` — sin escenarios aprobados ``.

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, two repositories in «Repositorios»,
`muestra/portal` (P81's pull requests; `ACEPTACION: tests/acceptance` and the small SUMMARY.md: P01 two scenarios, one
essential, plus a control case; P02 one essential) and `muestra/api` (SUMMARY.md and RESUMEN.md 404). The newest entry's
table header is exactly `| Pieza | Estado | Pull request | Versión | Escenarios |` (since 2.3.0, P109, also with
«Verificación» after it), every row has its cells, and the
column says P01 «2», P02 «1», P03 «—», P04 «—», with the states and pull requests of today (P01 «entregada»,
«muestra/portal#1»). The line «**Escenarios aprobados:**» is there once, after the block «**Las reglas de cada
repositorio:**» (it is the next «**…**» heading after it), with exactly two lines in the order of «Repositorios»:
`` `muestra/portal` — 3 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md `` and
`` `muestra/api` — sin escenarios aprobados `` (a «- » before each is allowed, a final period is not looked at).
Usage, from the repository root: python3 -I tests/acceptance/P97_written_in_the_entry.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (the pieces' table)
import P93_follow_up_reads_rules as K  # noqa: E402  (the rules' block)
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, how the block and the column are read)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": S.repository("muestra/portal", {"tests/acceptance/SUMMARY.md": S.SMALL}, p81_pulls=True),
             "muestra/api": S.repository("muestra/api")}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("two repositories, one with a summary", rc, out, text, problems):
        e = S.newest(text)
        S.column_is("two repositories, one with a summary", text, S.SMALL_PIECES, problems)
        head, by_id, rows = V.pieces_table(text)
        p1 = by_id.get("P01") or []
        if p1[1:3] != ["entregada", "muestra/portal#1"]:
            problems.append(f"P01's row lost its state or pull request of today: «| {' | '.join(p1)} |»")
        if e.count(S.BLOCK) != 1:
            problems.append(f"the newest entry has the line «{S.BLOCK}» {e.count(S.BLOCK)} times")
        rules = e.find(K.BLOCK)
        if rules < 0:
            problems.append(f"the newest entry has no block «{K.BLOCK}»")
        else:
            nxt = re.search(r"(?m)^\*\*[^*\n]+\*\*", e[rules + len(K.BLOCK):])
            if not nxt or nxt.group(0) != S.BLOCK:
                problems.append(f"the block that comes after «{K.BLOCK}» is «{nxt.group(0) if nxt else '(none)'}», not «{S.BLOCK}»")
        got = S.repo_lines(text)
        if [r for r, _ in got] != list(repos) or len(S.block(text)[1]) != len(repos):
            problems.append(f"the block has the lines {S.block(text)[1]}, not one per repository in the order {list(repos)}")
        S.line_is("the repository with a summary", text, "muestra/portal", f"{S.SMALL_LINE} · tests/acceptance/SUMMARY.md", problems)
        S.line_is("the repository without one", text, "muestra/api", "sin escenarios aprobados", problems)
    inf.escenario("Written in the entry (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
