#!/usr/bin/env python3
"""P127 · El texto de la ventana de la pieza · scenarios 17 to 19.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 («sí … Adelante, va en esta versión», thread «Seguir con el plugin tras
la 2.3.6»), in decisionbits-product/plugin/taller/escenarios-F23.md, without the consultation model's review: a very basic piece, only one paragraph's style.

17. Dado un plan con una pieza que dice qué entrega, cuando abro su ventana en el tablero, veo el título en negrita y la
   descripción en texto normal, sin negrita.
18. Dada una pieza que no dice qué entrega, cuando abro su ventana, sigue saliendo «El plan no dice qué entrega.», igual
   que hoy.
19. Dada una fase, cuando abro su ventana, «Listo cuando» se ve igual que hoy. (esencial)

How: over skills/board/view.html. In tarjetaPieza the paragraph of «entrega» carries the class of the phase's body text
(.pq), not .lead, and .pq has no bold; the title stays in the modal's header (marcoModal). The empty case keeps its
paragraph .vacio and its text. tarjetaFase keeps its objective in .lead, and .lead keeps its rule. How it looks is left
to the verification on screen.

Usage, from the repository root: python3 -I tests/acceptance/P127_piece_card_text.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402

VIEW = D.PLUGIN / "skills" / "board" / "view.html"
LEAD = ".lead{font-size:17px;font-weight:600;line-height:1.45;margin:0;color:var(--ink)}"


def function(v, name):
    m = re.search(r"\nfunction " + name + r"\(.*?\n}\n", v, re.S)
    return m.group(0) if m else ""


def scenarios(rep):
    if not VIEW.is_file():
        raise flow.Montaje(f"view.html is not at {VIEW}")
    v = VIEW.read_text(encoding="utf-8")
    pieza, fase = function(v, "tarjetaPieza"), function(v, "tarjetaFase")
    if not pieza or not fase:
        raise flow.Montaje("view.html has no tarjetaPieza or tarjetaFase")

    p = []
    m = re.search(r'z\.entrega \? `<p class="([^"]*)">\$\{inline\(z\.entrega\)\}</p>`', pieza)
    if not m:
        p.append("tarjetaPieza does not put «entrega» in a paragraph of its own")
    else:
        classes = m.group(1).split()
        if "lead" in classes:
            p.append("the piece's description is still .lead (bold)")
        if "pq" not in classes:
            p.append("the piece's description does not carry the phase's body text class (.pq)")
    pq = re.search(r"\n\.pq\{([^}]*)\}", v)
    if not pq:
        p.append("view.html has no rule for .pq")
    elif re.search(r"font-weight:\s*(bold|[6-9]00)", pq.group(1)):
        p.append(".pq is bold")
    if "marcoModal(`${esc(z.id)}" not in pieza and not re.search(r"marcoModal\(`\$\{esc\(z\.id\)\}", pieza):
        p.append("the piece's title is no longer in the modal's header")
    rep.escenario("17 · Título en negrita, descripción normal", p)

    p = []
    if '`<p class="vacio">El plan no dice qué entrega.</p>`' not in pieza:
        p.append("the piece without «entrega» no longer says «El plan no dice qué entrega.» in .vacio")
    rep.escenario("18 · Pieza que no dice qué entrega", p)

    p = []
    if 'obj ? `<p class="lead">${inline(obj)}</p>`' not in fase:
        p.append("the phase's objective is no longer .lead")
    if LEAD not in v:
        p.append("the rule of .lead changed")
    rep.escenario("19 · La ventana de la fase, igual (esencial)", p)


if __name__ == "__main__":
    flow.principal("P127", scenarios)
