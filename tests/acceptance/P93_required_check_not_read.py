#!/usr/bin/env python3
"""P93 · The required check is not read (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

19. The required check is not read. Whether the rule of `main` requires «pruebas de aceptación» needs admin access to the
    repository; the follow-up does not read it, and the section says so in one line instead of guessing.

From two sides:
- follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with a repository with the kit: no request
  goes to a branch's protection or rules (no path with «/protection», «/rules» or «/rulesets», nor «/branches/»), and
  the kit's block has one line that is not a repository's and names «pruebas de aceptación» (the one that says it is not
  read);
- the page, as P93_board_shows_it.py runs it, with the block: the section «Repositorios» has one element
  data-check-requerido whose text names «pruebas de aceptación».
Usage, from the repository root: python3 -I tests/acceptance/P93_required_check_not_read.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402  (how elements are read)
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)
import P93_board_shows_it as S  # noqa: E402  (the dv with the kit, the section)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    rc, out, root, text, gh = K.run({"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control())})
    asked = [p for p, _ in gh.requests if re.search(r"/(protection|rules|rulesets)\b|/branches/", p)]
    if asked:
        problems.append(f"follow_up.py asked GitHub for a branch's protection or rules: {asked[0]}")
    if K.saved_problems("a repository with the kit", rc, out, text, problems):
        _, lines = K.block(text)
        said = [l for l in lines if not K.LINE.match(l) and K.CHECK in l]
        if len(said) != 1:
            problems.append(f"the kit's block has {len(said)} lines, not one, that say «{K.CHECK}» is not read: {lines}")
    h, sec = S.section(S.dv_with_kit(), problems)
    if sec is not None:
        els = P61.with_tag(sec, "data-check-requerido")
        if len(els) != 1:
            problems.append(f"«{S.TITLE}» has {len(els)} elements data-check-requerido, not one")
        elif K.CHECK not in els[0][2]:
            problems.append(f"the line data-check-requerido does not name «{K.CHECK}»: «{els[0][2][:160]}»")
    inf.escenario("The required check is not read", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
