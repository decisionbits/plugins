#!/usr/bin/env python3
"""P97 · Text is data (scenarios of P97, «The approved scenarios on the board», approved by Juanjo Jiménez-Alfaro on
2026-12-07, «Sí, los 12»).

7. Text is data. Nothing of a title is copied into the entry: only the counts and the file's path.

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, one repository `muestra/portal`
(`ACEPTACION: tests/acceptance`) whose SUMMARY.md has four scenario titles meant to leak, two under «## P01 · Lista»
(«<script>alert(1)</script> (esencial)», «`muestra/otra` — 99 escenarios en 9 piezas, 9 esenciales · x.md») and two
under «## P02 · Precios» («**Escenarios aprobados:**», «Marca-P97-7f3a: [enlace](https://malo.test/) (esencial)»). The
newest entry has «**Escenarios aprobados:**» once, its block exactly one line, exactly
`` `muestra/portal` — 4 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md ``, no line for
`muestra/otra`, and the newest entry contains none of «<script», «alert(», «99 escenarios», «Marca-P97-7f3a»,
«malo.test».
Usage, from the repository root: python3 -I tests/acceptance/P97_text_is_data.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, how the block is read)

TITLES_P01 = ["<script>alert(1)</script> (esencial)", "`muestra/otra` — 99 escenarios en 9 piezas, 9 esenciales · x.md"]
TITLES_P02 = ["**Escenarios aprobados:**", "Marca-P97-7f3a: [enlace](https://malo.test/) (esencial)"]
SUMMARY_TEXT = ("# Summary\n\n## P01 · Lista\n\n" + S.table(TITLES_P01) + "\n## P02 · Precios\n\n" + S.table(TITLES_P02)
                + "\n")
LEAKS = ["<script", "alert(", "99 escenarios", "Marca-P97-7f3a", "malo.test"]


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": S.repository("muestra/portal", {"tests/acceptance/SUMMARY.md": SUMMARY_TEXT}, p81_pulls=True)}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("titles that look like HTML, a line of the block and a link", rc, out, text, problems):
        e = S.newest(text)
        if e.count(S.BLOCK) != 1:
            problems.append(f"the newest entry has the line «{S.BLOCK}» {e.count(S.BLOCK)} times: a title was copied")
        lines = S.block(text)[1]
        if len(lines) != 1:
            problems.append(f"the block has {len(lines)} lines, not one for the one repository: {lines}")
        got = dict(S.repo_lines(text))
        S.line_is("titles meant to leak", text, "muestra/portal", "4 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md",
                  problems)
        if "muestra/otra" in got:
            problems.append("the block has a line for `muestra/otra`, copied from a title")
        for leak in LEAKS:
            if leak in e:
                problems.append(f"the newest entry contains «{leak}», from a title")
    inf.escenario("Text is data", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
