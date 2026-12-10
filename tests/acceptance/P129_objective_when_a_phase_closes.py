#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 3 (esencial): la lente de objetivo cuando cierra una fase.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

3. (esencial) Dado el pull request que cierra una fase, cuando la sesión dimensiona la revisión, entonces añade la
   lente de objetivo, que pone cada línea del alcance del proyecto como entregada, planificada para una fase nombrada o
   retirada por una decisión (#2026-12-07-3).

Definition approved with the scenarios: «Cierra una fase»: el pull request de la versión que resuelve la última pieza de
una fase del plan.

How (the text of the skill): in «Step 1» of `skills/review/SKILL.md`, one unit says that the pull request that closes
a phase (the version's that resolves a phase's last piece: «last piece», «closes … phase») gets the objective lens; and the
skill still says that this lens puts each line of the scope as delivered, planned for a named phase or withdrawn by a
decision (decisionbits-product/method#2026-12-07-3).
Usage, from the repository root: python3 -I tests/acceptance/P129_objective_when_a_phase_closes.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402


def scenarios(rep):
    s = R.step1()
    skill = R.read(R.SKILL)
    problems = []
    if not R.some(s, R.CLOSES, r"objective"):
        problems.append("no paragraph or row of «Step 1» says that the pull request that closes a phase gets the objective lens")
    if not R.near(s, r"last piece", r"phase", r"version"):
        problems.append("«Step 1» does not say that closing a phase is the version's pull request that resolves the last "
                        "piece of a phase of the plan")
    if not R.near(skill, r"scope", r"delivered", r"planned", r"named", r"withdrawn", r"2026-12-07-3"):
        problems.append("the skill no longer says that the objective lens puts each line of the scope as delivered, planned "
                        "for a named phase or withdrawn by a decision (#2026-12-07-3)")
    rep.escenario("3 · La lente de objetivo cuando cierra una fase (esencial)", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
