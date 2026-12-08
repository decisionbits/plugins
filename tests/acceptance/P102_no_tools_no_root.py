#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

5. Neither tools nor a root in reach. Without the `device_*` tools and without a root the shell can read, the answer
   says in one line that it cannot open the memory and asks to connect the folder; it does not work on a project or
   write in the folder.

What carries it is the plugin's text, so the test reads it: the notice `hooks/start.sh` injects when there is no root
under `$HOME/mnt` (a HOME without `mnt/`) nor in the working folder (cwd and CLAUDE_PROJECT_DIR, a folder that holds only
a folder without guia.md and metodo.md), and the session skill's `SKILL.md` and `minimal.md`. Each says, close
together: without the device tools and without a root the shell can read, the answer says in one line that it cannot
open the memory, asks to connect the folder, and does not work on a project nor write in the folder.

Usage, from the repository root: python3 -I tests/acceptance/P102_no_tools_no_root.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (running start.sh, near())

SAYS = (r"without (the )?(device|device_)", r"root[^.]{0,60}shell can read|shell can(not|'t)? read",
        r"one line", r"(cannot|can't|can not) open the memory", r"connect (the|its|the memory's) folder",
        r"(does not|doesn't|never|not|nor) work on (a|the|any) project", r"(does not|doesn't|never|not|nor) write")


def no_root_anywhere():
    """The notice with no root under $HOME/mnt nor in the working folder: (exit code, text)."""
    cwd = W.tmp("aceptacion-p102-cwd-")
    (cwd / "Documentos").mkdir()
    (cwd / "Documentos" / "notas.md").write_text("# notas\n", encoding="utf-8")
    return W.notice(W.tmp("aceptacion-p102-home-"), cwd)


def scenarios(rep):
    p = []
    rc, text = no_root_anywhere()
    if rc != 0:
        raise flow.Montaje(f"start.sh exits with {rc}")
    for name, t in (("the notice without a root in reach", text), ("session/SKILL.md", W.read(W.SESSION / "SKILL.md")),
                    ("session/minimal.md", W.read(W.SESSION / "minimal.md"))):
        if not W.near(t, *SAYS):
            p.append(f"{name} does not say that without the device tools and without a root the shell can read, the "
                     "answer says in one line that it cannot open the memory, asks to connect the folder, and does not "
                     "work on a project nor write in the folder")
    rep.escenario("Neither tools nor a root in reach", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
