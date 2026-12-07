#!/usr/bin/env python3
"""P98 · Their pieces open the same (scenarios of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07).

3. Their pieces open the same. With the phases unfolded, each phase and each piece opens its card like the others.

Over the plan of P98_what_folds.py with ver {fases: true}: P01, P02 and P03 carry data-pieza like P04, on the same tag,
and F1, F2 and F3 carry data-fase on a <button> like F4. The card itself is P61's.
Usage, from the repository root: python3 -I tests/acceptance/P98_pieces_open.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P98_what_folds as W  # noqa: E402


def scenarios(inf):
    problems = []
    f = W.plan_of(W.dev(), problems, {"fases": True})
    if f is not None:
        pz = {a.get("data-pieza"): tag for tag, a, _ in P61.with_tag(f, "data-pieza")}
        ref = pz.get("P04")
        for z in ("P01", "P02", "P03"):
            if z not in pz:
                problems.append(f"unfolded, «Plan» has no data-pieza=\"{z}\"")
            elif pz[z] != ref:
                problems.append(f"unfolded, {z} is a <{pz[z]}>, not a <{ref}> like P04")
        ph = {a.get("data-fase"): tag for tag, a, _ in P61.with_tag(f, "data-fase")}
        for x in ("F1", "F2", "F3"):
            if ph.get(x) != "button":
                problems.append(f"unfolded, {x} is {('a <' + ph[x] + '>') if x in ph else 'missing'}, not a <button> like F4")
    inf.escenario("Their pieces open the same", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
