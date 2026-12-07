#!/usr/bin/env python3
r"""P93 · The text of a repository is data (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

16. The text of a repository is data. What comes from `CLAUDE.md` is cut to its first sentence and at most 200
    characters, «|» goes as «/», line breaks as spaces, and the board shows it escaped, never as HTML or a link.

From two sides:
- follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with a CLAUDE.md whose «How it is reviewed»
  is a first sentence of more than 200 characters that carries an escaped pipe (`\|`, the only way a «|» lives in a
  Markdown table cell), a <script> and a link, followed by a second sentence, and whose «How it is tested» is
  «`pytest` \| `ruff`. Luego más.»: the repository's line has no «|», its review is at most 200 characters, starts as
  the cell does and does not carry the second sentence; its tests read «`pytest` / `ruff`» (the backslash may stay) and
  not «Luego más». A line break cannot happen inside a row of a Markdown table: what is checked is that each repository
  stays on one line of the block;
- the page, as P93_board_shows_it.py runs it, with a repository whose review is «<script>alert(1)</script> y <a
  href="https://malo.test/">un enlace</a>» and whose tests are «<img src=x onerror=alert(2)>»: the section «Repositorios»
  has neither «<script», «<a href="https://malo.test» nor «<img», and its text (unescaped) shows both as written.
Usage, from the repository root: python3 -I tests/acceptance/P93_text_is_data.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)
import P93_board_shows_it as S  # noqa: E402  (the dv with the kit, the section)
import re  # noqa: E402

START = "Con la skill `review` "
REVIEWED = (START + "\\| <script>alert(1)</script> y <a href=\"https://malo.test/\">un enlace</a>, a la medida del riesgo, "
            "con un revisor para una pieza o un arreglo y tres revisores para una versión, una fase o un cambio que toca lo "
            "delicado o lo difícil de deshacer, y sin volver a revisar los arreglos salvo que cambien el mecanismo. "
            "Segunda frase que no va.")
TESTED = "`pytest` \\| `ruff`. Luego más."
SCRIPT, LINK, IMG = "<script>alert(1)</script>", '<a href="https://malo.test/">un enlace</a>', "<img src=x onerror=alert(2)>"


def scenarios(inf):
    problems = []
    claude = K.claude_md(tested=TESTED, reviewed=REVIEWED)
    rc, out, root, text, gh = K.run({"muestra/portal": K.repository("muestra/portal", claude, K.control())})
    if K.saved_problems("a CLAUDE.md with a long sentence, «|», HTML and a link", rc, out, text, problems):
        at, lines = K.block(text)
        mine = [l for l in lines if "`muestra/portal`" in l]
        if len(mine) != 1:
            problems.append(f"the repository is on {len(mine)} lines of the block, not one")
        rest = K.repo_lines(text).get("muestra/portal") or ""
        if mine and "|" in mine[0]:
            problems.append(f"the repository's line carries a «|»: «{mine[0][:200]}»")
        d = K.detail(rest)
        if d is None:
            problems.append(f"the repository's line does not read «revisión: …; pruebas: …; camino ligero: …»: «{rest[:200]}»")
        else:
            rev, tests, _ = d
            if len(rev) > K.CUT:
                problems.append(f"the review is {len(rev)} characters long, more than {K.CUT}")
            if not rev.startswith(START.strip()):
                problems.append(f"the review does not start as the cell does («{START.strip()}»): «{rev[:80]}»")
            if "Segunda frase" in rest:
                problems.append("the line carries the review's second sentence")
            if not re.match(r"^`pytest` \\?/ `ruff`\.?$", tests):
                problems.append(f"the tests read «{tests}», not «`pytest` / `ruff`»")
            if "Luego más" in rest:
                problems.append("the line carries the tests' second sentence")
    kit = [{"repo": "muestra/portal", "revision": f"{SCRIPT} y {LINK}", "pruebas": IMG, "camino_ligero": "sí", "aviso": ""}]
    h, sec = S.section(S.dv_with_kit(kit), problems)
    if sec is not None:
        for bad, what in (("<script", "a <script>"), ('<a href="https://malo.test', "a link"), ("<img", "an <img>")):
            if bad in sec:
                problems.append(f"the section «{S.TITLE}» carries {what} from the repository's text, not escaped")
        t = P59.text_of(sec)
        for shown in (SCRIPT, LINK, IMG):
            if shown not in t:
                problems.append(f"the section «{S.TITLE}» does not show «{shown}» as text")
    inf.escenario("The text of a repository is data", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
