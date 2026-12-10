#!/usr/bin/env python3
"""P116 · El título y la línea final se ven · scenario 1: el título, como primer paso (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

1. El título, como primer paso (esencial). Dado un hilo con la carpeta conectada, cuando empieza la apertura, entonces la
   tarjeta lleva como primer paso «Decisionbits · TuOpinas · abriendo decisionbits-product/plugin», ya marcado hecho,
   seguido de los tres pasos de P115. La cabecera de la tarjeta sigue llevando el mismo texto. Sin organización ni
   proyecto conocidos, el primer paso dice «Decisionbits · abriendo la memoria» y se cambia en cuanto se sabe. El día que
   la app muestre la cabecera, el primer paso se quita (hueco de la app, anotado).

How: as P115 checks the card, over the start notice and session/SKILL.md: both still carry P115's card (title, steps,
«Listo»), and both say the title also goes as the card's first step, already marked done, because the app does not show
the card's header; that the header keeps the same text; that without organization or project the first step says
«Decisionbits · abriendo la memoria» and changes once they are known; and that the first step goes away when the app
shows the header.

Usage, from the repository root: python3 -I tests/acceptance/P116_title_as_first_step.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P115_card_from_the_first_call as C  # noqa: E402
import P102_direct_opening as D  # noqa: E402


def problems(name, text):
    p = C.card_problems(name, text)
    if not D.near(text, r"first step", r"abriendo", r"(already )?(marked )?(done|✓)"):
        p.append(f"{name} does not say the card's first step is its title, already marked done")
    if not D.near(text, r"first step", r"(app|application)[^.]{0,60}(does not|doesn't|never) (show|display)[^.]{0,30}header"
                  r"|header[^.]{0,60}(not|never) (shown|displayed)"):
        p.append(f"{name} does not say why: the app does not show the card's header")
    if not D.near(text, r"header", r"same text"):
        p.append(f"{name} does not say the card's header keeps the same text")
    if not D.near(text, r"Decisionbits · abriendo la memoria", r"first step", r"(changes?|replaced?)[^.]{0,60}(known|as soon)"):
        p.append(f"{name} does not say that without organization or project the first step says «Decisionbits · abriendo "
                 "la memoria» and changes once they are known")
    if not D.near(text, r"first step", r"(goes away|is removed|is dropped|removed)", r"(app|application)[^.]{0,40}(shows?|displays?)[^.]{0,20}header"):
        p.append(f"{name} does not say the first step goes away the day the app shows the header")
    return p


def scenarios(rep):
    p = problems("the notice", C.notice()) + problems("session/SKILL.md", C.skill())
    rep.escenario("El título, como primer paso (esencial)", p)


if __name__ == "__main__":
    flow.principal("P116", scenarios)
