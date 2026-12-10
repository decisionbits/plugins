#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 7: los arreglos, como hoy (regresión).

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

7. Dados los arreglos de una revisión, entonces no se revisan de nuevo salvo que un arreglo cambie el mecanismo, y
   entonces un revisor con la lente de errores, como hoy (regresión).

How (the text): in «Step 1» of `skills/review/SKILL.md`, one unit names the fixes, that they are not reviewed again (or
«none») unless a fix changes the mechanism, and then one reviewer with the errors lens; the row «How it is reviewed» of
`templates/claude-md.md` and of this repository's `CLAUDE.md` still say the fixes are not reviewed again unless a fix
changes the mechanism. A regression: it passes before the piece too.
Usage, from the repository root: python3 -I tests/acceptance/P129_fixes_as_today.py (0 passes, 1 fails, 2 could not be set up).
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
    if not R.some(s, r"\bfix", r"not reviewed again|\bnone\b|no new review|not again", r"mechanism", r"\bone\b", r"errors"):
        problems.append("no paragraph or row of «Step 1» says that the fixes are not reviewed again unless one changes the "
                        "mechanism, and then one reviewer with the errors lens")
    for name, f in (("templates/claude-md.md", R.TEMPLATE), ("CLAUDE.md", R.CLAUDE_MD)):
        cell = R.row(R.read(f), "How it is reviewed") or ""
        if not re.search(r"fixes are not reviewed again unless a fix changes the mechanism", cell, re.I):
            problems.append(f"the row «How it is reviewed» of {name} no longer says the fixes are not reviewed again unless a "
                            "fix changes the mechanism")
    rep.escenario("7 · Los arreglos, como hoy (regresión)", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
