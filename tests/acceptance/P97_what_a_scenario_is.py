#!/usr/bin/env python3
"""P97 · What a scenario is (scenarios of P97, «The approved scenarios on the board», approved by Juanjo Jiménez-Alfaro
on 2026-12-07, «Sí, los 12»).

4. What a scenario is. A row of a table whose header starts with «Title» or «Título» is one scenario. A row whose title
   starts with «Added», «Añadido» (with or without bold or parentheses) or «(no se cuenta)» is a control case and does
   not count. A title that ends in «(esencial)» counts as essential. This is the form the kit asks for: the scenarios
   agent writes the summary with one section «## <ID> · <name>» per piece, a table whose first column starts with
   «Título», one row per approved scenario, «(esencial)» at the end when it is, control cases starting with «Añadido».
   (Changed on 2026-12-07 with Juanjo's yes: the form is now fixed by the kit; scenario 14 checks the templates.)

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, one repository `muestra/portal`
(`ACEPTACION: tests/acceptance`) whose SUMMARY.md, written here, has under «## P01 · Lista» a table «| Title it prints |
Situation | Must happen |» with two scenarios (one «(esencial)») and five control cases («**Added:** …», «Added: …»,
«(Added) …», «**(Added)** …», «(no se cuenta) …»); under «## P02 · Precios» a table «| Título | Situación | Qué pasa |»
with one scenario «(esencial)» and three control cases («**Añadido:** …», «Añadido: …», «(Añadido) …»), and a table
whose header starts with «Pieza» (its rows are not scenarios). The plan's pieces are P01 to P04 (P81's sample root).
The block says exactly `` `muestra/portal` — 3 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md ``
and the column «Escenarios» says P01 «2», P02 «1», P03 and P04 «—». Added: a title with «(esencial)» in the middle
(«La lista (esencial) en el móvil») is a scenario but not essential, so P01 has two scenarios, one essential.
Usage, from the repository root: python3 -I tests/acceptance/P97_what_a_scenario_is.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, how the block and the column are read)

SUMMARY_TEXT = ("# Acceptance tests · summary\n\nIntro text.\n\n## P01 · Lista\n\n"
                + S.table(["Se ve la lista (esencial)", "La lista (esencial) en el móvil", "**Added:** Con dos listas",
                           "Added: con tres listas", "(Added) Con cuatro", "**(Added)** Con cinco", "(no se cuenta) Con seis"])
                + "\n## P02 · Precios\n\n"
                + S.table(["Cada producto muestra su precio (esencial)", "**Añadido:** Un precio a cero", "Añadido: sin precio",
                           "(Añadido) Precio con IVA"], "| Título | Situación | Qué pasa |")
                + "\n" + S.table(["P02", "P03"], "| Pieza | Estado |") + "\n")


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": S.repository("muestra/portal", {"tests/acceptance/SUMMARY.md": SUMMARY_TEXT}, p81_pulls=True)}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("a summary with scenarios and control cases", rc, out, text, problems):
        S.line_is("Title and Título tables, control cases, essentials", text, "muestra/portal",
                  "3 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md", problems)
        S.column_is("Title and Título tables, control cases, essentials", text,
                    {"P01": "2", "P02": "1", "P03": S.NONE, "P04": S.NONE}, problems)
    inf.escenario("What a scenario is", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
