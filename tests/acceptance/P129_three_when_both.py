#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 4: las tres lentes cuando toca algo delicado y cierra una fase.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

4. Dado un pull request que toca algo delicado y cierra una fase, entonces van las tres lentes, un revisor cada una.

How (the text of the skill): in «Step 1» of `skills/review/SKILL.md`, one unit names both, something delicate and
closing a phase, with the three lenses (or errors, risks and objective) and one reviewer each.
Usage, from the repository root: python3 -I tests/acceptance/P129_three_when_both.py (0 passes, 1 fails, 2 could not be set up).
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
    if not R.some(s, r"delicate|Delicado", R.CLOSES, R.THREE, r"\beach\b"):
        problems.append("no paragraph or row of «Step 1» says that a pull request that touches something delicate and closes "
                        "a phase gets the three lenses, one reviewer each")
    rep.escenario("4 · Las tres lentes cuando toca algo delicado y cierra una fase", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
