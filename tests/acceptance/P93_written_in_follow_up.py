#!/usr/bin/env python3
"""P93 · Written in the follow-up (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

15. Written in the follow-up. The entry gains a block «**El kit en cada repositorio:**» after the table of pieces, one
    line per repository: `` `decisionbits/plugins` — revisión: <first sentence of the cell>; pruebas: <the cell>; camino
    ligero: sí ``.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with two repositories in
«Repositorios», `muestra/portal` (the kit in English) and `muestra/api` (in Spanish, whose cells are short), both with
their control: the saved entry has the line «**El kit en cada repositorio:**» once, after the pieces' table (after its
last row); under it, one line per repository, in the order of «Repositorios», as a list item («- » before it, as the brief
writes it; without it also counts); and the line of `muestra/api` is exactly «`muestra/api` — revisión: Con la skill
`review`, a la medida del riesgo: un revisor para una pieza; tres para una versión; pruebas: `npm test` con Node 22, sin
la carpeta de aceptación; camino ligero: sí» (a final period of a value is not looked at).
Usage, from the repository root: python3 -I tests/acceptance/P93_written_in_follow_up.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control()),
             "muestra/api": K.repository("muestra/api", K.claude_md(tested=K.TESTED_ES, spanish=True), K.control(), pulls=[])}
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("two repositories with the kit", rc, out, text, problems):
        if text.count(K.BLOCK) != 1:
            problems.append(f"the entry has the line «{K.BLOCK}» {text.count(K.BLOCK)} times")
        rows = [m.end() for m in re.finditer(r"(?m)^\|.*\|[ \t]*$", text)]
        at, lines = K.block(text)
        if rows and at < max(rows):
            problems.append("the kit's block is not after the pieces' table")
        repos_in_block = [m.group(1) for m in (K.LINE.match(l) for l in lines) if m]
        if repos_in_block != list(repos):
            problems.append(f"the kit's block has the lines of {repos_in_block}, not one per repository in order {list(repos)}")
        d = K.detail(K.repo_lines(text).get("muestra/api"))
        want = (K.first_sentence(K.REVIEWED_ES), K.first_sentence(K.TESTED_ES), "sí")
        if d is None or tuple(x.rstrip(".") for x in d) != want:
            problems.append(f"the line of `muestra/api` is «{(K.repo_lines(text).get('muestra/api') or '')[:240]}», not "
                            f"«revisión: {want[0]}; pruebas: {want[1]}; camino ligero: sí»")
    inf.escenario("Written in the follow-up", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
