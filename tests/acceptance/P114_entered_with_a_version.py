#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 3: lo que entró con una versión.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

3. Lo que entró con una versión. Dado un pull request unido desde la entrada anterior que lleva en su descripción la
   línea «Incluye: #201, #202», y esos pull requests de bot cerrados, entonces el bloque dice debajo de su repositorio
   «#201 entró con #210 (2.3.2)». Un pull request de bot unido directo a la rama principal dice «#203 unido directo, sin
   pasar por una versión». Uno cerrado sin unir y sin nombrar no sale.

How: follow_up.py --save over a previous entry dated 5 days ago, with `muestra/portal`'s pull requests: #30 «P01 + P02
· 2.3.2» merged 1 day ago whose body has the line «Incluye: #31, #32»; #31 and #32 by «dependabot[bot]» closed without
merging; #33 by a bot merged 2 days ago; #34 by a bot closed without merging and named nowhere; #35 by a bot merged 20
days ago (before the previous entry). Under muestra/portal's line, the sub-lines are exactly «#31 entró con #30
(2.3.2)», «#32 entró con #30 (2.3.2)» and «#33 unido directo, sin pasar por una versión», in any order; nothing names
#34 or #35.
Usage, from the repository root: python3 -I tests/acceptance/P114_entered_with_a_version.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P114_follow_up_lists_them as B  # noqa: E402
import P97_row_in_the_base as R  # noqa: E402

PULLS = [B.pr(30, "P01 + P02 · 2.3.2", 3, merged_days=1, body="Lo que lleva.\n\nIncluye: #31, #32\n\nBuilt with: Opus 5.5"),
         B.bot(31, "Bump a", 6, state="closed"), B.bot(32, "Bump b", 4, state="closed"),
         B.bot(33, "Bump c", 3, merged_days=2), B.bot(34, "Bump d", 4, state="closed"),
         B.bot(35, "Bump e", 25, merged_days=20)]
WANT = {"#31 entró con #30 (2.3.2)", "#32 entró con #30 (2.3.2)", "#33 unido directo, sin pasar por una versión"}


def scenarios(rep):
    problems = []
    previous = R.entry(R.ROWS, [R.PORTAL], date=B.ago(5)[:10])
    rc, out, text, gh = B.run({"muestra/portal": B.repository("muestra/portal", PULLS)}, previous=previous)
    if B.saved("a version that includes two", rc, out, text, problems):
        subs = set(B.block(text)[0][2])
        if subs != WANT:
            problems.append(f"under muestra/portal the block says {sorted(subs)}, not {sorted(WANT)}")
    rep.escenario("Lo que entró con una versión", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
