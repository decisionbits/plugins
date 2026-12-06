#!/usr/bin/env python3
"""P91 · Not on home (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

13. Not on home. The gaps do not appear in «Te toca» or on the home page.

Through paginaInicio(D) and teToca(D) of the «paginas» block of view.html, run with node as P59 does (decided in the
scenarios' brief), over P59's «D» with P61's development project, whose development data have three gaps (the complete
kit of P91_kit_notice.py less its prototypes and its configuration, with a follow-up of 13 days), with and without
ver.todo: neither says «Kit incompleto» nor any of the gaps' sentences. Added, so the check is not empty: on the same
«D», kitIncompleto does give three gaps (if it does not exist, this part says so and the rest still runs).
Usage, from the repository root: python3 -I tests/acceptance/P91_not_on_home.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P91_kit_notice as K  # noqa: E402
import json  # noqa: E402


def scenarios(inf):
    problems = []
    dv = K.with_gaps("prototipos", "configuracion", follow_up_days=13)
    k = K.kit(dv, problems)
    if k is not None and len(k) != 3:
        problems.append(f"(added) kitIncompleto on this «D» gives {len(k)} gaps, not 3: the check would be empty")
    D = P61.d_with_development(dv)
    words = [K.TITLE] + K.ALL_SENTENCES
    for what, h in (("home", P59.html_of("paginaInicio", [D], problems)),
                    ("home with ver.todo", P59.html_of("paginaInicio", [D, {"todo": True}], problems))):
        if h is not None:
            text = P59.text_of(h)
            for w in words:
                if w in text:
                    problems.append(f"{what} says «{w}»")
    turn = P59.your_turn(D, problems)
    if turn is not None:
        t = json.dumps(turn, ensure_ascii=False)
        for w in words:
            if w in t:
                problems.append(f"«Te toca» (teToca(D)) brings «{w}»")
    inf.escenario("Not on home", problems)


if __name__ == "__main__":
    flow.principal("P91", scenarios)
