#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

2. Windows. Given `--origen` is a Windows path (`C:\\…` or `G:\\…`), then each path uses `\\` after the root.

How: P94_absolute_paths.py's sample root and an empty copy; round by round, `rutas` without `--origen` and with
`--origen "G:\\Mi unidad\\Raiz"` (a Google Drive for desktop drive), and with `--origen "C:\\Users\\ana\\Raiz"`: each path
with `--origen` is the root, `\\` and the relative path with `\\` in place of `/`, in JSON lists of at most 50.

Usage, from the repository root: python3 -I tests/acceptance/P94_windows.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as A  # noqa: E402  (the sample root and the rounds)


def scenarios(rep):
    root = A.write_root(A.sample())
    p = []
    for origin in ("G:\\Mi unidad\\Raiz", "C:\\Users\\ana\\Raiz"):
        p += [f"with --origen «{origin}»: {x}" for x in A.both_ways(root, origin, sep="\\")]
    rep.escenario("Windows", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
