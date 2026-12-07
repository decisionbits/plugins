#!/usr/bin/env python3
"""P93 · Rules in Spanish (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`; approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

11. Rules in Spanish. «Cómo se revisa», «Cómo se prueba» and «El camino ligero» are read the same as their English names.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_rules.py, with two repositories: the kit's
CLAUDE.md in English and the same in Spanish («Cómo se revisa», «Cómo se prueba», «## Reglas», «El camino ligero: …»),
both with the control: both lines read «reglas: al día». And the Spanish one without its sentence, «incompletas».
Usage, from the repository root: python3 -I tests/acceptance/P93_rules_in_spanish.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control()),
             "muestra/api": K.repository("muestra/api", K.claude_md(tested=K.TESTED_ES, spanish=True), K.control(), pulls=[]),
             "muestra/vieja": K.repository("muestra/vieja", K.claude_md(tested=K.TESTED_ES, spanish=True, light=False),
                                           K.control(), pulls=[])}
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("rules in English and in Spanish", rc, out, text, problems):
        lines = K.repo_lines(text)
        for repo, want in (("muestra/portal", "al día"), ("muestra/api", "al día"), ("muestra/vieja", "incompletas")):
            if K.state(lines.get(repo)) != want:
                problems.append(f"the line of `{repo}` is «{(lines.get(repo) or '')[:160]}», not «reglas: {want}»")
    inf.escenario("Rules in Spanish", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
