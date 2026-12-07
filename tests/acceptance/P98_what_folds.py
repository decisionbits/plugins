#!/usr/bin/env python3
"""P98 · What folds (esencial) (scenarios of P98, «Las fases terminadas, plegadas y desplegables», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, with the fold line at the start, «para mantener el orden cronológico»).

1. (esencial) What folds. Only a phase that has pieces, all of them delivered or merged, folds; the plan's mark
   «cerrada» does not count. The others show as today, in the plan's order.
   (Changed on 2026-12-07 with Juanjo's yes: the plan's mark «cerrada» no longer counts, as he chose in Method.)

Through paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) of view.html's «paginas» block, run with node as in
P61, over P61's «D» with the development data written here: F1 «cerrada» (P01 unida), F2 «en curso» with its only piece
P02 entregada, F3 «cerrada» with P03 pending (shows: the mark does not count), F4 «en curso» with P04 unida and P05 en
curso (shows), F5 «pendiente» without pieces (shows). The «Plan» section carries data-fase F3, F4 and F5, in that order,
and one element data-fases-cerradas="2"; no data-pieza of P01 or P02 while folded.
The helpers the other P98 files use live here.
Usage, from the repository root: python3 -I tests/acceptance/P98_what_folds.py (0 passes, 1 fails, 2 could not be set up).
"""
import copy, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (node, the page's text)
import P61_page_top_to_bottom as P61  # noqa: E402  (the development data and «D», reading attributes)

PORTAL_ID = "ventas--portal"


def phase(i, nombre, estado, piezas, version="1.0.0"):
    return {"id": i, "nombre": nombre, "estado": estado, "piezas": list(piezas), "version": version}


def piece(i, fase, estado):
    return {"id": i, "nombre": f"Pieza {i}", "fase": fase, "estado": estado, "fecha_estado": P61.FOLLOW_UP_DATE if estado else None,
            "escenarios": []}


PHASES = [phase("F1", "Base", "cerrada", ["P01"]), phase("F2", "Catálogo", "en curso", ["P02"]),
          phase("F3", "Cuentas", "cerrada", ["P03"]), phase("F4", "Pedidos", "en curso", ["P04", "P05"]),
          phase("F5", "Envíos", "pendiente", [])]
STATES = {"P01": "unida", "P02": "entregada", "P03": None, "P04": "unida", "P05": "en curso"}


def dev(phases=None, states=None):
    """P61's development data of ventas--portal with this plan (phases and the pieces' states)."""
    d = P61.dev_by_hand()
    phases = PHASES if phases is None else phases
    states = STATES if states is None else states
    d["plan"] = {"fases": copy.deepcopy(phases),
                 "piezas": [piece(z, x["id"], states.get(z)) for x in phases for z in x["piezas"]]}
    return d


def plan_of(d, problems, ver=None):
    """The «Plan» section of the «Desarrollo» tab, or None with the reason."""
    v = {"tab": "desarrollo"}
    v.update(ver or {})
    h = P59.html_of("paginaProyecto", [P61.d_with_development(d), PORTAL_ID, v], problems)
    if h is None:
        return None
    f = P59.section(h, "Plan")
    if not f:
        problems.append("the «Desarrollo» tab has no «Plan» section")
        return None
    return f


def phases_shown(f):
    return [a.get("data-fase") for _, a, _ in P61.with_tag(f, "data-fase")]


def folded_count(f):
    return [a.get("data-fases-cerradas") for _, a, _ in P61.with_tag(f, "data-fases-cerradas")]


def pieces_shown(f):
    return [a.get("data-pieza") for _, a, _ in P61.with_tag(f, "data-pieza")]


def fold_control(f):
    """(tag, attributes, text) of the element that carries data-fases-cerradas, or None."""
    e = P61.with_tag(f, "data-fases-cerradas")
    return e[0] if e else None


def scenarios(inf):
    problems = []
    f = plan_of(dev(), problems)
    if f is not None:
        if phases_shown(f) != ["F3", "F4", "F5"]:
            problems.append(f"«Plan» shows the phases {phases_shown(f)}, not [F3, F4, F5]: F1 and F2 have all their pieces "
                            "delivered, and F3's mark «cerrada» does not count")
        if folded_count(f) != ["2"]:
            problems.append(f"the folded phases are not one element data-fases-cerradas=\"2\" (there are {folded_count(f)})")
        shown = [z for z in pieces_shown(f) if z in ("P01", "P02")]
        if shown:
            problems.append(f"while folded, «Plan» lists {shown}")
    inf.escenario("What folds (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
