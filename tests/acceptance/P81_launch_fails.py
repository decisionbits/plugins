#!/usr/bin/env python3
"""P81 · The task cannot be launched (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

4. The task cannot be launched. Given the connector of scheduled tasks is missing or refuses, when the button is
   pressed, then the board says why in one line and offers to copy the sentence.

From two sides (decided in the scenarios' brief): the new pure function botonDesarrollo(x) of the «paginas» block of
view.html, run with node as P59 does, with the connector missing (falta: the text syncFalta() gives without it) and with
a launch that failed (falta "" and error: the text of the failure): both give «Copiar la frase», the sentence «haz el
seguimiento de ventas/portal» and one line with why; and view.html as text: after the fire_trigger call that sends
«Actualizar desarrollo de …», its «catch» renders botonDesarrollo( (with the error). Read as: the «catch» and the call to
botonDesarrollo( come within the 1500 characters that follow that call. How it looks is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P81_launch_fails.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_button_updates_development as B  # noqa: E402  (how botonDesarrollo is run and the call is found)
import re  # noqa: E402

# what syncFalta() of view.html says today when the connector is missing
NO_CONNECTOR = "falta el conector de tareas programadas (Claude Code Remote) en tu cuenta de Claude"
REFUSED = "No se pudo lanzar la tarea: el conector respondió server_not_connected"


def scenarios(inf):
    problems = []
    for what, arg, why in (("with the connector missing", B.x(falta=NO_CONNECTOR), NO_CONNECTOR),
                           ("with the launch refused", B.x(error=REFUSED), REFUSED)):
        before = len(problems)
        r = B.boton(arg, problems)
        if r is None:
            if len(problems) > before and "botonDesarrollo" in problems[-1] and "define" in problems[-1]:
                break   # the function is missing: once is enough
            continue
        B.copy_problems(f"botonDesarrollo {what}", r, why, problems)
    t, at = B.update_call(problems)
    if at is not None:
        after = t[at:at + 1500]
        c = re.search(r"\bcatch\b", after)
        if not c:
            problems.append("after the fire_trigger call that sends «Actualizar desarrollo de …» there is no «catch»")
        elif "botonDesarrollo(" not in after[c.end():]:
            problems.append("the «catch» of the fire_trigger call that sends «Actualizar desarrollo de …» does not render "
                            "botonDesarrollo( with the error")
    inf.escenario("The task cannot be launched", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
