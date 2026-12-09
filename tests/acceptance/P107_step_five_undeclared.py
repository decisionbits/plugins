#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 6: el paso 5 sin declarar o con otro texto.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

6. El paso 5 sin declarar o con otro texto. Dado el paso 5 todavía entre corchetes, o sin la sección «Cómo se
   trabaja», entonces dice «paso 5 sin declarar» y no juzga Claude Approvals, pero sí dice si encontró una política y si
   lleva `claude: approves`. Dado un valor que no es uno de los cuatro fijos, uno solo de los dos, o los dos «Revisa» a
   la vez, dice el texto y que no lo juzga. Con «Estado» en «no aplica · motivo», no juzga y lo dice. Si la sección está
   en los dos archivos de configuración y no dicen lo mismo, lo dice y no juzga.

How: by hand, over the base data with one policy, `.claude/approvals.yml`, that says `claude: approves` in the rule
«Cambios de documentación». «No juzga» is read as: no line about Approve or step 5 (P107_budget_warns_never_blocks.
ship_lines) says «cumple» or «no cumple».
- step 5 as the template leaves it, in brackets, and P07's configuracion.md without «Cómo se trabaja»: «paso 5 sin
  declarar», no judgment, and the output names `.claude/approvals.yml` and says «claude: approves»;
- «Revisa: el kit; Approve: a veces», «Approve: solo comenta» alone, and «Revisa: el kit; Revisa: Claude Ship; Approve:
  solo comenta»: the output says that text and «juzga» (that it does not judge it), with no judgment;
- «Estado» «no aplica · no usamos Claude Ship»: the output says «no aplica», with no judgment;
- «Configuración de plataforma» in `ventas/portal/entregables/plataforma.md` with step 5 «Revisa: el kit; Approve:
  solo comenta», and «Configuración de repositorios» in `configuracion.md` with «Revisa: el kit; Approve: no se usa»:
  the output names both files, with no judgment.
Usage, from the repository root: python3 -I tests/acceptance/P107_step_five_undeclared.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the data, the configuration, the audit's runs)
import P107_approve_only_comments as C  # noqa: E402  (the policies)

UNDECLARED = "paso 5 sin declarar"
PLATFORM = "ventas/portal/entregables/plataforma.md"
TWO_FILES = [(A.PROYECTO_MD, f"Configuración de plataforma: {A.CONFIG}\n",   # after P07's WITH_CONFIG
              f"Configuración de plataforma: {PLATFORM}\n")]


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        policy = C.CASES[0][1]   # .claude/approvals.yml, «Cambios de documentación», claude: approves inline
        d = H.with_policies(H.with_checks(b, {}), policy)

        def judged(what, text):
            v = H.verdicts(text) & {"cumple", "no cumple"}
            if v:
                problems.append(f"{what}, a line about Approve judges it: {sorted(v)}")

        for what, config in (("with step 5 in brackets", H.configuration(None)),
                             ("without «Cómo se trabaja»", H.configuration(section=False))):
            text = H.text_of(problems, d, config=config)
            if not text:
                continue
            if UNDECLARED not in text.lower():
                problems.append(f"{what}, the audit does not say «{UNDECLARED}»: {H.show(text)}")
            judged(what, text)
            if ".claude/approvals.yml" not in text or "claude: approves" not in text.lower():
                problems.append(f"{what}, the audit does not say that it found .claude/approvals.yml and that it "
                                "carries «claude: approves»")
        for value in ("Revisa: el kit; Approve: a veces", "Approve: solo comenta",
                      "Revisa: el kit; Revisa: Claude Ship; Approve: solo comenta"):
            text = H.text_of(problems, d, config=H.configuration(value))
            if not text:
                continue
            what = f"with step 5 «{value}»"
            if value not in text:
                problems.append(f"{what}, the audit does not say that text: {H.show(text)}")
            if "juzga" not in text.lower():
                problems.append(f"{what}, the audit does not say that it does not judge it («juzga»)")
            judged(what, text)
        text = H.text_of(problems, d, config=H.configuration(H.ONLY_COMMENTS, "no aplica · no usamos Claude Ship"))
        if text:
            what = "with step 5's «Estado» «no aplica · no usamos Claude Ship»"
            if not any("no aplica" in l.lower() for l in H.ship_lines(text)):
                problems.append(f"{what}, no line about Approve or step 5 says «no aplica»: {H.show(text)}")
            judged(what, text)
        text = H.text_of(problems, d, config=H.configuration(H.NOT_USED), changes=TWO_FILES,
                         files={PLATFORM: H.configuration(H.ONLY_COMMENTS)})
        if text:
            what = "with «Cómo se trabaja» saying different things in the two configuration files"
            for f in ("plataforma.md", "configuracion.md"):
                if f not in text:
                    problems.append(f"{what}, the audit does not name {f}: {H.show(text)}")
            judged(what, text)
    rep.escenario("El paso 5 sin declarar o con otro texto", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
