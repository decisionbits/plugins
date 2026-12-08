#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

7. A folder connected mid-conversation opens the session then. In a conversation or a thread that started without the
   memory's folder, as soon as the folder is connected, the minimal opening, and the full one if the work is of a
   project, run before reading or writing anything else in the folder; reading a file of the root directly before
   opening is not done.

What carries it is the plugin's text, so the test reads it: the notice `hooks/start.sh` injects, with a root mounted
under `$HOME/mnt` (as P89 runs it) and with none (a HOME without `mnt/`, from a working folder that is not a root), and
the session skill's `SKILL.md` and `minimal.md`. Each says, close together: when the memory's folder is connected in
the middle of a conversation or thread that started without it, the minimal opening (and the full one if the work is of
a project) runs at that moment, before reading or writing anything else in it, and no file of the root is read directly
before opening.

Usage, from the repository root: python3 -I tests/acceptance/P102_connected_mid_conversation.py (0 passes, 1 fails, 2
not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (running start.sh, near())
import P102_no_tools_no_root as N  # noqa: E402  (the notice with no root in reach)

SAYS = (r"connected (in the middle|mid-?conversation|midway|halfway|partway|later|during)", r"conversation", r"thread",
        r"minimal opening", r"full (one|opening|session)", r"project",
        r"before reading or writing", r"(no|not|never)\b[^.]{0,120}directly|directly[^.]{0,120}(is not|never|not)\b")


def scenarios(rep):
    p = []
    rc, mounted = W.notice(W.home_with_root(), W.REPO)
    if rc != 0:
        raise flow.Montaje(f"start.sh exits with {rc} with a root mounted")
    rc, none = N.no_root_anywhere()
    if rc != 0:
        raise flow.Montaje(f"start.sh exits with {rc} with no root in reach")
    for name, t in (("the notice with a root mounted", mounted), ("the notice with no root in reach", none),
                    ("session/SKILL.md", W.read(W.SESSION / "SKILL.md")), ("session/minimal.md", W.read(W.SESSION / "minimal.md"))):
        if not W.near(t, *SAYS):
            p.append(f"{name} does not say that when the memory's folder is connected in the middle of a conversation or "
                     "thread that started without it, the minimal opening (and the full one if the work is of a project) "
                     "runs then, before reading or writing anything else in it, and no file of the root is read directly "
                     "before opening")
    rep.escenario("A folder connected mid-conversation opens the session then", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
