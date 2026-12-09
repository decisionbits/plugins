#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 5: los huecos aceptados, con su vencimiento.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

5. Los huecos aceptados, con su vencimiento. Dada la sección «Huecos aceptados», entonces su tabla tiene la cabecera
   `| # | Hueco | Qué lo cubre | Vence | Lo aceptó |`. La primera celda es un identificador H1, H2…, nunca «R…» ni «PL…»,
   y P108 lo cita. «Vence» es una fecha AAAA-MM-DD. «Lo aceptó» es la persona o la decisión: no estaba en el plan y se
   añade para que cada hueco tenga quien responda. La fila de ejemplo va entre corchetes y se lee como ningún hueco. No
   hay cuenta de «no se pudo verificar»: la sección dice que la saca el seguimiento (P109).

How: the configuration template read as text. Its «## Huecos aceptados» section's first table has exactly that header
and at least one row; every row of the template is the example, so each of its five cells is between brackets (starts
with «[» and ends with «]»), and its first cell names «H1». The section says «AAAA-MM-DD» (the form of «Vence»), «no se
pudo verificar» and «seguimiento» (who gives that count). That the example row reads as no gap, and that the audit does
not take a gap as one of its rows, is checked by scenarios 9 and 10.
Usage, from the repository root: python3 -I tests/acceptance/P106_accepted_gaps.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates and how a section is read)

TITLE = "Huecos aceptados"
HEADER = "| # | Hueco | Qué lo cubre | Vence | Lo aceptó |"
PHRASES = ("AAAA-MM-DD", "no se pudo verificar", "seguimiento")


def scenarios(rep):
    problems = []
    sec = T.section(T.read(T.CONFIGURATION), TITLE)
    if sec is None:
        problems.append(f"the configuration template has no section «## {TITLE}»")
    else:
        head, body = T.table(sec)
        if head != HEADER:
            problems.append(f"the table of «{TITLE}» has the header «{head}», not «{HEADER}»")
        if not body:
            problems.append(f"the table of «{TITLE}» has no example row")
        for r in body:
            c = T.cells(r)
            if len(c) != 5:
                problems.append(f"the example row has {len(c)} cells, not 5: «{r[:160]}»")
            for x in c:
                if not (x.startswith("[") and x.endswith("]")):
                    problems.append(f"a cell of the example row is not between brackets: «{x[:80]}»")
            if c and "H1" not in c[0]:
                problems.append(f"the example row's first cell does not name H1: «{c[0][:80]}»")
        whole = "\n".join(sec)
        for p in PHRASES:
            if p not in whole:
                problems.append(f"the section «{TITLE}» does not say «{p}»")
    rep.escenario("Los huecos aceptados, con su vencimiento", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
