#!/usr/bin/env python3
"""P93 · A repository without rules (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`, approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

17. A repository without rules. When the follow-up says «sin reglas», the repository's block opens with «Este repositorio
    aún no tiene las reglas», marked as a warning; its lines from `configuracion.md` keep their states.

As P93_board_shows_protections.py runs the page, with `muestra/portal` «sin reglas» and its configuration (R1 «cumple ·
2026-11-28», R2 «no cumple · 2026-11-20»): the element data-repo="muestra/portal" says «Este repositorio aún no tiene las
reglas» before its first line data-proteccion, with data-aviso on the repository's element or on one inside it before
that line; R1 still says «Comprobado» and R2 «No se cumple»; the line «reglas» has data-aviso and does not say «Escrito en
las reglas».
Changed in 2.3.0 (P110, approved by Juanjo Jiménez-Alfaro on 2026-12-08 with the table of changes to P93): before, the
sentence opened the repository's block in «Protecciones del repositorio»; after, it comes out in the row of step 5 of
«Cómo se trabaja» (data-paso="5"), with data-aviso on that row, «Ver todo» closed and open; R1, R2 and the line «reglas»
keep their states in the mechanism, read with «Ver todo» open.
Usage, from the repository root: python3 -I tests/acceptance/P93_repository_without_rules.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section, a line)
import re  # noqa: E402

SAYS = "Este repositorio aún no tiene las reglas"


def scenarios(inf):
    problems = []
    dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": "sin reglas"}],
                   config={"muestra/portal": S.CONFIG["muestra/portal"]})
    h, sec = S.section(dv, problems)
    if sec is not None:
        closed = P59.html_of("paginaProyecto", [S.P61.d_with_development(dv), S.P91.ID, S.P61.DEV_TAB], problems)
        for what, area in (("«Ver todo» open", sec), ("«Ver todo» closed", P59.section(closed or "", S.STEPS))):
            r, at = S.element(area, "data-paso", "5")
            if at < 0:
                problems.append(f"{what}: «{S.STEPS}» has no row data-paso=\"5\"")
                continue
            row = re.sub(r"<div class=\"mec\">.*", "", r, flags=re.S)   # the row, without its mechanism
            if SAYS not in P59.text_of(row):
                problems.append(f"{what}: the row of step 5 does not say «{SAYS}»: «{P59.text_of(row)[:200]}»")
            if not re.match(r"<[^>]*\bdata-aviso\b", r):
                problems.append(f"{what}: the row of step 5 is not marked as a warning (data-aviso)")
        for key, want in (("R1", "Comprobado"), ("R2", "No se cumple")):
            el = S.line(sec, "muestra/portal", key, problems)
            if el is not None and want not in P59.text_of(el):
                problems.append(f"{key} lost its state: «{P59.text_of(el)[:160]}», not «{want}»")
        el = S.line(sec, "muestra/portal", "reglas", problems)
        if el is not None and (not S.warned(el) or "Escrito en las reglas" in P59.text_of(el)):
            problems.append(f"the line of the rules of a repository without rules reads «{P59.text_of(el)[:160]}»")
    inf.escenario("A repository without rules", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
