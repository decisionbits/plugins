#!/usr/bin/env python3
"""P93 · Written in the follow-up (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`; approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

13. Written in the follow-up. The entry gains, after the table of pieces, «**Las reglas de cada repositorio:**», one line
    per repository in the order of «Repositorios»: `` `decisionbits/plugins` — reglas: al día ``. The words «camino
    ligero» appear nowhere in the entry.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_rules.py, with two repositories in
«Repositorios», `muestra/portal` (the kit in English) and `muestra/api` (in Spanish), both with their control: the saved
entry has the line «**Las reglas de cada repositorio:**» once, after the pieces' table (after its last row); under it,
one line per repository, in the order of «Repositorios» («- » before it, or not), each exactly «`<repo>` — reglas: al día»
(a final period is not looked at); and the newest entry does not say «camino ligero» (in any letter case).
Usage, from the repository root: python3 -I tests/acceptance/P93_written_in_follow_up.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control()),
             "muestra/api": K.repository("muestra/api", K.claude_md(tested=K.TESTED_ES, spanish=True), K.control(), pulls=[])}
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("two repositories with the rules", rc, out, text, problems):
        if text.count(K.BLOCK) != 1:
            problems.append(f"the entry has the line «{K.BLOCK}» {text.count(K.BLOCK)} times")
        rows = [m.end() for m in re.finditer(r"(?m)^\|.*\|[ \t]*$", text)]
        at, lines = K.block(text)
        if rows and at < max(rows):
            problems.append("the block of the rules is not after the pieces' table")
        in_block = [m.group(1) for m in (K.LINE.match(l) for l in lines) if m]
        if in_block != list(repos):
            problems.append(f"the block has the lines of {in_block}, not one per repository in order {list(repos)}")
        for repo in repos:
            rest = K.repo_lines(text).get(repo) or ""
            if rest.rstrip(".") != "reglas: al día":
                problems.append(f"the line of `{repo}` is «{rest[:200]}», not «reglas: al día»")
        if re.search(r"camino ligero", text, re.I):
            problems.append("the entry says «camino ligero»")
    inf.escenario("Written in the follow-up", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
