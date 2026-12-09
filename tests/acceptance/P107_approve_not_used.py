#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 5: Approve no se usa.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

5. Approve no se usa. Dado el paso 5 con «Approve: no se usa», cuando un repositorio tiene alguna política (las rutas
   del escenario 4), entonces dice «no cumple», nombra los archivos y dice si alguno lleva `claude: approves`; añade que
   la auditoría no ve si Approvals está apagado en los ajustes de Claude Ship, y que el archivo lo vuelve a encender en
   cuanto se permita. Sin ninguna, con la lista de archivos de la rama leída entera, «cumple».

How: by hand, over the base data (P107_budget_warns_never_blocks.py), with the configuracion.md of P07 with «Cómo se
trabaja» filled in and step 5 «Revisa: el kit; Approve: no se usa»:
- one policy, `web/.claude/approvals.yml`, that only comments: a line about Approve says «no cumple»; the output names
  the file and says «approves» (whether some policy carries it); and it says «Claude Ship», «apagad…» and «encend…»;
- two, `.claude/approvals.yml` that only comments and `api/.claude/approvals.yaml` with `claude: approves`: «no cumple»,
  both files named, and «claude: approves» said;
- none, with the tree read whole (`politicas` [] and `politicas_completo` true): a line about Approve says «cumple» and
  none «no cumple».
Usage, from the repository root: python3 -I tests/acceptance/P107_approve_not_used.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the data, the configuration, the audit's runs)
import P107_approve_only_comments as C  # noqa: E402  (the policies)


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        config = H.configuration(H.NOT_USED)
        d = H.with_checks(b, {})
        text = H.text_of(problems, H.with_policies(d, [("web/.claude/approvals.yml", C.WEB)]), config=config)
        if text:
            if "no cumple" not in H.verdicts(text):
                problems.append(f"with «Approve: no se usa» and a policy, no line about Approve says «no cumple»: {H.show(text)}")
            if "web/.claude/approvals.yml" not in text:
                problems.append("with «Approve: no se usa», the audit does not name the policy web/.claude/approvals.yml")
            if "approves" not in text.lower():
                problems.append("with «Approve: no se usa» and a policy that only comments, the audit does not say whether "
                                "some policy carries «claude: approves»")
            low = text.lower()
            if not ("claude ship" in low and "apagad" in low and "encend" in low):
                problems.append("the audit does not add that it does not see whether Approvals is off («apagado») in "
                                "Claude Ship's settings, and that the file turns it on again («encender»)")
        two = [(".claude/approvals.yml", C.DOCS), ("api/.claude/approvals.yaml", C.APPROVES)]
        text = H.text_of(problems, H.with_policies(d, two), config=config)
        if text:
            if "no cumple" not in H.verdicts(text):
                problems.append(f"with «Approve: no se usa» and two policies, no line about Approve says «no cumple»: {H.show(text)}")
            for p, _ in two:
                if p not in text:
                    problems.append(f"with «Approve: no se usa», the audit does not name the policy {p}")
            if "claude: approves" not in text.lower():
                problems.append("with a policy that carries «claude: approves», the audit does not say it")
        text = H.text_of(problems, H.with_policies(d, []), config=config)
        if text:
            v = H.verdicts(text)
            if "cumple" not in v or "no cumple" in v:
                problems.append(f"with «Approve: no se usa», no policy and the tree read whole, the lines about Approve "
                                f"say {sorted(v)}, not «cumple»: {H.show(text)}")
    rep.escenario("Approve no se usa", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
