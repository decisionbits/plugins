#!/usr/bin/env python3
"""P92 · A phase over several versions (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

2. A phase over several versions. Given the cell says «2.1.0 a 2.2.3», the line shows it as written. The board never
   computes a range from the pieces.

As P92_phase_line_version.py reads the line: F3 «Pedidos» with «2.1.0 a 2.2.3» in its version and its pieces P03 and P04
with versions of their own («2.0.0» and «2.4.0», which a computed range would show), the line of F3 reads «F3 · Pedidos ·
2.1.0 a 2.2.3» before its count and names neither «2.0.0» nor «2.4.0». «Never computes a range»: F4 «Envíos», with no
version and its piece P05 at «2.3.0», shows no version number in its line.
Usage, from the repository root: python3 -I tests/acceptance/P92_phase_over_versions.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_phase_line_version as B  # noqa: E402  (dv with versions and how a phase line is read)


def scenarios(inf):
    problems = []
    dv = B.dv_with({"F3": "2.1.0 a 2.2.3", "F4": ""}, {"P03": "2.0.0", "P04": "2.4.0", "P05": "2.3.0"})
    lines = B.phase_lines(dv, problems)
    if lines is not None:
        B.line_shows(lines, "F3", "F3 · Pedidos · 2.1.0 a 2.2.3", 2, problems, "with F3 at «2.1.0 a 2.2.3»")
        t3 = lines.get("F3") or ""
        for v in ("2.0.0", "2.4.0"):
            if v in t3:
                problems.append(f"the line of F3 names its piece's version «{v}»: «{t3[:160]}»")
        t4 = lines.get("F4")
        if t4 is not None and B.VERSION_RE.search(t4):
            problems.append(f"the line of F4, with no version and its piece at «2.3.0», shows a version: «{t4[:160]}»")
    inf.escenario("A phase over several versions", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
