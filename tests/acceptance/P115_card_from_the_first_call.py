#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 1: la tarjeta desde la primera llamada (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»), in decisionbits-product/plugin/taller/escenarios-P115.md:

1. La tarjeta desde la primera llamada (esencial). Dado un hilo con la carpeta conectada al que se le pasó la raíz y el
   proyecto, cuando empieza, su primera llamada pone la tarjeta de progreso «Decisionbits · TuOpinas · abriendo
   decisionbits-product/plugin» con tres pasos: «Listando la carpeta», «Trayendo guía, área y proyecto» y «Leyendo
   decisiones y sesiones». Cada paso se marca en el mismo mensaje que las llamadas de la apertura, sin vueltas de más, y
   la tarjeta acaba en «Listo» antes de la respuesta. Sin organización ni proyecto conocidos, dice «Decisionbits ·
   abriendo la memoria». La versión no va en la tarjeta: sale en la caja, cuando ya se leyó el `metodo.md` de la raíz.

How: the card is something Claude does, so what is checked is what tells Claude to do it: the start notice (start.sh run
as P102 runs it, with a HOME whose mnt/ holds a root) and the session skill (SKILL.md), which a thread loads to open its
full session. Both carry the card's title with the organization and the project as placeholders, the three steps and
«Listo» word for word, and «Decisionbits · abriendo la memoria»; the notice ties the card to a thread's first call, says
the steps are marked in the same message as the opening's calls, and that the version goes in the box, not in the card.
This file also keeps P115's helpers (the notice, the texts, the opening's RESPONSE).

Usage, from the repository root: python3 -I tests/acceptance/P115_card_from_the_first_call.py (0 passes, 1 fails, 2 not set up).
"""
import os, pathlib, re, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402  (the notice, a HOME with a root, near, the opening's blocks)

PLUGIN = D.PLUGIN
SESSION = D.SESSION
MIRROR = PLUGIN / "mirror.py"
STEPS = ("Listando la carpeta", "Trayendo guía, área y proyecto", "Leyendo decisiones y sesiones")
TITLE = re.compile(r"Decisionbits · <[^<>]*organi[sz]a[^<>]*> · abriendo <[^<>]*>")
NO_NAMES = "Decisionbits · abriendo la memoria"
OUTSIDE_LINE = "Decisionbits · trayendo el contexto…"


def notice():
    rc, out = D.notice(D.home_with_root(), D.REPO)
    if rc != 0 or "Minimal opening" not in out:
        raise flow.Montaje(f"start.sh did not inject the notice (exit {rc}): {out.strip()[:200]}")
    return out


def skill():
    return D.read(SESSION / "SKILL.md")


def minimal():
    return D.read(SESSION / "minimal.md")


def card_problems(name, text):
    p = []
    if not TITLE.search(text):
        p.append(f"{name} does not carry the card's title «Decisionbits · <organization> · abriendo <area>/<project>»")
    for s in STEPS + ("Listo", NO_NAMES):
        if f"«{s}»" not in text:
            p.append(f"{name} does not carry «{s}»")
    return p


def scenarios(rep):
    out, sk = notice(), skill()
    p = card_problems("the notice", out) + card_problems("session/SKILL.md", sk)
    if not D.near(out, r"\bthread\b", r"first call", r"progress", r"abriendo"):
        p.append("the notice does not say that a thread's first call puts the progress card")
    if not D.near(out, r"Listando la carpeta", r"same (message|answer)", r"opening"):
        p.append("the notice does not say each step is marked in the same message as the opening's calls")
    if not D.near(out, r"«Listo»", r"before the (answer|reply)"):
        p.append("the notice does not say the card ends in «Listo» before the answer")
    if not D.near(out, r"version", r"(not|never)[^.]{0,40}card|card[^.]{0,60}(not|never)", r"box"):
        p.append("the notice does not say the version goes in the box and not in the card")
    rep.escenario("La tarjeta desde la primera llamada (esencial)", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
