#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

4. The start notice finds the root in the session's folder. When the session's working folder is a root, or holds one
   at its first level, the start notice brings the minimal opening with that path, as it does today with `$HOME/mnt`.

How: `hooks/start.sh` run as P89 runs it, but with a HOME that has no `mnt/` (and, once, an empty `mnt/`), from a working
folder (the process's cwd, and CLAUDE_PROJECT_DIR set to it) that is:
- P102_direct_opening.py's sample root itself;
- a folder that holds that root at its first level, beside a folder that is not a root.
Each time the notice carries the minimal opening with that root's absolute path: `open.py`, the path and `--directa`
within a few lines of each other, and the line «PLUGIN <path>». From a working folder that is neither (it holds only a
folder without guia.md and metodo.md), the notice names neither that folder nor the one inside it: it does not invent a
root.

Usage, from the repository root: python3 -I tests/acceptance/P102_notice_finds_the_root.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, shutil, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (the sample root and running start.sh)


def brings_root(text, root):
    return (W.near(text, re.escape(str(root)), r"open\.py", r"--directa", span=400)
            and re.search(r"^PLUGIN /", text, re.M) is not None)


def not_a_root(parent):
    d = parent / "Documentos"
    d.mkdir(parents=True, exist_ok=True)
    (d / "notas.md").write_text("# notas\n", encoding="utf-8")
    return d


def scenarios(rep):
    p = []
    root = W.sample_root()
    holder = W.tmp("aceptacion-p102-drive-") / "Unidad compartida"
    holder.mkdir()
    shutil.copytree(root, holder / "Muestra")
    not_a_root(holder)
    cases = [("the working folder is the root, HOME without mnt/", W.tmp("aceptacion-p102-home-"), root, root),
             ("the working folder is the root, HOME with an empty mnt/", None, root, root),
             ("the working folder holds the root at its first level", W.tmp("aceptacion-p102-home-"), holder, holder / "Muestra")]
    empty = W.tmp("aceptacion-p102-home-")
    (empty / "mnt").mkdir()
    for what, home, cwd, expected in cases:
        rc, text = W.notice(home or empty, cwd)
        if rc != 0:
            p.append(f"{what}: start.sh exits with {rc}")
        elif not brings_root(text, expected):
            p.append(f"{what}: the notice does not bring the minimal opening with {expected} (open.py, that path and "
                     "--directa) and its PLUGIN line")
    neither = W.tmp("aceptacion-p102-cwd-")
    inside = not_a_root(neither)
    rc, text = W.notice(W.tmp("aceptacion-p102-home-"), neither)
    if rc != 0:
        p.append(f"a working folder that is not a root: start.sh exits with {rc}")
    else:
        for d in (neither, inside):
            if str(d) in text:
                p.append(f"from a working folder that is not a root nor holds one, the notice names {d}")
    rep.escenario("The start notice finds the root in the session's folder", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
