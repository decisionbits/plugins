#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 2: el paso 6 según cuántas personas.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

2. El paso 6 según cuántas personas. Dado el paso 6, entonces marca «Obligatorio» cuando «Acepta», «Construye» y
   «Administra» nombran a dos o más personas distintas, y «Guiado» cuando es una sola.

How: the page as P111_strength_on_a_scale.py runs it, with `dv.roles` written by hand ({"acepta", "construye",
"administra"}, lists of names). Step 6's data-col="fuerza" carries data-fuerza and aria-current="true" on the level:
- Ana accepts and builds, no «Administra»: «guiado»; Ana in the three: «guiado»; no roles at all: «guiado»;
- Ana accepts, Luis builds: «obligatorio»; Ana accepts and builds, Luis administers: «obligatorio» (Administra counts);
  Ana in the three and Luis also builds: «obligatorio».
The rest of the scale (its three levels, their texts and meanings) is scenario 1's and is checked here again on step 6.
Usage, from the repository root: python3 -I tests/acceptance/P111_step_six_by_people.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P111_strength_on_a_scale as S  # noqa: E402

CASES = (("Ana accepts and builds, no «Administra»", {"acepta": ["Ana"], "construye": ["Ana"]}, "guiado"),
         ("Ana accepts, builds and administers", {"acepta": ["Ana"], "construye": ["Ana"], "administra": ["Ana"]}, "guiado"),
         ("no roles", {"acepta": [], "construye": [], "administra": []}, "guiado"),
         ("Ana accepts, Luis builds", {"acepta": ["Ana"], "construye": ["Luis"]}, "obligatorio"),
         ("Ana accepts and builds, Luis administers", {"acepta": ["Ana"], "construye": ["Ana"], "administra": ["Luis"]},
          "obligatorio"),
         ("Ana in the three, Luis also builds", {"acepta": ["Ana"], "construye": ["Ana", "Luis"], "administra": ["Ana"]},
          "obligatorio"))


def scenarios(inf):
    problems = []
    for what, roles, want in CASES:
        a = S.area(S.dv(roles), problems, what)
        if a is None:
            continue
        st = W.step(a, "6", problems, what + ": ")
        if st is not None:
            S.scale_problems(st, "6", want, problems, what)
    inf.escenario("El paso 6 según cuántas personas", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
