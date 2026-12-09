#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 5: una sola persona que administra.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

5. Una sola persona que administra. Dada la fila PL2 en `no cumple · fecha`, entonces una frase bajo los pasos dice que
   una sola persona administra GitHub y se puede saltar la protección de la rama; con PL2 vacía o en otro estado, no
   sale.

How, from two places:
- the page, as P110_how_we_work_in_its_place.py runs it, with `dv.plataforma` written by hand: with PL2 «no cumple ·
  2026-11-20», the area of «Cómo se trabaja» (its section up to the next <h3>) has one element data-pl2, after the last
  step, whose text says «una sola persona», «GitHub», «saltar» and «protección» (case and accents as written); with
  PL2 "", «cumple · 2026-11-28», «no aplica», «excepción», `plataforma` None and without the key, the tab has no
  element data-pl2;
- the reader, context_core.dev_view.configuration_platform(text) over the kit's template with PL1 «cumple · 2026-11-28»
  and PL2 «no cumple · 2026-11-20» gives those two cells as written; over the template as it is, PL1 and PL2 "".
Usage, from the repository root: python3 -I tests/acceptance/P110_one_person_administers.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import json, re  # noqa: E402

NOT_MET = "no cumple · 2026-11-20"
SAYS = ("una sola persona", "github", "saltar", "protección")


def scenarios(inf):
    problems = []
    h = W.page(W.dv_with(plataforma={"PL1": W.OK, "PL2": NOT_MET}), problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None:
        el, at = W.element(a, "data-pl2")
        if at < 0:
            problems.append(f"with PL2 «{NOT_MET}», «{W.TITLE}» has no element data-pl2")
        else:
            t = W.text(el).lower()
            missing = [x for x in SAYS if x not in t]
            if missing:
                problems.append(f"the PL2 sentence «{W.text(el)[:200]}» does not say {missing}")
            if at < W.steps_end(a):
                problems.append("the PL2 sentence is not under the steps")
    for what, plat in (("PL2 empty", {"PL1": W.OK, "PL2": ""}), ("PL2 met", {"PL1": W.OK, "PL2": W.OK}),
                       ("PL2 «no aplica»", {"PL1": W.OK, "PL2": "no aplica"}),
                       ("PL2 «excepción»", {"PL1": W.OK, "PL2": "excepción"}), ("plataforma None", None),
                       ("without plataforma", "drop")):
        d = W.dv_with(plataforma=plat)
        if plat == "drop":
            d.pop("plataforma")
        h = W.page(d, problems)
        if h is not None and re.search(r"\sdata-pl2\b", h):
            problems.append(f"with {what}, the tab has the PL2 sentence (data-pl2)")
    filled = W.fill_rows(W.template_text(), "Plataforma", {"PL1": {3: W.OK}, "PL2": {3: NOT_MET}})
    for what, t, want in (("the template with PL1 and PL2 filled", filled, {"PL1": W.OK, "PL2": NOT_MET}),
                          ("the template as it is", W.template_text(), {"PL1": "", "PL2": ""})):
        got = W.read("configuration_platform", [t], problems, f"configuration_platform({what})")
        if got is not None and (not isinstance(got, dict) or {k: got.get(k) for k in want} != want):
            problems.append(f"configuration_platform({what}) gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, "
                            f"not {json.dumps(want, ensure_ascii=False)}")
    inf.escenario("Una sola persona que administra", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
