#!/usr/bin/env python3
"""P97 · A repository without summary (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

9. A repository without summary. Its line says «Sin escenarios aprobados en <repositorio>», with no number and no link.

From the reader and the page, as P97_row_in_the_base.py runs them:
- follow_up_scenarios over an entry whose block says `` `muestra/portal` — 349 escenarios en 56 piezas, 40 esenciales ·
  tests/acceptance/SUMMARY.md `` and `` `muestra/api` — sin escenarios aprobados `` gives `muestra/api` as
  {"repo": "muestra/api", "sin": true};
- the page with those two: the section «Escenarios de prueba» says «Sin escenarios aprobados en muestra/api» and has
  one link «Ver el resumen ↗» only, portal's;
- the page with `muestra/api` alone: the section says «Sin escenarios aprobados en muestra/api», has no link and no
  «<number> escenarios».
Usage, from the repository root: python3 -I tests/acceptance/P97_repository_without_summary.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P97_row_in_the_base as B  # noqa: E402  (the follow-up with the block, the page's section and links)
import re  # noqa: E402

WITHOUT = {"repo": "muestra/api", "sin": True}
SENTENCE = "Sin escenarios aprobados en muestra/api"


def scenarios(inf):
    problems = []
    got = B.scenarios_of(B.entry(B.ROWS, [B.PORTAL, WITHOUT]), problems, "an entry with a repository without summary")
    if got is not False:
        B.repos_problems("follow_up_scenarios(an entry with a repository without summary)", got, [B.PORTAL, WITHOUT], problems)
    h, sec = B.section(B.dv_with([B.PORTAL, WITHOUT]), problems)
    if sec is not None:
        if SENTENCE not in P59.text_of(sec):
            problems.append(f"with portal and api, «{B.TITLE}» does not say «{SENTENCE}»: «{P59.text_of(sec)[:300]}»")
        got_links = [x for x, _ in B.summary_links(sec)]
        if got_links != [B.href(B.PORTAL)]:
            problems.append(f"with portal and api, the links «{B.LINK_TEXT}» go to {got_links}, not only {[B.href(B.PORTAL)]}")
    h, sec = B.section(B.dv_with([WITHOUT]), problems)
    if sec is not None:
        t = P59.text_of(sec)
        if SENTENCE not in t:
            problems.append(f"with api alone, «{B.TITLE}» does not say «{SENTENCE}»: «{t[:300]}»")
        if B.links(sec):
            problems.append(f"with api alone, «{B.TITLE}» has a link: {B.links(sec)}")
        if re.search(r"\d+\s+escenarios", t):
            problems.append(f"with api alone, «{B.TITLE}» gives a number of scenarios: «{t[:300]}»")
    inf.escenario("A repository without summary", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
