#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 2: solo cuentan los checks de GitHub Actions.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

2. Solo cuentan los checks de GitHub Actions. Dados checks de otras apps (Claude Approvals, Code Review, un despliegue
   de vista previa) o estados de commit, entonces no cuentan: se reconoce GitHub Actions por la app del check, no por su
   nombre. Un check sin hora de inicio o de fin no se cuenta y el pull request dice «sin tiempo: <check>»; un pull
   request sin ningún check de GitHub Actions con tiempo dice «sin checks que medir», nunca «dentro del presupuesto». Si
   GitHub no deja leer los checks de un pull request, dice «no se pudo leer cuánto tardaron» y el motivo, para ese pull
   request, y sigue con los demás. Si los datos de `--datos` no traen los checks (los recogió un `collect_github.py`
   anterior), dice «sin comprobar: hay que recoger de nuevo», nunca «dentro del presupuesto».

How: end to end (collect_github.py --auditoria against the extended fake GitHub of P107_budget_warns_never_blocks.py,
then audit.py), the sample's five merged pull requests with, on their head commits:
- #52: a GitHub Actions suite of 5 minutes, and checks of other apps that take 30 to 40 minutes («approvals-verdict» and
  «code-review-summary» of the app `claude`, «Vercel – vista previa» of `vercel`): no line names those three;
- #53: GitHub answers 403 to its check runs: a line with 53 and «no se pudo leer cuánto tardaron», and the reason (403,
  «accessible», «permiso» or «acceso»); the audit goes on (#54 is still warned);
- #54: a GitHub Actions check «e2e» without a start time, and a GitHub Actions check named «Claude Code Review» that
  takes 11 minutes: «sin tiempo: e2e», and a line with 54, 11 and «Claude Code Review» (an Actions check counts whatever
  its name);
- #55: only a check of `vercel`, and #56 none: a line with «sin checks que medir» for each.
By hand, over the base data: with #52 alone and only checks of other apps, or only a GitHub Actions check without a time,
«sin checks que medir» and never «dentro del presupuesto»; and the data of an older collect_github.py (without
`head_sha` and `checks`), «sin comprobar: hay que recoger de nuevo» and never «dentro del presupuesto». Commit statuses
are not served by the fake: collect_github.py reads only check runs (contract, field 3), so there is nothing of them
to count.
Usage, from the repository root: python3 -I tests/acceptance/P107_only_actions_checks.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the fake GitHub, the data, the audit's runs)

OTHERS = ("approvals-verdict", "code-review-summary", "Vercel – vista previa")
REASON = re.compile(r"403|accessible|permiso|acceso", re.I)
NOTHING = "sin checks que medir"
UNREAD = "no se pudo leer cuánto tardaron"
OLDER = "sin comprobar: hay que recoger de nuevo"


def scenarios(rep):
    problems = []
    runs = {
        H.head(52): [H.run_("pruebas", "09:00:00", "09:05:00", 521),
                     H.run_("approvals-verdict", "09:00:00", "09:40:00", 522, app="claude"),
                     H.run_("code-review-summary", "09:00:00", "09:35:00", 522, app="claude"),
                     H.run_("Vercel – vista previa", "09:00:00", "09:30:00", 523, app="vercel")],
        H.head(53): 403,
        H.head(54): [H.run_("e2e", None, "09:03:00", 541), H.run_("Claude Code Review", "09:00:00", "09:11:00", 542)],
        H.head(55): [H.run_("Vercel – vista previa", "09:00:00", "09:30:00", 551, app="vercel")],
        H.head(56): [],
    }
    data, path, _ = H.collect(problems, H.github(check_runs=runs))
    if data is not None:
        text = H.text_of(problems, path)
        if text:
            for name in OTHERS:
                if name.lower() in text.lower():
                    problems.append(f"the audit names «{name}», a check of another app, which does not count")
            got = H.lines_with(text, H.number(53), UNREAD)
            if not got:
                problems.append(f"no line says #53 «{UNREAD}» (GitHub answered 403 to its checks): {H.show(text)}")
            elif not any(REASON.search(l) for l in got):
                problems.append(f"the line of #53 does not give the reason (403): {got[0][:200]}")
            if "sin tiempo: e2e" not in text.lower():
                problems.append(f"#54's check «e2e», without a start time, does not say «sin tiempo: e2e»: {H.show(text)}")
            if not H.lines_with(text, H.number(54), H.number(11), "Claude Code Review"):
                problems.append("no line warns #54 with 11 minutes and «Claude Code Review», a GitHub Actions check "
                                f"of 660 s whatever its name: {H.show(text)}")
            for n in (55, 56):
                if not H.lines_with(text, H.number(n), NOTHING):
                    problems.append(f"#{n}, without any GitHub Actions check with a time, does not say «{NOTHING}»")
    b = H.base(problems)
    if b is not None:
        cases = (("only checks of other apps", [H.check("Vercel – vista previa", "09:00:00", "09:30:00", 1, app="vercel"),
                                                H.check("approvals-verdict", "09:00:00", "09:40:00", 2, app="claude")]),
                 ("only a GitHub Actions check without a time", [H.check("e2e", "09:00:00", None, 3)]))
        for what, checks in cases:
            text = H.text_of(problems, H.with_checks(b, {52: checks}, keep=[52]))
            if text:
                if NOTHING not in text.lower():
                    problems.append(f"with #52 alone and {what}, the audit does not say «{NOTHING}»: {H.show(text)}")
                if H.WITHIN in text.lower():
                    problems.append(f"with #52 alone and {what}, the audit says «{H.WITHIN}»")
        text = H.text_of(problems, H.as_older(H.with_checks(b, {})))
        if text:
            if OLDER not in text.lower():
                problems.append(f"with the data of an older collect_github.py, the audit does not say «{OLDER}»: "
                                f"{H.show(text)}")
            if H.WITHIN in text.lower():
                problems.append(f"with the data of an older collect_github.py, the audit says «{H.WITHIN}»")
    rep.escenario("Solo cuentan los checks de GitHub Actions", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
