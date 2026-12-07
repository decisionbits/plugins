#!/usr/bin/env python3
"""P92 · The phase line shows its version (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los
dos», decisionbits-product/plugin#2026-12-06-4).

1. (esencial) The phase line shows its version. Given a plan whose «Fases» row for F11 says «2.0.0» in «Versión», when
   the board builds the «Desarrollo» tab, then F11's line reads «F11 · <its name> · 2.0.0», before its count of
   delivered pieces.

Through the pure functions of the «paginas» block of view.html, run with node as P59 does (decided in the scenarios'
brief): paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) over P59's «D» with P61's development project, its
development data (dv) P61's dev_by_hand() with the phase in progress, F3 «Pedidos», carrying «2.0.0» in its «version»
(the plan's «Versión» cell, which read_plan already gives as `version`). F3's line is the element with
data-fase="F3" in the «Plan» section (the phase's button, which already carries its name and its count); its text has
«F3 · Pedidos · 2.0.0» before «1 de 2 entregadas». F3 stands for the scenario's F11: what is checked is the shape of the
line, not the phase's number. Added: the pending phase F4, with «1.0.0», also reads «F4 · Envíos · 1.0.0».

This file also keeps what P92's board-side tests share (dev_by_hand() with versions, how a phase's line and the phase
and piece cards are read): the other P92_* import it. How the version looks and where it sits is left to the
verification on screen: SUMMARY.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P92_phase_line_version.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and how the HTML is read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the «D» with a development project, its dv by hand)
import re  # noqa: E402

VERSION_RE = re.compile(r"\d+\.\d+\.\d+")


def dv_with(phases=None, pieces=None, prs=None):
    """P61's dev_by_hand() with these phase versions ({phase: version}) and piece versions and pull requests
    ({piece: …}); a piece version None takes the key away."""
    dv = P61.dev_by_hand()
    for f in dv["plan"]["fases"]:
        if f["id"] in (phases or {}):
            f["version"] = phases[f["id"]]
    for z in dv["plan"]["piezas"]:
        if z["id"] in (pieces or {}):
            if pieces[z["id"]] is None:
                z.pop("version", None)
            else:
                z["version"] = pieces[z["id"]]
        if z["id"] in (prs or {}):
            z["pr"] = prs[z["id"]]
    return dv


def development_tab(dv, problems):
    return P59.html_of("paginaProyecto", [P61.d_with_development(dv), P61.PORTAL_ID, P61.DEV_TAB], problems)


def phase_lines(dv, problems):
    """{phase: the text of its data-fase element in «Plan»}, or None with the reason."""
    h = development_tab(dv, problems)
    if h is None:
        return None
    plan = P59.section(h, "Plan")
    if not plan:
        problems.append("the «Desarrollo» tab has no <h3> «Plan»")
        return None
    return {a.get("data-fase"): t for _, a, t in P61.with_tag(plan, "data-fase")}


def line_shows(lines, fid, expected, count, problems, what):
    """That the line of fid reads «<fid> · <name> · <expected>» before «<n> de <count> entregadas»."""
    t = (lines or {}).get(fid)
    if t is None:
        problems.append(f"{what}: «Plan» has no data-fase=\"{fid}\" (it has {sorted(lines or {})})")
        return
    m = re.search(re.escape(expected), t)
    n = re.search(r"(?<!\d)\d+ de " + str(count) + r" entregadas", t)
    if not m:
        problems.append(f"{what}: the line of {fid} does not read «{expected}»: «{t[:160]}»")
    elif not n or n.start() < m.end():
        problems.append(f"{what}: in the line of {fid} «{expected}» does not come before its count «… de {count} "
                        f"entregadas»: «{t[:160]}»")


def card(function, dv, ident, problems):
    """The text of tarjetaFase(dv, id) or tarjetaPieza(dv, id), or None with the reason."""
    h = P59.html_of(function, [dv, ident], problems)
    return None if h is None else P59.text_of(h)


def scenarios(inf):
    problems = []
    lines = phase_lines(dv_with({"F3": "2.0.0", "F4": "1.0.0"}), problems)
    if lines is not None:
        line_shows(lines, "F3", "F3 · Pedidos · 2.0.0", 2, problems, "with F3 at «2.0.0»")
        line_shows(lines, "F4", "F4 · Envíos · 1.0.0", 1, problems, "(added) with F4 at «1.0.0»")
    inf.escenario("The phase line shows its version (esencial)", problems)


if __name__ == "__main__":   # the other P92_* import what they share from here
    flow.principal("P92", scenarios)
