#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 10: el paso 2 en un bloque.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

10. El paso 2 en un bloque. Dada «Base del desarrollo», entonces «2 · Prototipos» y «2 · Diseño técnico» se juntan en
    «2 · Diseño», en este orden: «Diseño» (el aprobado, con su fecha y «Abrir»); «Prototipos», uno por línea con
    «Abrir»; y «Diseño técnico», generado del diseño, con su fecha, «Abrir» y debajo sus dos dibujos.

How: the page as P110 runs it, over P110's data with the design's and the architecture's texts (so both can be opened
on the board), two prototypes (a link and a page) and the two drawings as pages:
- the <h3> after the label «Base del desarrollo» are exactly «1 · Alcance», «2 · Diseño», «3 · Plan», «4 · Escenarios de
  prueba» (and «5 · Evals» after them when step 5 declares «Evals:», P113); no <h3> «2 · Prototipos» or «2 · Diseño
  técnico» in the tab;
- inside «2 · Diseño» (from its <h3> to the next), three elements data-bloque "diseno", "prototipos" and "tecnico", in
  that order: «diseno» says «Diseño», the design's date (2026-11-15, as written, as datetime="…" or as the page writes
  dates) and «Abrir»; «prototipos» says «Prototipos» and holds one element data-proto per prototype, each saying
  «Abrir»; «tecnico» says «Diseño técnico», the architecture's date (2026-11-16) and «Abrir», and after that «Abrir»
  holds the two drawings, data-dibujo="Modelo de datos" and data-dibujo="Arquitectura".
Usage, from the repository root: python3 -I tests/acceptance/P111_step_two_in_one_block.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402

BASE = ["1 · Alcance", "2 · Diseño", "3 · Plan", "4 · Escenarios de prueba"]
OLD = ["2 · Prototipos", "2 · Diseño técnico"]
DRAWINGS = ["Modelo de datos", "Arquitectura"]
PAGE = "<!DOCTYPE html><html><body><p>dibujo</p></body></html>"


def data(evals=False):
    d = W.dv_with()
    d["diseno_texto"] = "# Diseño\n\n## Objetivo\nPedidos en línea.\n"
    d["arquitectura_texto"] = "# Arquitectura\n\nGenerada del diseño.\n"
    d["prototipos"] = [dict(P61.PROTO_URL), {"nombre": "Pantallas del pedido", "ruta": "ventas/portal/entregables/pantallas.html",
                                             "pagina": PAGE}]
    d["dibujos"] = [{"nombre": n, "ruta": r, "pagina": PAGE} for n, r in zip(DRAWINGS, (P61.DATA_PAGE, P61.ARCH_PAGE))]
    if evals:
        d["evals_paso5"] = {"texto": "corren con la etiqueta evals antes del sí; no bloquean", "carpeta": "tests/evals"}
    return d


def scenarios(inf):
    problems = []
    for what, evals in (("everything declared", False), ("step 5 with «Evals:»", True)):
        h = W.page(data(evals), problems)
        if h is None:
            continue
        hs = P59.headings(h)
        base = h.find(W.BASE_LABEL)
        want = BASE + (["5 · Evals"] if evals else [])
        got = [t for t, s, _ in hs if base >= 0 and s > base]
        if base < 0 or got != want:
            problems.append(f"{what}: the sections of «{W.BASE_LABEL}» are {got}, not {want}")
        old = [t for t, _, _ in hs if t in OLD]
        if old:
            problems.append(f"{what}: the tab still has the <h3> {old}")
        if evals:
            continue
        i = [k for k, (t, _, _) in enumerate(hs) if t == "2 · Diseño"]
        if len(i) != 1:
            continue
        sec = h[hs[i[0]][2]:hs[i[0] + 1][1] if i[0] + 1 < len(hs) else len(h)]
        blocks = {}
        for b in ("diseno", "prototipos", "tecnico"):
            el, at = W.element(sec, "data-bloque", b)
            if at < 0:
                problems.append(f"{what}: «2 · Diseño» has no element data-bloque=\"{b}\"")
            else:
                blocks[b] = (el, at)
        if len(blocks) == 3 and not blocks["diseno"][1] < blocks["prototipos"][1] < blocks["tecnico"][1]:
            problems.append(f"{what}: the blocks of «2 · Diseño» are not in the order diseno, prototipos, tecnico")
        if "diseno" in blocks:
            el = blocks["diseno"][0]
            if "Diseño" not in W.text(el) or "Abrir" not in W.text(el) or not W.has_date(el, "2026-11-15"):
                problems.append(f"{what}: the block «Diseño» says «{W.text(el)[:200]}», without «Diseño», its date "
                                "2026-11-15 or «Abrir»")
        if "prototipos" in blocks:
            el = blocks["prototipos"][0]
            protos = P59.elements(el, "data-proto")
            if "Prototipos" not in W.text(el):
                problems.append(f"{what}: the block «Prototipos» does not say «Prototipos»")
            if len(protos) != 2 or any("Abrir" not in t for _, t in protos):
                problems.append(f"{what}: the block «Prototipos» has the lines {[t for _, t in protos]}, not two each "
                                "with «Abrir»")
        if "tecnico" in blocks:
            el = blocks["tecnico"][0]
            t = W.text(el)
            if "Diseño técnico" not in t or "Abrir" not in t or not W.has_date(el, "2026-11-16"):
                problems.append(f"{what}: the block «Diseño técnico» says «{t[:200]}», without «Diseño técnico», its date "
                                "2026-11-16 or «Abrir»")
            opens = el.find("Abrir")
            for n in DRAWINGS:
                d, at = W.element(el, "data-dibujo", n)
                if at < 0:
                    problems.append(f"{what}: the block «Diseño técnico» has no drawing data-dibujo=\"{n}\"")
                elif opens >= 0 and at < opens:
                    problems.append(f"{what}: the drawing «{n}» comes before the block's «Abrir», not below it")
    inf.escenario("El paso 2 en un bloque", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
