#!/usr/bin/env python3
"""P91 · Complete kit (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

10. Complete kit. Given nothing is missing, then no notice appears.

Through the «paginas» block of view.html, run with node as P59 does (decided in the scenarios' brief), over the complete
kit of P91_kit_notice.py: kitIncompleto(p, dv, hoy) gives [], the «Desarrollo» tab has no element data-kit-incompleto
and does not say «Kit incompleto», and (read as part of «no notice») neither does the «Proyecto» tab.
Usage, from the repository root: python3 -I tests/acceptance/P91_complete_kit.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P91_kit_notice as K  # noqa: E402  (the complete kit, kitIncompleto and the notice)
import json  # noqa: E402


def scenarios(inf):
    problems = []
    dv = K.complete()
    k = K.kit(dv, problems)
    if k is not None and k != []:
        problems.append(f"kitIncompleto with the complete kit gives {json.dumps(k, ensure_ascii=False)[:200]}, not []")
    for what, h in (("the «Desarrollo» tab", K.development_tab(dv, problems)), ("the «Proyecto» tab", K.project_tab(dv, problems))):
        if h is None:
            continue
        if K.notice(h)[1] >= 0:
            problems.append(f"{what} with the complete kit has an element data-kit-incompleto")
        if K.TITLE in P59.text_of(h):
            problems.append(f"{what} with the complete kit says «{K.TITLE}»")
    inf.escenario("Complete kit", problems)


if __name__ == "__main__":
    flow.principal("P91", scenarios)
