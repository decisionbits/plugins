#!/usr/bin/env python3
"""P113 · La ficha de los evals · scenario 3: cuándo corren y si bloquean.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («perfecto»):

3. Cuándo corren y si bloquean. Dada la ficha, entonces debajo sale, en palabras, lo que dice el valor «Evals:» del
   paso 5 («Corren con la etiqueta evals antes del sí; no bloquean»), sin la ruta.

How: the reader context_core.dev_view.step_five_evals over the configuration with step 5 «…; Evals: `tests/evals`
corren con la etiqueta evals antes del sí; no bloquean» gives {"texto": «corren con la etiqueta evals antes del sí; no
bloquean», "carpeta": «tests/evals»}; the generator over P61's root with that configuration puts the same under
«evals_paso5» of desarrollo/ventas--portal.json; and the card, given a text with «<b>x</b>», shows it escaped and
whole, without «tests/evals» outside the link.
Usage, from the repository root: python3 -I tests/acceptance/P113_when_they_run.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import P113_card_in_its_place as E  # noqa: E402
import re  # noqa: E402

WANT = {"texto": E.WHEN, "carpeta": E.FOLDER}


def scenarios(rep):
    problems = []
    got = E.reader("step_five_evals", [H.configuration(E.STEP5)], problems)
    if got is not None and got != WANT:
        problems.append(f"step_five_evals gives {got}, not {WANT}")
    r = P61.root([(P05.PROYECTO_MD, "Configuración de repositorios: por crear", f"Configuración de repositorios: {E.CONFIG}")],
                 files={E.CONFIG: H.configuration(E.STEP5)})
    data = P61.development_data(*P61.generate_in(r), problems)
    if isinstance(data, dict) and data.get("evals_paso5") != WANT:
        problems.append(f"the generator gives «evals_paso5» {data.get('evals_paso5')}, not {WANT}")
    dv = E.dv_with()
    dv["evals_paso5"] = {"texto": "antes del sí <b>x</b>; no bloquean", "carpeta": E.FOLDER}
    h, sec = E.card(dv, problems)
    if sec is not None:
        if "<b>x</b>" in sec or "&lt;b&gt;x&lt;/b&gt;" not in sec:
            problems.append(f"the card does not show the text of «Evals:» escaped and whole: {sec[:300]}")
        outside = re.sub(r"<a\b[^>]*>.*?</a\s*>", " ", sec, flags=re.S)
        if E.FOLDER in P59.text_of(outside):
            problems.append(f"the card shows the path «{E.FOLDER}» with the text: {P59.text_of(sec)[:300]}")
    rep.escenario("Cuándo corren y si bloquean", problems)


if __name__ == "__main__":
    flow.principal("P113", scenarios)
