#!/usr/bin/env python3
"""P128 · Un «Kit · » que solo trae kit · scenarios 4 (the audit's half) and 10 (esencial): the control and the audit say
the same.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-3, in
decisionbits-product/plugin/taller/escenarios-F24.md:

4. A «Kit · …» that only touches `.github/pull_request_template.md` passes; and the audit classifies it as «kit».
10. (esencial) Given cases 1 to 6 and the titles «Kit·x» and « Kit · x», when they are classified with `audit.py`
    (`classify`) and with the control, then both say the same: passes ↔ «kit», fails ↔ «fuera». Only the classification
    is compared, not the list of files. Accepted exception: a file outside the kit renamed to a kit file.

How: each case runs the template's whole workflow (flow.comprobar) and `audit.classify` on a merged pull request with the
same title and the files the diff touches (deleted ones by their name, as GitHub's API lists them), with the control's
keys of the template. «Fails» is red with the rule's message; «passes» is green with no error.
Usage, from the repository root: python3 -I tests/acceptance/P128_control_and_audit_agree.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402

DEV = D.PLUGIN / "skills" / "development"
MESSAGE = "solo trae el kit: nombra la pieza o lleva el código al pull request de su versión"


def audit():
    if not (DEV / "audit.py").is_file():
        raise flow.Montaje(f"audit.py is not at {DEV}")
    sys.path.insert(0, str(DEV))
    import audit as A  # noqa: E402
    return A


def scenarios(inf):
    A = audit()
    acc, active = flow.plantilla_activas()
    env_wf, _ = flow.plantilla()
    c = A.control({"ACEPTACION": acc, "ACTIVAS": active, "CORREDOR": env_wf.get("CORREDOR") or "pytest"})
    extra, _ = flow.marcas()
    base = {active: "P05\n", f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "pasa"), f"{acc}/conftest.py": "\n"}

    def both(b, head, title):
        rc, out = flow.comprobar(b, head, title, extra)
        if rc != 0 and any(MESSAGE in l for l in flow.errores(out)):
            ctl = "fuera"
        elif rc == 0 and not flow.errores(out):
            ctl = "kit"
        else:
            ctl = f"otro ({(flow.errores(out) or ['salida ' + str(rc)])[0][:120]})"
        kind, _ = A.classify({"title": title, "files": sorted(head), "user": "ana", "merged_at": "2026-12-10T10:00:00Z"},
                             {"P01", "P05"}, c)
        return ctl, kind

    # 4 · the pull request template, in the audit
    p = []
    for path in (".github/pull_request_template.md", "PULL_REQUEST_TEMPLATE.md", "docs/Pull_Request_Template.md",
                 ".github/PULL_REQUEST_TEMPLATE/cambio.md"):
        kind, _ = A.classify({"title": "Kit · plantilla", "files": [path], "user": "ana"}, {"P05"}, c)
        if kind != "kit":
            p.append(f"the audit classifies «Kit · » with {path} as «{kind}», not «kit»")
    inf.escenario("4 · The audit counts the pull request template as kit", p)

    # 10 · the same verdict
    cases = [
        ("1 kit only", base, {"CLAUDE.md": "# r\n", ".github/workflows/otro.yml": "name: o\n", f"{acc}/conftest.py": "# a\n"},
         "Kit · reglas"),
        ("2 code", base, {"CLAUDE.md": "# r\n", "pyproject.toml": "[x]\n"}, "Kit · pytest"),
        ("3 piece test", base, {f"{acc}/P01_x.py": flow.sembrada("P01_x", "pasa")}, "Kit · pruebas"),
        ("3 piece test in a subfolder", base, {f"{acc}/sub/P01_x.py": "x = 1\n"}, "Kit · pruebas"),
        ("3 piece test deleted", base, {f"{acc}/P05_alta.py": None}, "Kit · pruebas"),
        ("3 a piece's .md", base, {f"{acc}/P01_notas.md": "n\n"}, "Kit · notas"),
        ("4 template", base, {".github/pull_request_template.md": "## Qué\n"}, "Kit · plantilla"),
        ("5 empty", base, {}, "Kit · nada"),
        ("6 no folder, code", {}, {"pipeline/lib.sh": "true\n"}, "Kit · despliegue"),
        ("6 no folder, kit", {}, {"CLAUDE.md": "# r\n"}, "Kit · reglas"),
        ("Kit·x", base, {"pyproject.toml": "[x]\n"}, "Kit·x"),
        (" Kit · x", base, {"CODEOWNERS": "* @ana\n"}, " Kit · x"),
    ]
    p = []
    for name, b, head, title in cases:
        ctl, kind = both(b, head, title)
        if ctl != kind:
            p.append(f"{name}: the control says «{ctl}», the audit «{kind}»")
    inf.escenario("10 · The control and the audit say the same (esencial)", p)


if __name__ == "__main__":
    flow.principal("P128", scenarios)
