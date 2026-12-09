#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 2: fuera de los hilos, una línea.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

2. Fuera de los hilos, una línea. Dada una conversación con la carpeta y sin hilos (el chat de escritorio), cuando
   empieza, la respuesta lleva antes de la primera llamada una sola línea, «Decisionbits · trayendo el contexto…», y nada
   más. El aviso de arranque cambia «sin escribir nada antes» por «solo esa línea». Una tarea programada no la lleva.

How: the start notice, as P115_card_from_the_first_call.py runs it. It carries «Decisionbits · trayendo el contexto…»
word for word, next to «before the first call» and to a conversation outside threads; it no longer says «without
writing anything before it»; and it says a scheduled task does not carry the line (nor the card).

Usage, from the repository root: python3 -I tests/acceptance/P115_one_line_outside_threads.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P115_card_from_the_first_call as C  # noqa: E402
import P102_direct_opening as D  # noqa: E402


def scenarios(rep):
    out = C.notice()
    p = []
    if f"«{C.OUTSIDE_LINE}»" not in out:
        p.append(f"the notice does not carry «{C.OUTSIDE_LINE}»")
    elif not D.near(out, C.OUTSIDE_LINE, r"before (its|the) first call", r"outside (a |the )?threads?|without threads|no threads"):
        p.append("the notice does not say the line goes before the first call in a conversation outside threads")
    if "without writing anything before it" in out:
        p.append("the notice still says «without writing anything before it»")
    if not D.near(out, r"scheduled task", r"(line|card)", r"(not|never|neither|no )"):
        p.append("the notice does not say a scheduled task carries no line")
    rep.escenario("Fuera de los hilos, una línea", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
