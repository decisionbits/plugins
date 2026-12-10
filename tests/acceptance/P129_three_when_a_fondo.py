#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 5: las tres lentes «a fondo», toque lo que toque.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

5. Dado que la persona pide «a fondo», entonces van las tres lentes, toque lo que toque.

How (the text of the skill): in «Step 1» of `skills/review/SKILL.md`, one unit says «a fondo» with the three lenses (or
errors, risks and objective) whatever the change touches («whatever», «regardless», «no matter» or «toque lo que
toque»).
Usage, from the repository root: python3 -I tests/acceptance/P129_three_when_a_fondo.py (0 passes, 1 fails, 2 could not be set up).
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
    if not R.some(s, r"a fondo", R.THREE, r"whatever|regardless|no matter|toque lo que toque|even if"):
        problems.append("no paragraph or row of «Step 1» says that «a fondo» gets the three lenses whatever the change touches")
    rep.escenario("5 · Las tres lentes «a fondo», toque lo que toque", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
