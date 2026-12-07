#!/usr/bin/env python3
"""P97 · No summary is not zero (esencial) (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

2. (esencial) No summary is not zero. Given both answer 404, or the repository has no acceptance control, the repository
   has «sin escenarios aprobados». The follow-up never writes «0 escenarios», and it still saves its entry (exit 0).
   A summary found that has no row in the kit's form says instead «resumen sin la forma del kit, sin contar · <ruta>»,
   and the entry is still saved (exit 0); when both SUMMARY.md and RESUMEN.md are there, the one with rows is used.
   (Changed on 2026-12-07 with Juanjo's yes, after the 2.2.5 review: the second sentence is new.)

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, three repositories in «Repositorios»:
`muestra/portal` (`ACEPTACION: tests/acceptance`, SUMMARY.md and RESUMEN.md 404), `muestra/sin-control` (no control,
404; a SUMMARY.md sits in `tests/acceptance` and another in `tests/aceptacion`, and neither counts) and, added,
`muestra/solo-control` (a SUMMARY.md whose only rows are control cases, «Added» and «(no se cuenta)»). Exit 0; the
block has the three lines, each exactly `` `<repo>` — sin escenarios aprobados `` (a final period is not looked at);
the newest entry does not match «\\b0 escenarios»; and every piece's «Escenarios» is «—».
Then a second run: `muestra/en-prosa` (a SUMMARY.md in prose and with a table that is not of scenarios) gives
`` `muestra/en-prosa` — resumen sin la forma del kit, sin contar · tests/acceptance/SUMMARY.md ``, and `muestra/dos`
(a SUMMARY.md in prose and a RESUMEN.md in the kit's form) gives the counts of RESUMEN.md; exit 0, no «0 escenarios».
Usage, from the repository root: python3 -I tests/acceptance/P97_no_summary_is_not_zero.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, how the block is read)
import re  # noqa: E402

PROSE = ("# Pruebas de aceptación\n\n## P01 · Lista\n\nSe comprueba que la lista se ve y que un catálogo vacío se dice.\n\n"
         "| Archivo | Qué comprueba |\n|---|---|\n| P01_lista.py | La lista se ve (esencial) |\n")
NO_FORM = "resumen sin la forma del kit, sin contar · tests/acceptance/SUMMARY.md"
ONLY_CONTROL = "# Summary\n\n## P01 · Lista\n\n" + S.table(["**Added:** Con dos listas", "(no se cuenta) Otra"]) + "\n"


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": S.repository("muestra/portal", p81_pulls=True),
             "muestra/sin-control": S.repository("muestra/sin-control", {"tests/acceptance/SUMMARY.md": S.SMALL,
                                                                         "tests/aceptacion/SUMMARY.md": S.SMALL}, ctrl=False),
             "muestra/solo-control": S.repository("muestra/solo-control", {"tests/acceptance/SUMMARY.md": ONLY_CONTROL})}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("no summary, no control, only control cases", rc, out, text, problems):
        for repo, what in (("muestra/portal", "SUMMARY.md and RESUMEN.md 404"), ("muestra/sin-control", "no acceptance control"),
                           ("muestra/solo-control", "(added) a summary with only control cases")):
            S.line_is(what, text, repo, "sin escenarios aprobados", problems)
        if re.search(r"(?<!\d)0 escenarios", S.newest(text)):
            problems.append("the newest entry says «0 escenarios»")
        S.column_is("no scenario anywhere", text, {p: S.NONE for p in ("P01", "P02", "P03", "P04")}, problems)
    repos = {"muestra/en-prosa": S.repository("muestra/en-prosa", {"tests/acceptance/SUMMARY.md": PROSE}, p81_pulls=True),
             "muestra/dos": S.repository("muestra/dos", {"tests/acceptance/SUMMARY.md": PROSE,
                                                         "tests/acceptance/RESUMEN.md": S.OTHER})}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("a summary without the kit's form, and two summaries", rc, out, text, problems):
        S.line_is("a summary without the kit's form", text, "muestra/en-prosa", NO_FORM, problems)
        S.line_is("SUMMARY.md without the form and RESUMEN.md with it", text, "muestra/dos",
                  S.OTHER_LINE + " · tests/acceptance/RESUMEN.md", problems)
        if re.search(r"(?<!\d)0 escenarios", S.newest(text)):
            problems.append("with a summary without the kit's form, the newest entry says «0 escenarios»")
    inf.escenario("No summary is not zero (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
