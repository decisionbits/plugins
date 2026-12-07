#!/usr/bin/env python3
"""P98 · A phase without pieces (scenarios of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07).

4. A phase without pieces does not fold by deduction, only if the plan says «cerrada».

Two plans: F1 «en curso» without pieces and F2 «pendiente» with P01 pending: nothing folds, no data-fases-cerradas, both
show; F1 «cerrada» without pieces and F2 as before: F1 folds, data-fases-cerradas="1", the line says «1 fase terminada ·
0 piezas».
Usage, from the repository root: python3 -I tests/acceptance/P98_phase_without_pieces.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P98_what_folds as W  # noqa: E402


def scenarios(inf):
    problems = []
    plan = [W.phase("F1", "Base", "en curso", []), W.phase("F2", "Catálogo", "pendiente", ["P01"])]
    f = W.plan_of(W.dev(plan, {"P01": None}), problems)
    if f is not None:
        if W.phases_shown(f) != ["F1", "F2"] or W.folded_count(f):
            problems.append(f"an «en curso» phase without pieces: «Plan» shows {W.phases_shown(f)} and folds {W.folded_count(f)}, "
                            "not F1 and F2 with nothing folded")
    plan[0]["estado"] = "cerrada"
    f = W.plan_of(W.dev(plan, {"P01": None}), problems)
    if f is not None:
        if W.phases_shown(f) != ["F2"] or W.folded_count(f) != ["1"]:
            problems.append(f"a «cerrada» phase without pieces: «Plan» shows {W.phases_shown(f)} and folds {W.folded_count(f)}, "
                            "not F2 with F1 folded")
        c = W.fold_control(f)
        if c and not re.search(r"1 fase terminada\b", c[2]):
            problems.append(f"one folded phase: the line says «{c[2][:120]}», not «1 fase terminada · 0 piezas»")
    inf.escenario("A phase without pieces", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
