#!/usr/bin/env python3
"""P112 · Los evals, en el paso 5 · scenario 3: otro tercer valor no vale.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

3. Otro tercer valor no vale. Dado un tercer valor que no empieza por «Evals:», o dos «Evals:», entonces la auditoría
   sigue diciendo que no son los valores fijos del paso 5 y no juzga Claude Ship.

How: as P107_step_five_undeclared, over the base data with a policy that says `claude: approves`: for «…; Nota: algo»,
«…; Evals: antes del sí; Evals: después», «…; Evals sin los dos puntos», «…; Evals:» with no text and «Evals: antes del sí; Revisa: el kit;
Approve: solo comenta» (the scenario says «después de «Revisa:» y «Approve:»»), the output says that text and «juzga»
(that it does not judge it), and no line about Approve or step 5 says «cumple» or «no cumple».
Usage, from the repository root: python3 -I tests/acceptance/P112_other_third_value.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import P107_approve_only_comments as C  # noqa: E402

VALUES = (H.ONLY_COMMENTS + "; Nota: algo",
          H.ONLY_COMMENTS + "; Evals: antes del sí; Evals: después",
          H.ONLY_COMMENTS + "; Evals sin los dos puntos",
          H.ONLY_COMMENTS + "; Evals:",
          "Evals: antes del sí; " + H.ONLY_COMMENTS)


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        d = H.with_policies(H.with_checks(b, {}), C.CASES[0][1])
        for value in VALUES:
            text = H.text_of(problems, d, config=H.configuration(value))
            if not text:
                continue
            what = f"with step 5 «{value}»"
            if value not in text:
                problems.append(f"{what}, the audit does not say that text: {H.show(text)}")
            if "juzga" not in text.lower():
                problems.append(f"{what}, the audit does not say that it does not judge it («juzga»)")
            v = H.verdicts(text) & {"cumple", "no cumple"}
            if v:
                problems.append(f"{what}, a line about Approve judges it: {sorted(v)}")
    rep.escenario("Otro tercer valor no vale", problems)


if __name__ == "__main__":
    flow.principal("P112", scenarios)
