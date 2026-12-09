#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 7: lo que no se puede leer.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

7. Lo que no se puede leer. Dada una política que GitHub no deja leer (otra respuesta que 404), una lista de archivos de
   la rama que GitHub da cortada, un archivo que no se puede leer como política, o unos datos recogidos por un
   `collect_github.py` anterior, entonces dice «sin comprobar» y por qué, nunca «cumple». Lo que sí leyó cuenta: un
   `claude: approves` hallado es «no cumple» aunque falte algo por leer.

How: step 5 «Revisa: el kit; Approve: solo comenta»; «cumple» and «no cumple» are read in the lines about Approve
(P107_budget_warns_never_blocks.ship_lines). End to end (collect_github.py --auditoria against the extended fake GitHub,
then audit.py):
- the tree has `.claude/approvals.yml`, to which GitHub answers 403, and `web/.claude/approvals.yml`, which only
  comments: collect's «politicas_completo» is false with a «politicas_motivo»; the audit says «sin comprobar» about
  Approve, with the reason (403, «accessible», «permiso» or «acceso»), and never «cumple»;
- the tree comes `truncated` with `web/.claude/approvals.yml`, which only comments: «sin comprobar» with the reason
  («cortad…», «truncad…», «entera» or «incomplet…»), never «cumple»;
- the same truncated tree, with `web/.claude/approvals.yml` saying `claude: approves`: «no cumple»;
- GitHub answers 403 to the tree: collect's «politicas» is null with its «politicas_motivo»; the audit, «sin comprobar»,
  never «cumple».
By hand, over the base data: a `.claude/approvals.yml` that cannot be read as a policy (an unclosed «[») gives «sin
comprobar», never «cumple»; and the data of an older collect_github.py (without «politicas»), «sin comprobar», never
«cumple». A policy GitHub answers 404 to is not a case here: the scenario leaves it out of «no deja leer».
Usage, from the repository root: python3 -I tests/acceptance/P107_what_cannot_be_read.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the fake GitHub, the data, the audit's runs)
import P107_approve_only_comments as C  # noqa: E402  (the policies)

FORBIDDEN = re.compile(r"403|accessible|permiso|acceso", re.I)
CUT = re.compile(r"cortad|truncad|entera|incomplet", re.I)
BROKEN = 'version: 1\nrules:\n  - purpose: "Sin cerrar"\n    paths: ["**"\n    verdict: { claude: comments, seats: 1\n'
WEB_APPROVES = C.HEAD + C.rule("La web", "    verdict: { claude: approves, seats: 1 }\n")


def unchecked(problems, what, text, reason=None):
    v = H.verdicts(text)
    if "sin comprobar" not in v:
        problems.append(f"{what}, no line about Approve says «sin comprobar»: {H.show(text)}")
    elif reason is not None and not any(reason.search(l) for l in H.ship_lines(text)):
        problems.append(f"{what}, the lines about Approve do not say why: {H.ship_lines(text)[:3]}")
    if "cumple" in v:
        problems.append(f"{what}, a line about Approve says «cumple»")


def scenarios(rep):
    problems = []
    tree = {"tree": H.TREE + [".claude/approvals.yml", "web/.claude/approvals.yml"], "truncated": False}
    data, path, _ = H.collect(problems, H.github(tree=tree, files={".claude/approvals.yml": 403,
                                                                    "web/.claude/approvals.yml": C.WEB}))
    if data is not None:
        if data.get("politicas_completo") is not False or not data.get("politicas_motivo"):
            problems.append(f"with a policy GitHub answers 403 to, collect_github.py gives politicas_completo "
                            f"{json.dumps(data.get('politicas_completo'))} and politicas_motivo "
                            f"{json.dumps(data.get('politicas_motivo'), ensure_ascii=False)}, not false with a reason")
        text = H.text_of(problems, path)
        if text:
            unchecked(problems, "with a policy GitHub answers 403 to", text, FORBIDDEN)
    cut = {"tree": H.TREE + ["web/.claude/approvals.yml"], "truncated": True}
    for what, web, want in (("with the tree truncated", C.WEB, "sin comprobar"),
                            ("with the tree truncated and «claude: approves» found", WEB_APPROVES, "no cumple")):
        data, path, _ = H.collect(problems, H.github(tree=cut, files={"web/.claude/approvals.yml": web}))
        if data is None:
            continue
        if data.get("politicas_completo") is not False:
            problems.append(f"{what}, collect_github.py gives politicas_completo {json.dumps(data.get('politicas_completo'))}, not false")
        text = H.text_of(problems, path)
        if not text:
            continue
        if want == "sin comprobar":
            unchecked(problems, what, text, CUT)
        elif "no cumple" not in H.verdicts(text):
            problems.append(f"{what}, no line about Approve says «no cumple»: {H.show(text)}")
    data, path, _ = H.collect(problems, H.github(tree=403))
    if data is not None:
        if data.get("politicas", "absent") is not None or not data.get("politicas_motivo"):
            problems.append(f"with the tree answered 403, collect_github.py gives politicas "
                            f"{json.dumps(data.get('politicas', 'absent'), ensure_ascii=False)[:80]} and politicas_motivo "
                            f"{json.dumps(data.get('politicas_motivo'), ensure_ascii=False)}, not null with a reason")
        text = H.text_of(problems, path)
        if text:
            unchecked(problems, "with the tree answered 403", text)
    b = H.base(problems)
    if b is not None:
        d = H.with_checks(b, {})
        text = H.text_of(problems, H.with_policies(d, [(".claude/approvals.yml", BROKEN)]))
        if text:
            unchecked(problems, "with a .claude/approvals.yml that cannot be read as a policy", text)
        text = H.text_of(problems, H.as_older(d))
        if text:
            unchecked(problems, "with the data of an older collect_github.py", text)
    rep.escenario("Lo que no se puede leer", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
