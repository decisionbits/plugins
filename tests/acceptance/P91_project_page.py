#!/usr/bin/env python3
"""P91 · The project page (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

11. The project page. Given a project with three gaps, when its «Proyecto» tab opens, then one line reads «Kit
    incompleto · revísalo en Desarrollo», without the number, and opens the «Desarrollo» tab.
    (Changed on 2026-12-07 at Juanjo's request: before, the line read «Kit incompleto: 3»; the number adds nothing there.)

Through paginaProyecto(D, "ventas--portal", {}) of the «paginas» block of view.html, run with node as P59 does (decided
in the scenarios' brief), with the complete kit of P91_kit_notice.py less its prototypes and its configuration and with
a follow-up of 13 days: exactly one element whose text says «Kit incompleto · revísalo en Desarrollo», with no digit (since 2.3.3, P111, scenario 7, approved by Juanjo Jiménez-Alfaro on 2026-12-09: no digit
but «3 pendientes»), carries data-go="p-ventas--portal-t-
desarrollo", which is what the existing «Desarrollo» tab button of paginaProyecto carries.
Usage, from the repository root: python3 -I tests/acceptance/P91_project_page.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P91_kit_notice as K  # noqa: E402

LINE = "Kit incompleto · revísalo en Desarrollo"
GO = f"p-{K.ID}-t-desarrollo"


def scenarios(inf):
    problems = []
    dv = K.with_gaps("prototipos", "configuracion", follow_up_days=13)
    h = K.project_tab(dv, problems)
    if h is not None:
        with_line = [(a, t) for a, t in P59.elements(h, "data-go") if LINE in t]
        if len(with_line) != 1:
            others = [t for t in [P59.text_of(h)] if LINE in t]
            problems.append(f"the «Proyecto» tab with three gaps has {len(with_line)} elements data-go that say «{LINE}»"
                            + (" (it says it, but in no element that navigates)" if others else ""))
        # 2.3.3 (P111, scenario 7): the line says how many there are, «3 pendientes»; before 2.3.3 it carried no number
        elif re.sub(r"(?<!\d)3 pendientes(?!\w)", "", with_line[0][1]) == with_line[0][1] or re.search(r"\d", re.sub(r"(?<!\d)3 pendientes(?!\w)", "", with_line[0][1])):
            problems.append(f"the line says «{with_line[0][1][:80]}»: not «3 pendientes», or another number")
        elif with_line[0][0].get("data-go") != GO:
            problems.append(f"the line «{LINE}» carries data-go=\"{with_line[0][0].get('data-go')}\", not \"{GO}\"")
    inf.escenario("The project page", problems)


if __name__ == "__main__":
    flow.principal("P91", scenarios)
