#!/usr/bin/env python3
"""P81 · Someone who did not set up the board (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

3. Someone who did not set up the board. Given another account opens the tab, when it looks for the button, then it sees
   «Copiar la frase» with «haz el seguimiento de <proyecto>» instead.

Through the new pure function botonDesarrollo(x) of the «paginas» block of view.html, run with node as P59 does
(decided in the scenarios' brief): with x = {proyecto: "ventas/portal", falta: <why this account cannot launch the
task>, error: ""}, it gives the label «Copiar la frase», the sentence «haz el seguimiento de ventas/portal» and one line
that says why. Which text the page passes as «falta» for another account is the code's: here it is a sentence written
by the test. That the other account really sees it on screen is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P81_other_account_copies.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_button_updates_development as B  # noqa: E402  (how botonDesarrollo is run)

OTHER_ACCOUNT = "este tablero lo montó otra cuenta: solo ella puede lanzar su tarea"


def scenarios(inf):
    problems = []
    r = B.boton(B.x(falta=OTHER_ACCOUNT), problems)
    if r is not None:
        B.copy_problems("botonDesarrollo for another account", r, OTHER_ACCOUNT, problems)
    inf.escenario("Someone who did not set up the board", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
