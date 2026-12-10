#!/usr/bin/env python3
"""P120 · El icono de la persona en el tablero · scenario 14.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

14. Se ve una persona. Dado «Cómo se trabaja» en la pestaña «Desarrollo», entonces la etiqueta de una persona lleva una
    silueta de persona en SVG en línea, del color de la etiqueta, en lugar de la forma en CSS que hoy se ve como un punto.
    La de Claude sigue con el destello genérico: el logo de Claude necesita permiso previo de Anthropic.

How: over skills/board/view.html. The tag a person gets carries an inline <svg> drawn with currentColor (the tag's
colour), and the CSS rule that rounded the person's .qi into a blob is gone; Claude's tag keeps its clip-path spark and
no <svg> with Claude's logo colour (#D97757) appears. How it looks is left to the verification on screen.

Usage, from the repository root: python3 -I tests/acceptance/P120_person_icon.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402

VIEW = D.PLUGIN / "skills" / "board" / "view.html"


def scenarios(rep):
    if not VIEW.is_file():
        raise flow.Montaje(f"view.html is not at {VIEW}")
    v = VIEW.read_text(encoding="utf-8")
    p = []
    m = re.search(r"const ICONO_PERSONA\s*=\s*`([^`]*)`", v)
    if not m:
        p.append("view.html has no ICONO_PERSONA: the person's tag has no inline SVG")
    else:
        svg = m.group(1)
        if "<svg" not in svg or "currentColor" not in svg:
            p.append("ICONO_PERSONA is not an inline <svg> drawn with currentColor")
        if 'aria-hidden="true"' not in svg:
            p.append("ICONO_PERSONA is not hidden from screen readers (the tag's text names the person)")
    if not re.search(r"persona[^\n]{0,200}ICONO_PERSONA|ICONO_PERSONA[^\n]{0,200}persona", v):
        p.append("the person's tag does not use ICONO_PERSONA")
    if re.search(r'\[data-quien="persona"\] \.qi\{border-radius', v):
        p.append("the CSS blob for the person's .qi is still there")
    if not re.search(r'\[data-quien="claude"\] \.qi\{clip-path', v):
        p.append("Claude's tag lost its generic spark")
    if re.search(r"#D97757", v, re.I):
        p.append("view.html carries Claude's logo colour #D97757")
    rep.escenario("Se ve una persona", p)


if __name__ == "__main__":
    flow.principal("P120", scenarios)
