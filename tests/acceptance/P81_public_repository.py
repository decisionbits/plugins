#!/usr/bin/env python3
"""P81 · Public repository (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

7. Public repository. Given a public repository and no token, when the follow-up runs, then it reads it anonymously and
   saves the entry.

Through follow_up.py --save, run as P81_never_gh.py runs it (fake `gh`, the fake GitHub, no token), over
test_follow_up.py's sample root (decided in the scenarios' brief): it exits with 0, no request carries «Authorization»,
and seguimiento.md carries the new entry with each piece's state as test_follow_up.py's pull requests give it, without
releases: P01 entregada, P02 en curso, P03 revertida, P04 pendiente.
Usage, from the repository root: python3 -I tests/acceptance/P81_public_repository.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    gh = G.FakeGitHub(G.routes())
    r = G.follow_up_root()
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url)
    f = r / G.FOLLOW_UP_PATH
    if rc != 0:
        problems.append(f"follow_up.py --save on a public repository without a token exited with {rc}, not 0"
                        + (" (it ran `gh`)" if ran else "") + f": {G.short(out + err, 300)}")
    if not gh.requests:
        problems.append(f"follow_up.py made no request to the API at {G.API_ENV}")
    authorized = [p for p, a in gh.requests if a]
    if authorized:
        problems.append(f"{len(authorized)} requests carry «Authorization» without a token (the first: {authorized[0]})")
    if not f.is_file():
        problems.append(f"follow_up.py --save did not save {G.FOLLOW_UP_PATH}")
    else:
        t = f.read_text(encoding="utf-8")
        for pid, state in G.STATES.items():
            if not re.search(r"^\| " + pid + r" \| " + re.escape(state) + r" \|", t, re.M):
                problems.append(f"the saved entry does not say «| {pid} | {state} |»")
    inf.escenario("Public repository", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
