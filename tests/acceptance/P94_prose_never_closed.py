#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

6. Prose is never read as closed. Given a live project whose line says «phase 1 closed on 2026-10-22» without the
   marker, when `rutas` runs, then it still asks for its `decisiones.md`.

How: P94_absolute_paths.py's sample root with three live projects in `ventas` whose lines speak of closing without
starting with the marker: `- `piloto/` — la fase 1 cerrada el 2026-10-22; sigue la fase 2`, `- `trimestre/` — cerrado
el trimestre de octubre, se abre el siguiente` (the word at the start, without the colon) and `- `contrato/` — el
contrato, con la negociación cerrado: firmado en octubre` (the colon, not at the start). The session's rounds for
`ventas/portal` over an empty copy ask for the three `decisiones.md`.

Usage, from the repository root: python3 -I tests/acceptance/P94_prose_never_closed.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as A  # noqa: E402  (the sample root and the rounds)

LIVE = {"piloto": "la fase 1 cerrada el 2026-10-22; sigue la fase 2",
        "trimestre": "cerrado el trimestre de octubre, se abre el siguiente",
        "contrato": "el contrato, con la negociación cerrado: firmado en octubre"}


def scenarios(rep):
    files = A.sample(ventas_lines=["- `portal/` — el portal"] + [f"- `{s}/` — {d}" for s, d in LIVE.items()])
    for s in LIVE:
        files.update(A.project(f"ventas/{s}", s))
    root = A.write_root(files)
    rounds, asked, p = A.relative_rounds(root, A.new_copy())
    for s, d in LIVE.items():
        if f"ventas/{s}/decisiones.md" not in asked:
            p.append(f"rutas does not ask for ventas/{s}/decisiones.md, a live project whose line says «{d}»")
    rep.escenario("Prose is never read as closed", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
