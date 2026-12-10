#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 2 (esencial): la lente de riesgos cuando toca algo delicado.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

2. (esencial) Dado un pull request que toca algo delicado, cuando la sesión dimensiona la revisión, entonces añade la
   lente de riesgos y dice en una línea qué archivo o qué cambio la pide.

Definitions approved with the scenarios: «Lo que toca el cambio»: los archivos de `git diff <base>...<head>` del pull
request. «Delicado»: un archivo de la lista «Delicado» del `CLAUDE.md` del repositorio, o un cambio que la regla 6 llama
difícil de revertir o delicado aunque no tenga ruta (un proveedor, permisos, pagos, datos de clientes). En la duda, es
delicado.

How (the text of the skill): in «Step 1» of `skills/review/SKILL.md`, one unit says that what touches something
delicate adds the risks lens and says in one line which file or change asks for it; and «Step 1» defines what the change
touches as the files of `git diff <base>...<head>`, and «delicate» by the row «Delicado» of the repository's
`CLAUDE.md`, or what rule 6 calls hard to reverse or delicate without a path, delicate when in doubt.
Usage, from the repository root: python3 -I tests/acceptance/P129_risks_when_delicate.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402


def scenarios(rep):
    s = R.step1()
    problems = []
    if not R.some(s, r"delicate|Delicado", r"\brisks?\b", r"\bline\b", r"\bfile|\bpath|\bchange"):
        problems.append("no paragraph or row of «Step 1» says that a pull request touching something delicate adds the risks "
                        "lens and says in one line which file or change asks for it")
    if not R.near(s, r"git diff", r"<base>\.\.\.<head>|base\.\.\.head|\.\.\."):
        problems.append("«Step 1» does not say that what the change touches is the files of `git diff <base>...<head>`")
    if not R.near(s, r"«Delicado»|\bDelicado\b", r"CLAUDE\.md", r"hard to reverse|difícil de revertir", r"doubt|duda"):
        problems.append("«Step 1» does not define delicate as a file of the row «Delicado» of the repository's CLAUDE.md, "
                        "or what rule 6 calls hard to reverse or delicate without a path, and delicate when in doubt")
    rep.escenario("2 · La lente de riesgos cuando toca algo delicado (esencial)", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
