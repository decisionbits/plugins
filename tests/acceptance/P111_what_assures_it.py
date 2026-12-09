#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 3: qué lo asegura, en una frase llana.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

3. Qué lo asegura, en una frase llana. Dado un paso cuya fuerza lleva más que el nivel (los pasos 3, 4, 5, 6 y 8),
   entonces bajo «Cómo se hace» sale, sin rótulo y en gris, una frase fija del kit que dice quién lo asegura y cómo, en
   palabras de quien usa el tablero: 3 «Antes de empezar, Claude revisa que el plan y lo que pide estén montados.»; 4
   «GitHub no deja unir si fallan las pruebas de aceptación.»; 5 «GitHub no deja unir sin la revisión anotada; lo demás
   lo compruebas tú al aceptar.»; 6 con una persona «Como eres la única persona, depende de que solo unas lo que
   aceptaste; con dos o más, GitHub lo exigiría.» y con dos o más «GitHub no deja unir sin el sí de quien acepta.»; 8
   «Antes de tu sí, el pull request te pide anotar lo que faltó al usarlo.». Los pasos 1, 2 y 7 no la llevan.

How: the page as P111_strength_on_a_scale.py runs it. Steps 3, 4, 5, 6 and 8 hold exactly one element data-asegura,
placed after their element data-col="como", whose text is the sentence exactly (spaces collapsed: «sin rótulo» is read as
nothing before or after it); 1, 2 and 7 hold none. Step 6's sentence with Ana Pérez building and Luis Gómez accepting (two
people) and with Ana building and accepting, no «Administra» (one). The grey is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P111_what_assures_it.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P111_strength_on_a_scale as S  # noqa: E402
import re  # noqa: E402


def check(st, n, want, problems, what):
    found = re.findall(r"\sdata-asegura\b", st)
    if want is None:
        if found:
            problems.append(f"{what}: step {n} holds {len(found)} element(s) data-asegura (it must hold none)")
        return
    if len(found) != 1:
        problems.append(f"{what}: step {n} holds {len(found)} elements data-asegura, not one")
        if not found:
            return
    el, at = W.element(st, "data-asegura")
    if W.text(el) != want:
        problems.append(f"{what}: step {n}'s data-asegura says «{W.text(el)[:200]}», not «{want}»")
    c = S.column(st, "como")
    if c is None:
        problems.append(f"{what}: step {n} has no element data-col=\"como\"")
    elif at < c[2] + len(c[1]):
        problems.append(f"{what}: step {n}'s data-asegura is not after its data-col=\"como\"")


def scenarios(inf):
    problems = []
    for what, roles, six in (("two people (Ana Pérez builds, Luis Gómez accepts)",
                              {"construye": [W.BUILDS], "acepta": [W.ACCEPTS]}, S.ASSURES_6_MANY),
                             ("one person (Ana Pérez builds and accepts)",
                              {"construye": [W.BUILDS], "acepta": [W.BUILDS]}, S.ASSURES_6_ONE)):
        a = S.area(S.dv(roles), problems, what)
        if a is None:
            continue
        for n, st in S.steps(a, problems, what).items():
            check(st, n, six if n == "6" else S.ASSURES.get(n), problems, what)
    inf.escenario("Qué lo asegura, en una frase llana", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
