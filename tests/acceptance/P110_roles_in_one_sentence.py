#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 2: los roles en una frase.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

2. Los roles en una frase. Dada la sección «Desarrollo» del `proyecto.md`, entonces arriba dice quién construye y quién
   acepta, con sus nombres: «Juanjo Jiménez-Alfaro construye y acepta», o «Ana construye; Luis acepta».

How: the page as P110_how_we_work_in_its_place.py runs it, with `dv.roles` ({"construye": [names], "acepta": [names]})
written by hand. Inside «Cómo se trabaja», before its first step, one element data-roles whose text is:
- {construye: [Juanjo Jiménez-Alfaro], acepta: [Juanjo Jiménez-Alfaro]}: «Juanjo Jiménez-Alfaro construye y acepta»;
- {construye: [Ana], acepta: [Luis]}: «Ana construye; Luis acepta»;
- {construye: [Ana, Beto], acepta: [Luis]}: it has «Ana y Beto» and «Luis acepta», and not «construye y acepta»;
- {construye: [Ana, Luis], acepta: [Luis, Ana]}, the same set in another order: «… construye y acepta», with both names.
The text is compared with its spaces collapsed; a final period is allowed. «Arriba» is read as before the first step.
Usage, from the repository root: python3 -I tests/acceptance/P110_roles_in_one_sentence.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402  (what the board receives, the page, the steps' block)

JUANJO = "Juanjo Jiménez-Alfaro"


def roles_text(roles, problems, what):
    """The text of the data-roles element of «Cómo se trabaja», or None with the reason."""
    h = W.page(W.dv_with(roles=roles), problems)
    a = W.area(h, problems) if h is not None else None
    if a is None:
        return None
    el, at = W.element(a, "data-roles")
    if at < 0:
        problems.append(f"{what}: «{W.TITLE}» has no element data-roles")
        return None
    first = [W.element(a, "data-paso", n)[1] for n in W.steps_order(a)]
    if first and at > min(first):
        problems.append(f"{what}: the roles' sentence comes after the steps, not at the top")
    return W.text(el).rstrip(".").strip()


def scenarios(inf):
    problems = []
    cases = ((f"{JUANJO} builds and accepts", {"construye": [JUANJO], "acepta": [JUANJO]}, f"{JUANJO} construye y acepta"),
             ("Ana builds, Luis accepts", {"construye": ["Ana"], "acepta": ["Luis"]}, "Ana construye; Luis acepta"))
    for what, roles, want in cases:
        got = roles_text(roles, problems, what)
        if got is not None and got != want:
            problems.append(f"{what}: the sentence is «{got}», not «{want}»")
    what = "Ana and Beto build, Luis accepts"
    got = roles_text({"construye": ["Ana", "Beto"], "acepta": ["Luis"]}, problems, what)
    if got is not None:
        if "Ana y Beto" not in got or "Luis acepta" not in got or "construye y acepta" in got:
            problems.append(f"{what}: the sentence is «{got}», not «Ana y Beto construye; Luis acepta» "
                            "(several names joined with « y »)")
    what = "Ana and Luis build, Luis and Ana accept"
    got = roles_text({"construye": ["Ana", "Luis"], "acepta": ["Luis", "Ana"]}, problems, what)
    if got is not None and (not got.endswith("construye y acepta") or "Ana" not in got or "Luis" not in got
                            or ";" in got):
        problems.append(f"{what}: the sentence is «{got}», not «<both names> construye y acepta» (the same set)")
    inf.escenario("Los roles en una frase", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
