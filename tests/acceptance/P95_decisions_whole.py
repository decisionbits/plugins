#!/usr/bin/env python3
"""P95 · The opening under the 40 KB cut (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

11. Decisions whole. The five most recent decisions print as today, with their «Por qué» and «Descartado».

How: open.py (`--cuenta`, `--sin-fechas`) on P95_what_matters_first.py's sample root, with seven decisions in
`ventas/portal/decisiones.md`, each with a «Por qué» and a «Descartado» of its own words over several lines. The DECISIONS
block carries the five most recent entries whole, every line of each, and none of the two oldest.

Usage, from the repository root: python3 -I tests/acceptance/P95_decisions_whole.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P95_what_matters_first as W  # noqa: E402  (the sample root and running open.py)


def entry(i):
    d = f"2026-11-{10 + i:02d}"
    return (f"## {d} · Decisión número {i}\nDecidió: Ana Pérez\n"
            f"Por qué: la razón {i} es que el portal necesita el paso {i} antes de la fase siguiente,\n"
            f"y sin él la fase {i + 1} no arranca.\n"
            f"Descartado: la alternativa {i}, porque costaba el doble y retrasaba el paso {i}.\n"
            f"Afecta a: ventas/campana")


def scenarios(rep):
    entries = [entry(i) for i in range(7, 0, -1)]   # newest on top
    root = W.write_root(W.root_files(**{"ventas/portal/decisiones.md": "# Decisiones\n\n" + "\n\n".join(entries) + "\n"}))
    rc, out, _ = W.opening(root, "ventas/portal", "--cuenta", W.ANA, "--sin-fechas")
    p = []
    if rc != 0:
        p.append(f"open.py exited with {rc}: {out.strip()[-200:]}")
    else:
        b = W.block(out, "DECISIONS")
        if not b:
            p.append("open.py prints no DECISIONS block")
        for e in entries[:5]:
            for l in e.split("\n"):
                if l not in b:
                    p.append(f"DECISIONS does not carry «{l}»")
        for e in entries[5:]:
            if e.split("\n")[0] in b:
                p.append(f"DECISIONS carries «{e.split(chr(10))[0]}», not among the five most recent")
        if "Por qué:" not in b or "Descartado:" not in b:
            p.append("DECISIONS carries no «Por qué» or no «Descartado»")
    rep.escenario("Decisions whole", p)


if __name__ == "__main__":
    flow.principal("P95", scenarios)
