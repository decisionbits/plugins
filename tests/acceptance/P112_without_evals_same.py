#!/usr/bin/env python3
"""P112 · Los evals, en el paso 5 · scenario 2: sin «Evals:», igual que hoy.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

2. Sin «Evals:», igual que hoy. Dado el paso 5 con solo «Revisa:» y «Approve:», entonces la auditoría y el tablero
   dicen exactamente lo de hoy.

How: the three cases of P112_audit_admits_evals with two values: the expected judgment, no line about Approve or step 5
names «Evals», and the board's step 5 (P110_how_we_work_in_its_place's page) says in «Cómo se hace» exactly the two
values followed by «Antes de tu sí se prueba en»; «Evals» is nowhere in step 5.
Usage, from the repository root: python3 -I tests/acceptance/P112_without_evals_same.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P112_audit_admits_evals as E  # noqa: E402

# «Revisa: el kit» and «Approve: no se usa» as the board says them since 2.3.4, and today's row after them
SAID = ("Quién revisa: el kit de Decisionbits", "Claude Approvals): no se usa", "Antes de tu sí se prueba en")


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        d0 = H.with_checks(b, {})
        for what, two, policies, want in E.cases():
            text = H.text_of(problems, H.with_policies(d0, policies), config=H.configuration(two))
            if not text:
                continue
            got = H.verdicts(text)
            if want not in got or (want == "cumple" and "no cumple" in got):
                problems.append(f"{what}, the audit does not say «{want}»: {sorted(got)} · {H.show(text)}")
            if any("evals" in l.lower() for l in H.ship_lines(text)):
                problems.append(f"{what}, a line about Approve or step 5 names «Evals» without it being declared")
    h = W.page(W.dv_with(), problems)
    a = W.area(h, problems) if h is not None else None
    st = W.step(a, "5", problems, "the board: ") if a is not None else None
    if st is not None:
        como = W.col(st, "como") or ""
        # 2.3.4 (narrowed, yes of Juanjo Jiménez-Alfaro, 2026-12-09): the two values said for a person, in their order,
        # then today's row; before, the cell as written («Revisa: el kit; Approve: no se usa · …»)
        at = [como.find(x) for x in SAID]
        if any(i < 0 for i in at) or at != sorted(at):
            problems.append(f"the board's step 5 «Cómo se hace» is «{como[:200]}», not the two values said {SAID} and today's row")
        if "evals" in W.text(st).lower():
            problems.append("the board's step 5 names «Evals» without it being declared")
    rep.escenario("Sin «Evals:», igual que hoy", problems)


if __name__ == "__main__":
    flow.principal("P112", scenarios)
