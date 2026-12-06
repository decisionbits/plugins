#!/usr/bin/env python3
"""P95 · The opening under the 40 KB cut (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

13. The minimal opening. `open.py --minima` keeps its order and its box first.

How: open.py `--minima --cuenta` on P95_what_matters_first.py's sample root. Its headings come in the order 2.2.2 prints
them (METHOD, ORGANIZATION, ACCOUNT, PROJECTS BY AREA, CLAUDE OUTPUTS, RESPONSE), without WARNINGS nor GUIDE; and in
RESPONSE the box is the first thing: «The answer starts with this box» and, right after it, its first row
«| Decisionbits · Muestra · v… |».

Usage, from the repository root: python3 -I tests/acceptance/P95_minimal_opening.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P95_what_matters_first as W  # noqa: E402  (the sample root and running open.py)

ORDER = ["METHOD", "ORGANIZATION", "ACCOUNT", "PROJECTS BY AREA", "CLAUDE OUTPUTS", "RESPONSE"]   # open.py of 2.2.2


def scenarios(rep):
    root = W.write_root(W.root_files())
    rc, out, _ = W.opening(root, "--minima", "--cuenta", W.ANA)
    p = []
    if rc != 0:
        p.append(f"open.py --minima exited with {rc}: {out.strip()[-200:]}")
    else:
        hs = W.headings(out)
        if hs != ORDER:
            p.append(f"the minimal opening's headings are {' · '.join(hs)}, not {' · '.join(ORDER)}")
        r = [l for l in W.block(out, "RESPONSE").splitlines()[1:] if l.strip()]
        if len(r) < 2 or not r[0].startswith("The answer starts with this box") or not r[1].startswith("| Decisionbits · Muestra · v"):
            p.append(f"the minimal RESPONSE does not start with its box: {r[:2]}")
    rep.escenario("The minimal opening", p)


if __name__ == "__main__":
    flow.principal("P95", scenarios)
