#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 4: Claude Ship, en el paso 5.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

4. Claude Ship, en el paso 5. Dada la fila del paso 5, entonces su «Cómo se hace» pide dos valores fijos: «Revisa: el
   kit» o «Revisa: Claude Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta». La auditoría (P107) lee
   esos valores, no texto libre.

How: the configuration template read as text; the «Cómo se hace» cell (the fifth) of the row of step 5 of «Cómo se
trabaja» carries, byte for byte, the four values «Revisa: el kit», «Revisa: Claude Ship», «Approve: no se usa» and
«Approve: solo comenta». That the audit reads them is P107's, not checked here.
Usage, from the repository root: python3 -I tests/acceptance/P106_claude_ship_values.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_eight_steps as E  # noqa: E402  (the rows of «Cómo se trabaja»)

VALUES = ("Revisa: el kit", "Revisa: Claude Ship", "Approve: no se usa", "Approve: solo comenta")


def scenarios(rep):
    problems = []
    got = E.rows(problems)
    if got is not None:
        five = next((c for c in got if c and c[0] == "5"), None)
        if five is None:
            problems.append(f"the table of «{E.TITLE}» has no row of step 5")
        elif len(five) < 5:
            problems.append(f"the row of step 5 has no «Cómo se hace» cell: {' | '.join(five)[:160]}")
        else:
            for v in VALUES:
                if v not in five[4]:
                    problems.append(f"the «Cómo se hace» of step 5 does not ask for «{v}»: «{five[4][:200]}»")
    rep.escenario("Claude Ship, en el paso 5", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
