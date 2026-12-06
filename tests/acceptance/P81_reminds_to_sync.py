#!/usr/bin/env python3
"""P81 · Reminds to sync (scenario approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí», for 2.2.2,
decisionbits-product/plugin#2026-12-06-2).

8. Reminds to sync. Given the follow-up was asked for in a conversation, when it saves the new entry, then it ends with
   the line «Si tienes tablero, sincronízalo para verlo».

Through follow_up.py --save, run as P81_never_gh.py runs it (fake `gh`, the fake GitHub, no token), over
test_follow_up.py's sample root: it exits with 0 and its output carries that line after «Saved in»; and when nothing is
saved (a private repository without access, exit 3), the line does not come out, since there is nothing new to see.
Usage, from the repository root: python3 -I tests/acceptance/P81_reminds_to_sync.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)

LINE = "Si tienes tablero, sincronízalo para verlo"


def scenarios(inf):
    problems = []
    gh = G.FakeGitHub(G.routes())
    r = G.follow_up_root()
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url)
    if rc != 0:
        problems.append(f"follow_up.py --save on a public repository exited with {rc}, not 0: {G.short(out + err, 300)}")
    elif LINE not in out:
        problems.append(f"the output of follow_up.py --save does not say «{LINE}»: {G.short(out, 300)}")
    elif "Saved in" in out and out.index(LINE) < out.index("Saved in"):
        problems.append(f"«{LINE}» comes before «Saved in», not at the end")
    gh = G.FakeGitHub(G.routes(), private={G.REPOSITORY})
    rc, out, err, ran, asked = G.follow_up(G.follow_up_root(G.PREVIOUS), api=gh.url)
    if rc != 3:
        problems.append(f"follow_up.py --save on a private repository without access exited with {rc}, not 3: {G.short(out + err, 300)}")
    elif LINE in out + err:
        problems.append(f"follow_up.py says «{LINE}» although it saved nothing (exit 3)")
    inf.escenario("Reminds to sync", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
