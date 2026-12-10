#!/usr/bin/env python3
"""P84 · What is left over and the binaries nobody names, in the maintenance · scenario 9 (a folder that cannot be
listed).

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10), for version 2.3.7 (F23):

9. Given a project whose `entregables/` or `taller/` cannot be listed, when the maintenance runs, then BINARIES carries
   «<area>/<project>: entregables/ not looked at» (or `taller/`) and NOT_REVIEWED names it, and the root does not say
   «(all named)». The test exits 77 when it runs as root, where a folder without permissions can still be listed.

How: as P84_leftovers_and_binaries.py, whose root, run and reading of the blocks it uses, with `ventas/campana/
entregables/` and `ventas/feria/taller/` left with `chmod 000` (each holds a file) and no other binary in the root.
Their permissions are given back before the temporary folder is removed. As root (os.geteuid() == 0) it does not run:
it says why and ends «RESULTADO: saltada» with exit 77. How it is read is in SUMMARY.md, section P84.
Usage, from the repository root: python3 -I tests/acceptance/P84_unreadable_folder.py (0 passes, 1 fails, 77 skipped,
2 could not be set up).
"""
import atexit, os, pathlib, stat, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P84_leftovers_and_binaries as A  # noqa: E402  (the root, the run, how the blocks are read)

CLOSED = (("ventas/campana", "entregables"), ("ventas/feria", "taller"))


def scenario_9(inf):
    p = []
    files = {f"{proj}/{sub}/oculto.pdf": "x" for proj, sub in CLOSED}
    root = A.root_of([("ventas", "campana", "Ana Pérez"), ("ventas", "feria", "Ana Pérez")], files)
    for proj, sub in CLOSED:
        d = root / proj / sub
        os.chmod(d, 0)
        atexit.register(os.chmod, d, stat.S_IRWXU)   # runs before the folder's removal (registered after it)
    rc, out = A.maint(root)
    A.ran(p, rc, out, "entregables/ and taller/ without permissions")
    bins, _ = A.binaries(out)
    if not A.no_block(p, bins, "BINARIES", out):
        for proj, sub in CLOSED:
            want = f"{proj}: {sub}/ not looked at"
            if want not in bins:
                p.append(f"BINARIES does not carry «{want}»: «{A.said(bins)}»")
        if "(all named)" in bins:
            p.append(f"BINARIES says «(all named)» with two folders it could not look at: «{A.said(bins)}»")
    nr = A.lines_of(out, "NOT_REVIEWED")
    if not A.no_block(p, nr, "NOT_REVIEWED", out):
        for proj, sub in CLOSED:
            if not any(proj in l and sub in l for l in nr):
                p.append(f"NOT_REVIEWED does not name {proj}'s {sub}/: «{A.said(nr)}»")
    inf.escenario("9 · A folder that cannot be listed", p)


if __name__ == "__main__":
    if getattr(os, "geteuid", lambda: -1)() == 0:
        print("  saltada P84 · 9 · A folder that cannot be listed: it runs as root, which lists a folder without permissions")
        print("RESULTADO: saltada", flush=True)
        sys.exit(77)
    flow.principal("P84", scenario_9)
