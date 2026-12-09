#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 8: la base numerada por paso.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

8. La base numerada por paso. Dada «Base del desarrollo», entonces sus secciones se llaman «1 · Alcance», «2 ·
   Prototipos», «2 · Diseño técnico», «3 · Plan» y «4 · Escenarios de prueba», en ese orden.

How: the page as P110_how_we_work_in_its_place.py runs it. The <h3> of the tab after the label «Base del desarrollo»
are exactly «1 · Alcance», «2 · Prototipos», «2 · Diseño técnico», «3 · Plan», «4 · Escenarios de prueba», in that
order (the <h3> texts, spaces collapsed), with everything declared; with a design without «Alcance» and no plan; and
without configuracion.md. None of «Alcance», «Prototipos», «Diseño técnico», «Plan», «Escenarios de prueba» or
«Protecciones del repositorio» is left as an <h3> of its own.
Changed in 2.3.3 (P111, scenario 10, approved by Juanjo Jiménez-Alfaro on 2026-12-09): «2 · Prototipos» and «2 · Diseño
técnico» are one section, «2 · Diseño», so the sections are «1 · Alcance», «2 · Diseño», «3 · Plan», «4 · Escenarios de
prueba» (W.BASE); the old names stay forbidden as sections of their own.
Usage, from the repository root: python3 -I tests/acceptance/P110_base_numbered_by_step.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402

OLD = ["Alcance", "Prototipos", "Diseño técnico", "Plan", "Escenarios de prueba", W.OLD_TITLE]


def without_scope_or_plan():
    dv = W.dv_with()
    dv["diseno"]["alcance"], dv["diseno"]["no_entra"] = [], ""
    dv["plan"], dv["fuentes"]["plan"] = None, None
    return dv


def without_configuration():
    dv = W.dv_with(como_se_trabaja=None, plataforma=None, huecos=None, verificacion=None, configuracion_repos=None)
    dv["fuentes"]["configuracion"] = None
    return dv


def scenarios(inf):
    problems = []
    for what, dv in (("everything declared", W.dv_with()), ("a design without «Alcance» and no plan", without_scope_or_plan()),
                     ("without configuracion.md", without_configuration())):
        h = W.page(dv, problems)
        if h is None:
            continue
        base = h.find(W.BASE_LABEL)
        hs = P59.headings(h)
        if base < 0:
            problems.append(f"{what}: the tab does not say «{W.BASE_LABEL}»")
            continue
        got = [t for t, s, _ in hs if s > base]
        if got != W.BASE:
            problems.append(f"{what}: the sections of «{W.BASE_LABEL}» are {got}, not {W.BASE}")
        old = [t for t, _, _ in hs if t in OLD]
        if old:
            problems.append(f"{what}: the tab still has the <h3> {old}")
    inf.escenario("La base numerada por paso", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
