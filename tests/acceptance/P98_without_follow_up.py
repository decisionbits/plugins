#!/usr/bin/env python3
"""P98 · Without follow-up (scenarios of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07).

5. Without follow-up the pieces have no state: only the phases the plan marks «cerrada» fold.

The plan of P98_what_folds.py with every piece without a state: F1 and F3 fold (data-fases-cerradas="2"), and F2, F4 and
F5 show, in that order.
Usage, from the repository root: python3 -I tests/acceptance/P98_without_follow_up.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P98_what_folds as W  # noqa: E402


def scenarios(inf):
    problems = []
    f = W.plan_of(W.dev(states={}), problems)
    if f is not None:
        if W.phases_shown(f) != ["F2", "F4", "F5"]:
            problems.append(f"without states, «Plan» shows {W.phases_shown(f)}, not [F2, F4, F5]")
        if W.folded_count(f) != ["2"]:
            problems.append(f"without states, the folded phases are {W.folded_count(f)}, not one element data-fases-cerradas=\"2\"")
    inf.escenario("Without follow-up", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
