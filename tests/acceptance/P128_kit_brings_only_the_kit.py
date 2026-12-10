#!/usr/bin/env python3
"""P128 · Un «Kit · » que solo trae kit · scenarios 1 to 9 and 11, against the control.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-3, reviewed by
Fable 5.2 (approve with changes, ten objections applied), in decisionbits-product/plugin/taller/escenarios-F24.md:

1. (esencial) A «Kit · …» pull request that only touches kit files passes.
2. (esencial) A «Kit · …» that touches a file outside the kit fails with «Un «Kit · » solo trae el kit: nombra la pieza o
   lleva el código al pull request de su versión», followed by the first three of those files in the diff's order and,
   if there are more, «y N más».
3. A «Kit · …» that adds, changes or deletes a piece's test (`P01_x.py`, `sub/P01_x.py` or `P01_notas.md`) fails the same.
4. A «Kit · …» that only touches `.github/pull_request_template.md` passes (the audit's half is in
   P128_control_and_audit_agree.py).
5. A «Kit · …» with no file changed passes.
6. (esencial) In a repository without the acceptance folder, a «Kit · …» that touches code fails the same: the rule is
   checked before the exit «no hay nada que proteger».
7. The same change with code outside the kit, titled «P01 · …», «P01 + P02 · …», «Escenarios · P01» (only P01's tests),
   `Revert "Kit · …"` and a title without a prefix: this rule does not make it fail; each stays as in 2.3.7.
8. A bot's or unprefixed pull request that only changes workflows passes, as today (regression).
9. The rule holds the same with the pull request as a draft and ready.
11. This repository's own control carries the rule (test_control.py checks it matches the template).

How: the whole workflow of the template on a temporary repository (flow.comprobar), as P30. «Kit» title forms: «Kit · »,
«Kit·» and « Kit · ». «As in 2.3.7» in 7 is read as green with no error that says «solo trae el kit»: each of those
cases is green in 2.3.7 (the scenarios pull request with its test failing, as a piece not on the list). The bot in 8 is
the author's login «dependabot[bot]»: the control does not look at the author in this step, so it is a regression.
Usage, from the repository root: python3 -I tests/acceptance/P128_kit_brings_only_the_kit.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

MESSAGE = "solo trae el kit: nombra la pieza o lleva el código al pull request de su versión"
OWN = pathlib.Path(__file__).resolve().parents[2] / ".github" / "workflows" / "pruebas-aceptacion.yml"


def base_with_tests(acc, active, extra_files=None):
    b = {active: "P05\n", f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "pasa"), f"{acc}/conftest.py": "\n"}
    b.update(extra_files or {})
    return b


def red_with_message(rc, out, names=(), more=None):
    p = []
    if rc == 0:
        p.append("the control stayed green")
    errs = [l for l in flow.errores(out) if MESSAGE in l]
    if not errs:
        p.append(f"no error says «…{MESSAGE}»: {flow.errores(out)[:1]}")
        return p
    line = errs[0]
    for n in names:
        if n not in line:
            p.append(f"the error does not name {n}: {line[:200]}")
    if more is not None and f"y {more} más" not in line:
        p.append(f"the error does not say «y {more} más»: {line[:200]}")
    return p


def green_without_rule(rc, out):
    p = flow.verde(rc, out)
    if MESSAGE in out:
        p.append("the output says «solo trae el kit»")
    return p


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    extra, _ = flow.marcas()
    base = base_with_tests(acc, active)

    # 1 · only kit files, in each title form
    kit = {"CLAUDE.md": "# reglas\n", ".github/workflows/otro.yml": "name: otro\n", "CODEOWNERS": "* @ana\n",
           ".github/dependabot.yml": "version: 2\n", active: "P05\n\n", f"{acc}/conftest.py": "# arnés\n",
           f"{acc}/sub/ayuda.py": "x = 1\n"}
    p = []
    for title in ("Kit · reglas nuevas", "Kit·reglas nuevas", " Kit · reglas nuevas"):
        rc, out = flow.comprobar(base, kit, title, extra)
        p += [f"«{title}»: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("1 · A «Kit · » with only kit files passes (esencial)", p)

    # 2 · code outside the kit: names the first three in the diff's order, and how many more
    p = []
    rc, out = flow.comprobar(base, {"CLAUDE.md": "# reglas\n", "pyproject.toml": "[x]\n"}, "Kit · pytest", extra)
    p += red_with_message(rc, out, ["pyproject.toml"])
    for title in ("Kit·pytest", " Kit · pytest"):
        rc, out = flow.comprobar(base, {"pyproject.toml": "[x]\n"}, title, extra)
        p += [f"«{title}»: {x}" for x in red_with_message(rc, out, ["pyproject.toml"])]
    five = {"a.py": "1\n", "b.py": "1\n", "c.py": "1\n", "d.py": "1\n", "pipeline/lib.sh": "true\n"}
    rc, out = flow.comprobar(base, five, "Kit · varios", extra)
    p += red_with_message(rc, out, ["a.py", "b.py", "c.py"], more=2)
    inf.escenario("2 · A «Kit · » with code fails and names it (esencial)", p)

    # 3 · a piece's test: added, changed, deleted; in a subfolder; a piece's .md
    p = []
    cases = [({f"{acc}/P01_x.py": flow.sembrada("P01_x", "pasa")}, "P01_x.py", base),
             ({f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "pasa") + "\n"}, "P05_alta.py", base),
             ({f"{acc}/P05_alta.py": None}, "P05_alta.py", base),
             ({f"{acc}/sub/P01_x.py": "x = 1\n"}, "P01_x.py", base),
             ({f"{acc}/P01_notas.md": "notas\n"}, "P01_notas.md", base)]
    for head, name, b in cases:
        rc, out = flow.comprobar(b, head, "Kit · pruebas", extra)
        p += [f"{name}: {x}" for x in red_with_message(rc, out, [name])]
    inf.escenario("3 · A «Kit · » with a piece's test fails", p)

    # 4 · the pull request template counts as kit
    p = []
    for path in (".github/pull_request_template.md", "PULL_REQUEST_TEMPLATE.md", "docs/Pull_Request_Template.md",
                 ".github/PULL_REQUEST_TEMPLATE/cambio.md"):
        rc, out = flow.comprobar(base, {path: "## Qué\n"}, "Kit · plantilla", extra)
        p += [f"{path}: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("4 · The pull request template counts as kit", p)

    # 5 · an empty «Kit · »
    rc, out = flow.comprobar(base, {}, "Kit · nada", extra)
    inf.escenario("5 · An empty «Kit · » passes", green_without_rule(rc, out))

    # 6 · no acceptance folder: the rule goes before «no hay nada que proteger»
    p = []
    rc, out = flow.comprobar({}, {"pipeline/lib.sh": "true\n"}, "Kit · despliegue", extra)
    p += red_with_message(rc, out, ["pipeline/lib.sh"])
    rc, out = flow.comprobar({}, {"CLAUDE.md": "# reglas\n"}, "Kit · reglas", extra)
    p += [f"only kit: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("6 · Without the acceptance folder the rule still holds (esencial)", p)

    # 7 · other titles with code: this rule does not touch them
    p = []
    code = {"app/main.py": "x = 2\n", "pyproject.toml": "[x]\n"}
    for title in ("P01 · algo", "P01 + P02 · algo", 'Revert "Kit · pytest"', "Arregla el login"):
        rc, out = flow.comprobar(base, code, title, extra)
        p += [f"«{title}»: {x}" for x in green_without_rule(rc, out)]
    rc, out = flow.comprobar(base, {f"{acc}/P01_x.py": flow.sembrada("P01_x", "falla")}, "Escenarios · P01", extra)
    p += [f"«Escenarios · P01»: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("7 · Pieces, scenarios, reverts and unprefixed titles stay as in 2.3.7", p)

    # 8 · a bot's or unprefixed pull request with only workflows (regression)
    p = []
    wf = {".github/workflows/otro.yml": "name: otro v2\n"}
    for title, author in (("Bump actions/checkout from 4 to 5", "dependabot[bot]"), ("Actualiza el workflow", "ana")):
        rc, out = flow.comprobar(base, wf, title, extra, autor=author)
        p += [f"«{title}»: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("8 · A bot's or unprefixed pull request with only workflows passes", p)

    # 9 · draft and ready
    p = []
    for draft in (True, False):
        rc, out = flow.comprobar(base, {"pyproject.toml": "[x]\n"}, "Kit · pytest", extra, borrador=draft)
        p += [f"draft={draft}: {x}" for x in red_with_message(rc, out, ["pyproject.toml"])]
        rc, out = flow.comprobar(base, {"CLAUDE.md": "# r\n"}, "Kit · reglas", extra, borrador=draft)
        p += [f"draft={draft}, only kit: {x}" for x in green_without_rule(rc, out)]
    inf.escenario("9 · The same as a draft and ready", p)

    # 11 · this repository's own control carries the rule
    p = []
    if not OWN.is_file():
        p.append(f"{OWN} is not there")
    elif MESSAGE not in OWN.read_text(encoding="utf-8"):
        p.append("this repository's own control does not carry the rule")
    inf.escenario("11 · This repository's control carries the rule", p)


if __name__ == "__main__":
    flow.principal("P128", scenarios)
