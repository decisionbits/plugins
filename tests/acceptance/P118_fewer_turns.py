#!/usr/bin/env python3
"""P118 · Menos vueltas en el cierre · scenarios 7 and 8 (9 is a measure, in the pull request).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

7. Menos vueltas, mismas llamadas. Dado un cierre, entonces la copia de lo que va a escribir va en el mismo mensaje que el
   Write de `cambios.json`, y `registrar`, `close.py` y `devolver` van en una sola Bash. La copia se sigue haciendo: lo de
   la apertura no se reutiliza (más de diez minutos, lo ya devuelto y `mirror.py hecho` lo impiden).
8. El sí, igual que hoy. Un cierre con decisiones sin mostrar sigue con dos llamadas: `--comprobar` (que da `parecidas`,
   `distintas`, `registradas_hoy` y la entrada) y la que escribe, con un solo sí. Una decisión confirmada a media sesión
   se sigue escribiendo al confirmarla. Sin decisiones ni preguntas, escribe sin preguntar.

How: over close.md, the text the close follows; scenario 7 also asks that the one Bash joins its steps with `&&`, so
nothing runs after a step that fails (the review of 2.3.5). The chain's run is left to the verification on the candidate.

Usage, from the repository root: python3 -I tests/acceptance/P118_fewer_turns.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402

SESSION = D.SESSION


def scenarios(rep):
    close = D.read(SESSION / "close.md")
    p = []
    if not D.near(close, r"device_stage_files|stag\w+", r"same (message|answer)", r"cambios\.json"):
        p.append("close.md does not say the stage goes in the same message as the Write of cambios.json")
    if not D.near(close, r"registrar", r"close\.py", r"devolver", r"(one|a single|single) Bash"):
        p.append("close.md does not say registrar, close.py and devolver go in one Bash")
    if not D.near(close, r"(one|a single|single) Bash", r"&&"):
        p.append("close.md does not say the one Bash joins its steps with &&")
    if not D.near(close, r"opening's copy|copy (the|of the) opening|staged at (the )?opening", r"(not|never) reused|is not reused|does not reuse"):
        p.append("close.md does not say the opening's copy is not reused")
    rep.escenario("Menos vueltas, mismas llamadas", p)

    p = []
    if not D.near(close, r"--comprobar", r"parecidas", r"distintas", r"registradas_hoy", r"(two|2) calls|one that writes"):
        p.append("close.md no longer says a close with decisions not shown keeps --comprobar and the call that writes")
    if not D.near(close, r"as soon as (it is|the person) confirm", r"(written|registered|write)"):
        p.append("close.md no longer says a decision is written as soon as it is confirmed")
    if not D.near(close, r"(without|no) decisions or questions|Without decisions or questions", r"writes without asking"):
        p.append("close.md no longer says that without decisions or questions the close writes without asking")
    rep.escenario("El sí, igual que hoy", p)


if __name__ == "__main__":
    flow.principal("P118", scenarios)
