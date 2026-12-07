#!/usr/bin/env python3
"""P97 · Whose piece it is (scenarios of P97, «The approved scenarios on the board», approved by Juanjo Jiménez-Alfaro
on 2026-12-07, «Sí, los 12»).

5. Whose piece it is. A row belongs to the nearest heading above it that starts with identifiers of the plan («## P93 ·
   …», «### P29 · …», «## P34 + P35 · …»). A lower heading without identifiers («### How what the scenario leaves open
   was read») keeps the piece; a heading of the same or a higher level without identifiers ends it. Rows under no piece
   of the plan (as «F14B») count for no piece and not in the total. A piece in two sections (P15 in F4 and F5) adds both.

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, one repository `muestra/portal`
(`ACEPTACION: tests/acceptance`) whose SUMMARY.md, written here over the plan's pieces P01 to P04 (P81's sample root),
has, in this order:
- a table before any heading of a piece («Suelta (esencial)»): no piece;
- «## F4 · Lista y precios», «### P01 · Lista» with two rows (one essential), then «#### How what the scenarios leave
  open is read» with one row (still P01), then «### Notas de la fase» (same level, no identifiers) with «Nota suelta
  (esencial)»: no piece;
- «## P02 · Precios», a paragraph, «### How what the scenario leaves open was read» with one row essential (still P02);
- «## F14B · El tablero» (not in the plan) with two rows, one essential: no piece;
- «## P03 + P04 · Pedido y pago» with two rows, one essential;
- «## F5 · Más lista», «### P01 · Lista, segunda parte» with one row (P01 again);
- «## Lo que queda» (no identifiers) with «Fuera (esencial)»: no piece.
How a row under a heading with two pieces counts is not said by the scenario; it is read as proposed in the brief: once in
the total and once for each piece. So: P01 4, P02 1, P03 2, P04 2; total 7 in 4 pieces, 3 essential. The block says
exactly `` `muestra/portal` — 7 escenarios en 4 piezas, 3 esenciales · tests/acceptance/SUMMARY.md `` and the column
«Escenarios» says P01 «4», P02 «1», P03 «2», P04 «2».
Usage, from the repository root: python3 -I tests/acceptance/P97_whose_piece_it_is.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, how the block and the column are read)

T = S.table
SUMMARY_TEXT = ("# Acceptance tests · summary\n\n" + T(["Suelta (esencial)"])
                + "\n## F4 · Lista y precios\n\n### P01 · Lista\n\n" + T(["Se ve la lista (esencial)", "Un catálogo vacío se dice"])
                + "\n#### How what the scenarios leave open is read\n\n" + T(["La lista ordenada"])
                + "\n### Notas de la fase\n\n" + T(["Nota suelta (esencial)"])
                + "\n## P02 · Precios\n\n**How what the scenarios leave open is read.** A paragraph.\n\n"
                + "### How what the scenario leaves open was read\n\n" + T(["Cada producto muestra su precio (esencial)"])
                + "\n## F14B · El tablero\n\n" + T(["El marco (esencial)", "La marca"])
                + "\n## P03 + P04 · Pedido y pago\n\n" + T(["Se pide y se paga (esencial)", "Un pago rechazado"])
                + "\n## F5 · Más lista\n\n### P01 · Lista, segunda parte\n\n" + T(["La lista en el móvil"])
                + "\n## Lo que queda\n\n" + T(["Fuera (esencial)"]))


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": S.repository("muestra/portal", {"tests/acceptance/SUMMARY.md": SUMMARY_TEXT}, p81_pulls=True)}
    rc, out, root, text, gh = S.run(repos)
    if S.saved_problems("a summary with nested, foreign and two-piece headings", rc, out, text, problems):
        S.line_is("nested, foreign and two-piece headings", text, "muestra/portal",
                  "7 escenarios en 4 piezas, 3 esenciales · tests/acceptance/SUMMARY.md", problems)
        S.column_is("nested, foreign and two-piece headings", text, {"P01": "4", "P02": "1", "P03": "2", "P04": "2"}, problems)
    inf.escenario("Whose piece it is", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
