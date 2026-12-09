#!/usr/bin/env python3
"""P112 · Los evals, en el paso 5 · scenario 1: la auditoría admite «Evals:» (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

1. La auditoría admite «Evals:» (esencial). Dado el paso 5 con «Revisa: …; Approve: …; Evals: <texto>», entonces la
   auditoría juzga Claude Ship igual que con dos valores y no avisa de «no son sus dos valores fijos».

How: by hand, over P107's base data, three cases of step 5 and Claude Approvals' policies, each run twice, with the two
values and with the same two followed by «; Evals: con la etiqueta evals antes del sí; no bloquean»:
- «Approve: solo comenta» with P107's policies that only comment: «cumple»;
- «Approve: solo comenta» with a policy that says `claude: approves`: «no cumple»;
- «Approve: no se usa» with no policy: «cumple».
With «Evals:», the judgments of the lines about Approve and step 5 (P107_budget_warns_never_blocks.verdicts) are the
expected one and the same as with two values, and no line says «valores fijos» or «no lo juzga».
Usage, from the repository root: python3 -I tests/acceptance/P112_audit_admits_evals.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the data, the configuration, the audit's runs)
import P107_approve_only_comments as C  # noqa: E402  (the policies)

EVALS = "Evals: con la etiqueta evals antes del sí; no bloquean"   # its own «;» too
NOT_JUDGED = ("valores fijos", "no lo juzga")


def cases():
    """(what, step 5 with two values, policies, the judgment expected)."""
    return [("«solo comenta» with policies that only comment", H.ONLY_COMMENTS, sorted(C.CUMPLE.items()), "cumple"),
            ("«solo comenta» with a policy that approves", H.ONLY_COMMENTS, C.CASES[0][1], "no cumple"),
            ("«no se usa» with no policy", H.NOT_USED, [], "cumple")]


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        d0 = H.with_checks(b, {})
        for what, two, policies, want in cases():
            d = H.with_policies(d0, policies)
            plain = H.text_of(problems, d, config=H.configuration(two))
            three = H.text_of(problems, d, config=H.configuration(f"{two}; {EVALS}"))
            if not plain or not three:
                continue
            got, before = H.verdicts(three), H.verdicts(plain)
            if want not in got or (want == "cumple" and "no cumple" in got):
                problems.append(f"{what}, with «Evals:» the audit does not say «{want}»: {sorted(got)} · {H.show(three)}")
            if got != before:
                problems.append(f"{what}, with «Evals:» it judges {sorted(got)}, and with two values {sorted(before)}")
            bad = [l for l in H.ship_lines(three) if any(x in l.lower() for x in NOT_JUDGED)]
            if bad:
                problems.append(f"{what}, with «Evals:» the audit says it does not judge step 5: {bad[0][:200]}")
    rep.escenario("La auditoría admite «Evals:» (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P112", scenarios)
