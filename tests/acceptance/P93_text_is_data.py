#!/usr/bin/env python3
"""P93 · Text is data (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`, approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

20. Text is data. What the board shows from `configuracion.md` or the follow-up is escaped, never HTML or a link; a state
    it does not recognise reads «Sin comprobar».

As P93_board_shows_protections.py runs the page, with `muestra/portal` whose cells are «<script>alert(1)</script>» (R1),
«cumple · <img src=x onerror=alert(2)>» (R2), «cumple a medias» (R3) and «<a href="https://malo.test/">sí</a>» (R5), and
whose rules are «<b>al día</b>»: the section has no `<script`, `<img`, `<a href="https://malo.test` nor `<b>al día` from
those texts, and each of those five lines (R1, R2, «pruebas», R3, R5) and the line «reglas» says «Sin comprobar».
Usage, from the repository root: python3 -I tests/acceptance/P93_text_is_data.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section, a line)

BAD = {"R1": "<script>alert(1)</script>", "R2": "cumple · <img src=x onerror=alert(2)>", "R3": "cumple a medias",
       "R5": '<a href="https://malo.test/">sí</a>'}


def scenarios(inf):
    problems = []
    dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": "<b>al día</b>"}],
                   config={"muestra/portal": dict(BAD)})
    h, sec = S.section(dv, problems)
    if sec is not None:
        for bad, what in (("<script", "a <script>"), ("<img", "an <img>"), ('<a href="https://malo.test', "a link"),
                          ("<b>al día", "a <b>")):
            if bad in sec:
                problems.append(f"«{S.TITLE}» carries {what} from the folder's text, not escaped")
        for key in ("R1", "R2", "pruebas", "R3", "R5", "reglas"):
            el = S.line(sec, "muestra/portal", key, problems)
            if el is not None and "Sin comprobar" not in P59.text_of(el):
                problems.append(f"the line {key}, with a state the board does not recognise, reads «{P59.text_of(el)[:160]}», not «Sin comprobar»")
    inf.escenario("Text is data", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
