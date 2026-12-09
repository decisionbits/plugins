#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 3: el proyecto llena solo «Cómo se hace» y «Estado».

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

3. El proyecto llena solo «Cómo se hace» y «Estado». Dada una fila de «Cómo se trabaja», entonces esas dos celdas
   empiezan entre corchetes y la sección dice, en sus propias palabras: una celda sin llenar se lee «sin declarar»;
   «Estado» lleva «declarado · AAAA-MM-DD» o «no aplica · <motivo>», con el motivo en la misma celda; ninguna celda lleva
   «|» ni saltos de línea.

How: the configuration template read as text. In each of the eight rows of «Cómo se trabaja», the fifth and sixth cells
start with «[». The section (its text outside the table, or anywhere in it) says «sin declarar», «declarado ·
AAAA-MM-DD» and «no aplica · »; and its prose, outside the table, carries a «|» and the word «salto» (the rule that no
cell carries «|» nor line breaks). Only those key phrases are checked, as the brief asks.
Usage, from the repository root: python3 -I tests/acceptance/P106_cells_to_fill.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates and how a section is read)
import P106_eight_steps as E  # noqa: E402  (the rows of «Cómo se trabaja»)

PHRASES = ("sin declarar", "declarado · AAAA-MM-DD", "no aplica · ")


def scenarios(rep):
    problems = []
    got = E.rows(problems)
    if got is not None:
        if not got:
            problems.append(f"the table of «{E.TITLE}» has no rows")
        for c in got:
            for n, name in ((4, "Cómo se hace"), (5, "Estado")):
                if len(c) <= n or not c[n].startswith("["):
                    problems.append(f"in the row of step {c[0]}, «{name}» is «{(c[n] if len(c) > n else '')[:80]}», "
                                    "which does not start with «[»")
        sec = T.section(T.read(T.CONFIGURATION), E.TITLE) or []
        whole, outside = "\n".join(sec), T.prose(sec)
        for p in PHRASES:
            if p not in whole:
                problems.append(f"the section «{E.TITLE}» does not say «{p}»")
        if "|" not in outside or "salto" not in outside.lower():
            problems.append(f"the section «{E.TITLE}» does not say, outside its table, that no cell carries «|» nor "
                            "line breaks (it has no «|» or no «salto»)")
    rep.escenario("El proyecto llena solo «Cómo se hace» y «Estado»", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
