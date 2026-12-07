#!/usr/bin/env python3
"""P97 · The link is built, not copied (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

12. The link is built, not copied. The link is `https://github.com/<repositorio>/blob/HEAD/<ruta>` (GitHub opens it on
    the default branch), built from the names the follow-up wrote; a repository or a path that is not a plain name shows
    the line without link. Everything is escaped.

Through the page, as P97_row_in_the_base.py runs it, with «escenarios» written by hand, one repository each time:
- `muestra/portal` and `tests/acceptance/SUMMARY.md`: one link «Ver el resumen ↗» with href exactly
  https://github.com/muestra/portal/blob/HEAD/tests/acceptance/SUMMARY.md;
- repositories that are not a plain `owner/name` («muestra/portal/extra», «javascript:alert(1)», «<script>alert(1)</script>»)
  and paths that are not a plain relative path («/etc/passwd», «../../otro/SUMMARY.md», «https://malo.test/SUMMARY.md»,
  «tests/<img src=x onerror=alert(2)>.md»): the section still says «349 escenarios aprobados en 56 piezas · 40
  esenciales», and has no <a> at all;
- in every case, and with `` `<script>alert(3)</script>` — sin escenarios aprobados ``, the section has no «<script» and
  no «<img» from those names.
Usage, from the repository root: python3 -I tests/acceptance/P97_link_built_not_copied.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P97_row_in_the_base as B  # noqa: E402  (what the board receives, the section, its links)

NOT_PLAIN = [("repo", "muestra/portal/extra"), ("repo", "javascript:alert(1)"), ("repo", "<script>alert(1)</script>"),
             ("ruta", "/etc/passwd"), ("ruta", "../../otro/SUMMARY.md"), ("ruta", "https://malo.test/SUMMARY.md"),
             ("ruta", "tests/<img src=x onerror=alert(2)>.md")]


def escaped(what, sec, problems):
    for bad in ("<script", "<img"):
        if bad in sec:
            problems.append(f"{what}: «{B.TITLE}» carries «{bad}» from the follow-up's names, not escaped")


def scenarios(inf):
    problems = []
    h, sec = B.section(B.dv_with([B.PORTAL]), problems)
    if sec is not None:
        got = [x for x, _ in B.summary_links(sec)]
        if got != [B.href(B.PORTAL)]:
            problems.append(f"with plain names, the link «{B.LINK_TEXT}» goes to {got}, not {[B.href(B.PORTAL)]}")
    for key, value in NOT_PLAIN:
        r = dict(B.PORTAL)
        r[key] = value
        what = f"with {key} «{value}»"
        h, sec = B.section(B.dv_with([r]), problems)
        if sec is None:
            continue
        if B.counts_text(r) not in P59.text_of(sec):
            problems.append(f"{what}, «{B.TITLE}» lost the line «{B.counts_text(r)}»: «{P59.text_of(sec)[:200]}»")
        if B.links(sec):
            problems.append(f"{what}, «{B.TITLE}» has a link: {B.links(sec)}")
        escaped(what, sec, problems)
    h, sec = B.section(B.dv_with([{"repo": "<script>alert(3)</script>", "sin": True}]), problems)
    if sec is not None:
        escaped("with a repository without summary named «<script>alert(3)</script>»", sec, problems)
    inf.escenario("The link is built, not copied", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
