#!/usr/bin/env python3
"""P113 · La ficha de los evals · scenario 2: cuántos y dónde.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («perfecto»):

2. Cuántos y dónde. Dada la ficha, entonces por cada repositorio dice «N evals · <repositorio> · Ver el resumen ↗»,
   contados por el seguimiento en el resumen de los evals (`SUMMARY.md`, si no `RESUMEN.md`, de la carpeta que el valor
   «Evals:» nombra entre comillas invertidas): una fila de tabla cuya primera celda es un número. Un resumen sin esa forma
   dice «resumen sin la forma del kit, sin contar», nunca «0».

How: follow_up.py --save against P97's fake GitHub, three repositories and step 5 «…; Evals: `tests/evals` …»:
`muestra/portal` with tests/evals/SUMMARY.md (three numbered rows under two tables, and a table without numbers),
`muestra/otra` with a SUMMARY.md with no numbered row, `muestra/api` with neither SUMMARY.md nor RESUMEN.md; and a
fourth run where `muestra/portal` has only tests/evals/RESUMEN.md. Each line of the block says «3 evals ·
tests/evals/SUMMARY.md», «resumen sin la forma del kit, sin contar · tests/evals/SUMMARY.md» and «sin resumen de evals»
(«… · tests/evals/RESUMEN.md» in the fourth). The page, with those three as follow_up_evals gives them: «3 evals» and
`muestra/portal` with a link «Ver el resumen ↗» to https://github.com/muestra/portal/blob/HEAD/tests/evals/SUMMARY.md,
`muestra/otra` saying «sin la forma del kit», and no «0 evals» anywhere.
Usage, from the repository root: python3 -I tests/acceptance/P113_how_many_and_where.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P97_row_in_the_base as R  # noqa: E402
import P113_card_in_its_place as E  # noqa: E402


def script_side(problems):
    rc, out, root, text, gh = E.run(E.three())
    if rc != 0 or text is None:
        problems.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
        return
    got = E.repo_lines(text)
    if got != list(E.LINES.items()):
        problems.append(f"the block «{E.BLOCK}» has {got or E.block(text)}, not {list(E.LINES.items())}")
    rc, out, root, text, gh = E.run({"muestra/portal": E.repository("muestra/portal", {"RESUMEN.md": E.SUMMARY})})
    want = [("muestra/portal", f"{E.COUNT} evals · {E.FOLDER}/RESUMEN.md")]
    if rc != 0 or text is None or E.repo_lines(text) != want:
        problems.append(f"with only RESUMEN.md, the block is {E.block(text) if text else None} (exit {rc}), not {want}")


def page_side(problems):
    h, sec = E.card(E.dv_with((E.PORTAL, E.OTRA, E.API)), problems)
    if sec is None:
        return
    t = P59.text_of(sec)
    if f"{E.COUNT} evals" not in t or "muestra/portal" not in t:
        problems.append(f"the card does not say «{E.COUNT} evals · muestra/portal»: {t[:300]}")
    want = f"https://github.com/muestra/portal/blob/HEAD/{E.FOLDER}/SUMMARY.md"
    if want not in [hr for hr, _ in R.summary_links(sec)]:
        problems.append(f"the card has no link «{R.LINK_TEXT}» to {want}: {R.links(sec)}")
    if "sin la forma del kit" not in t:
        problems.append(f"the card does not say that the summary of muestra/otra has not the kit's form: {t[:300]}")
    if "0 evals" in t:
        problems.append(f"the card says «0 evals»: {t[:300]}")


def scenarios(rep):
    problems = []
    script_side(problems)
    page_side(problems)
    rep.escenario("Cuántos y dónde", problems)


if __name__ == "__main__":
    flow.principal("P113", scenarios)
