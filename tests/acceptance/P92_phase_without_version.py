#!/usr/bin/env python3
"""P92 · A phase without a version (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

3. A phase without a version. Given the cell is empty or «—», the line shows no version, and the phase's card keeps
   «Versión: por fijar», as today.

As P92_phase_line_version.py reads the line: F3 «Pedidos» with an empty version and F4 «Envíos» with «—», their pieces
carrying versions of their own («2.0.0», «2.1.0», «2.2.0»): neither line shows a version number nor «—» (nor « · » after
the name), and tarjetaFase(dv, "F3") and tarjetaFase(dv, "F4") read «Versión» followed by «por fijar» (as the card
writes it today, «Versión» and its value in a <dl>; a colon between them also counts).
Usage, from the repository root: python3 -I tests/acceptance/P92_phase_without_version.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_phase_line_version as B  # noqa: E402  (dv with versions, how a phase line and its card are read)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    dv = B.dv_with({"F3": "", "F4": "—"}, {"P03": "2.0.0", "P04": "2.1.0", "P05": "2.2.0"})
    lines = B.phase_lines(dv, problems)
    if lines is not None:
        for fid, name, cell in (("F3", "Pedidos", "empty"), ("F4", "Envíos", "«—»")):
            t = lines.get(fid)
            if t is None:
                problems.append(f"«Plan» has no data-fase=\"{fid}\"")
                continue
            if B.VERSION_RE.search(t) or "—" in t or re.search(re.escape(f"{fid} · {name}") + r"\s*·", t):
                problems.append(f"the line of {fid}, with its version {cell}, shows a version: «{t[:160]}»")
    for fid, cell in (("F3", "empty"), ("F4", "«—»")):
        c = B.card("tarjetaFase", dv, fid, problems)
        if c is not None and not re.search(r"Versión\s*:?\s*por fijar", c):
            problems.append(f"the card of {fid}, with its version {cell}, does not say «Versión: por fijar»: «{c[:200]}»")
    inf.escenario("A phase without a version", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
