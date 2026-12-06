#!/usr/bin/env python3
"""P81 · A private repository without access (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»; 5 changed
with his yes of 2026-12-06, «Sin token, privados desde la nube», and again for 2.2.2 with his yes of 2026-12-06,
decisionbits-product/plugin#2026-12-06-2: the board's task no longer runs the follow-up, so its notice on the tab left).

5. A private repository without access. Given a repository GitHub does not answer without credentials, when the
   follow-up runs, then nothing is saved and it says «falta acceso de GitHub a <repo>» and that it is read from a cloud
   session with the repository attached, not «no encontrado».

follow_up.py --save, run as P81_never_gh.py runs it, against the fake GitHub with muestra/portal private (404 without
credentials, as GitHub answers): it exits with 3, the root stays the same byte for byte (with an earlier
seguimiento.md), and its output says «falta acceso de GitHub a muestra/portal», names the cloud session, and not «no
encontrado». Added: with the computer's GH_TOKEN and GITHUB_TOKEN set, it still sends no credential and saves nothing.
Usage, from the repository root: python3 -I tests/acceptance/P81_private_without_access.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)

SAYS = f"falta acceso de GitHub a {G.REPOSITORY}"
CLOUD = "sesión en la nube"
NOT_FOUND = "no encontrado"


def scenarios(inf):
    problems = []
    # the follow-up against a private repository
    gh = G.FakeGitHub(G.routes(), private={G.REPOSITORY})
    r = G.follow_up_root(G.PREVIOUS)
    before = G.snapshot(r)
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url)
    if rc != 3:
        problems.append(f"follow_up.py --save on a private repository without access exited with {rc}, not 3"
                        + (" (it ran `gh`)" if ran else "") + f": {G.short(out + err, 300)}")
    if G.snapshot(r) != before:
        problems.append("follow_up.py --save on a private repository without access changed the folder")
    if SAYS not in out + err:
        problems.append(f"the output of follow_up.py does not say «{SAYS}»: {G.short(out + err, 300)}")
    elif CLOUD not in out + err:
        problems.append(f"the output of follow_up.py does not say how to read it («{CLOUD}»): {G.short(out + err, 300)}")
    if NOT_FOUND in (out + err).lower():
        problems.append(f"the output of follow_up.py says «{NOT_FOUND}»")
    # Added: with the computer's credentials set, none is sent and nothing is saved
    gh = G.FakeGitHub(G.routes(), private={G.REPOSITORY})
    r = G.follow_up_root(G.PREVIOUS)
    before = G.snapshot(r)
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url, token=G.TOKEN)
    if rc != 3 or G.snapshot(r) != before or any(a for _, a in gh.requests):
        problems.append(f"(added) with the computer's GH_TOKEN and GITHUB_TOKEN set, follow_up.py --save on the private "
                        f"repository exited with {rc}, changed the folder or sent a credential: {G.short(out + err, 300)}")
    inf.escenario("A private repository without access", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
