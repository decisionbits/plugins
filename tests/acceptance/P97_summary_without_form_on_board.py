#!/usr/bin/env python3
"""P97 · The board says a summary has not the kit's form (scenario 13 of P97, added on 2026-12-07 with Juanjo
Jiménez-Alfaro's yes after the 2.2.5 review).

13. The board says it. For a repository whose summary has no row in the kit's form, the section «Escenarios de prueba»
    says «El resumen de <repositorio> no tiene la forma del kit: no se pudieron contar sus escenarios», with the link
    «Ver el resumen ↗» to that summary. Never «Sin escenarios aprobados».

From the reader and the page, as P97_row_in_the_base.py runs them:
- follow_up_scenarios over an entry whose block says `` `muestra/portal` — 349 escenarios … `` and
  `` `muestra/api` — resumen sin la forma del kit, sin contar · tests/aceptacion/RESUMEN.md `` gives `muestra/api` as
  {"repo": "muestra/api", "ruta": "tests/aceptacion/RESUMEN.md", "sin_forma": true};
- the page with those two: the section says the sentence for api, never «Sin escenarios aprobados en muestra/api», and
  has two links «Ver el resumen ↗», portal's and api's, in that order; with api alone, one link and no «<n> escenarios».
Usage, from the repository root: python3 -I tests/acceptance/P97_summary_without_form_on_board.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P97_row_in_the_base as B  # noqa: E402  (the follow-up with the block, the page's section and links)
import re  # noqa: E402

NO_FORM = {"repo": "muestra/api", "ruta": "tests/aceptacion/RESUMEN.md", "sin_forma": True}
SENTENCE = "El resumen de muestra/api no tiene la forma del kit: no se pudieron contar sus escenarios"
WRONG = "Sin escenarios aprobados en muestra/api"


def scenarios(inf):
    problems = []
    got = B.scenarios_of(B.entry(B.ROWS, [B.PORTAL, NO_FORM]), problems, "an entry with a summary without the kit's form")
    if got is not False:
        B.repos_problems("follow_up_scenarios(an entry with a summary without the kit's form)", got, [B.PORTAL, NO_FORM], problems)
    for repos, what in (([B.PORTAL, NO_FORM], "with portal and api"), ([NO_FORM], "with api alone")):
        h, sec = B.section(B.dv_with(repos), problems)
        if sec is None:
            continue
        t = re.sub(r"\s+", " ", P59.text_of(sec))
        if SENTENCE not in t:
            problems.append(f"{what}, «{B.TITLE}» does not say «{SENTENCE}»: «{t[:300]}»")
        if WRONG in t:
            problems.append(f"{what}, «{B.TITLE}» says «{WRONG}»")
        want = [B.href(r) for r in repos]
        got_links = [x for x, _ in B.summary_links(sec)]
        if got_links != want:
            problems.append(f"{what}, the links «{B.LINK_TEXT}» go to {got_links}, not {want}")
        if len(repos) == 1 and re.search(r"\d+\s+escenarios", t):
            problems.append(f"{what}, «{B.TITLE}» gives a number of scenarios: «{t[:300]}»")
    inf.escenario("The board says a summary has not the kit's form", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
