#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 6: el tamaño mayor de lo que no se sabe.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

6. Dado que aún no hay diff, que no se sabe la base, que el `CLAUDE.md` no tiene la fila «Delicado» o que el plan no
   deja ver si la pieza es la última de su fase, entonces se toma el tamaño mayor de lo que no se sabe y la línea
   «Review:» dice por qué.

How (the text of the skill): in «Step 1» of `skills/review/SKILL.md`, within 600 characters of «larger», «largest»,
«bigger» or «mayor», the four cases (the diff, the base, the row «Delicado», the plan) and that the line «Review:» says
why.
Usage, from the repository root: python3 -I tests/acceptance/P129_larger_size_when_unknown.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402


def scenarios(rep):
    s = R.step1()
    problems = []
    anchor = r"\b(larger|largest|bigger|biggest|mayor)\b"
    if not re.search(anchor, s, re.I):
        problems.append("«Step 1» does not say that what is not known takes the larger size")
    else:
        for what, p in (("there is no diff yet", r"\bdiff\b"), ("the base is not known", r"\bbase\b"),
                        ("the CLAUDE.md has no row «Delicado»", r"Delicado"),
                        ("the plan does not show whether the piece is its phase's last", r"\bplan\b"),
                        ("the line «Review:» says why", r"Review:")):
            if not R.near(s, anchor, p):
                problems.append(f"«Step 1» does not say, by the larger size, the case where {what}")
        if not R.near(s, anchor, r"Review:", r"\bwhy\b|reason|because"):
            problems.append("«Step 1» does not say that the line «Review:» says why the larger size was taken")
    rep.escenario("6 · El tamaño mayor de lo que no se sabe", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
