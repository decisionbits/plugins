#!/usr/bin/env python3
"""P120 · El icono de la persona en el tablero · scenario 14.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

14. Se ve una persona. Dado «Cómo se trabaja» en la pestaña «Desarrollo», entonces la etiqueta de una persona lleva una
    silueta de persona en SVG en línea, del color de la etiqueta, en lugar de la forma en CSS que hoy se ve como un punto.
    La de Claude sigue con el destello genérico: el logo de Claude necesita permiso previo de Anthropic.

How: over skills/board/view.html. P61 keeps SVG in the board for the project's kind only, so the silhouette is drawn in
CSS: the person's .qi is a head and shoulders made of two radial gradients in currentColor (the tag's colour), no longer
the rounded blob, and the page carries no more <svg than before; Claude's tag keeps its clip-path spark and Claude's logo
colour (#D97757) does not appear. How it looks is left to the verification on screen. (Scenario 14 says «SVG en línea»:
changed to CSS because of P61, pending the yes of Juanjo Jiménez-Alfaro, asked in decisionbits/plugins#201.)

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
    m = re.search(r'\[data-quien="persona"\] \.qi\{([^}]*)\}', v)
    if not m:
        p.append("view.html has no rule for the person's .qi")
    else:
        rule = m.group(1)
        if rule.count("radial-gradient") < 2 or "currentColor" not in rule:
            p.append("the person's .qi is not a silhouette (a head and shoulders, two radial gradients) in currentColor")
        if "border-radius" in rule:
            p.append("the person's .qi is still the rounded CSS blob")
    if len(re.findall(r"<svg", v)) > 2:
        p.append("view.html carries more <svg than the project's kind icons (P61)")
    if not re.search(r'\[data-quien="claude"\] \.qi\{clip-path', v):
        p.append("Claude's tag lost its generic spark")
    if re.search(r"#D97757", v, re.I):
        p.append("view.html carries Claude's logo colour #D97757")
    rep.escenario("Se ve una persona", p)


if __name__ == "__main__":
    flow.principal("P120", scenarios)
