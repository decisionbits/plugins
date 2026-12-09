#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 6: el tipo de producto.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

6. El tipo de producto. Dada la fila «Tipo de producto» de «Verificación», entonces lleva entre corchetes «web, API,
   plugin u otro; con varios repositorios, uno por uno en la misma celda («web: …; api: …»)», como «Al unir», y sin
   llenar se lee vacía.

How: the configuration template read as text; the table of «## Verificación» has a row whose first cell is «Tipo de
producto» and whose second cell is exactly «[web, API, plugin u otro; con varios repositorios, uno por uno en la misma
celda («web: …; api: …»)]», and it is the table's last row. «Sin llenar se lee vacía» is how a reader takes it: no
reader of that row exists before P110, so it is left to P110's own scenario, not checked here.
Usage, from the repository root: python3 -I tests/acceptance/P106_product_type.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates and how a section is read)

ROW = "Tipo de producto"
CELL = "[web, API, plugin u otro; con varios repositorios, uno por uno en la misma celda («web: …; api: …»)]"


def scenarios(rep):
    problems = []
    sec = T.section(T.read(T.CONFIGURATION), "Verificación")
    if sec is None:
        raise flow.Montaje("the configuration template has no section «## Verificación» (it has one since 2.2.4)")
    head, body = T.table(sec)
    rows = [T.cells(r) for r in body]
    mine = [c for c in rows if c and c[0] == ROW]
    if not mine:
        problems.append(f"the table of «Verificación» has no row «{ROW}»: its rows are {[c[0] for c in rows if c]}")
    else:
        c = mine[0]
        if len(c) != 2 or c[1] != CELL:
            problems.append(f"the row «{ROW}» says «{' | '.join(c[1:])[:200]}», not «{CELL}»")
        if rows[-1] is not c:
            problems.append(f"the row «{ROW}» is not the last of «Verificación»: after it comes «{rows[-1][0]}»")
    rep.escenario("El tipo de producto", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
