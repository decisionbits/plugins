#!/usr/bin/env python3
"""P93 · The template (scenarios 21 to 23 of `taller/escenarios-P92-P93.md`, with the row «Al unir» of the kit's
template, approved by Juanjo Jiménez-Alfaro on 2026-12-06 after consulting Fable (decisionbits-product/plugin#2026-12-06-8)).

23. The template. A new project brings the row «Al unir» with its example text. Projects that already exist are not
    migrated, and the audit does not touch it.

What is checked: the kit's template `skills/development/templates/configuration.md` has, in its «## Verificación»
section, the sentence «Dónde se prueba la aplicación antes del sí, y qué pasa al darlo» and, after «Dónde corre», the row
«Al unir» whose cell is the approved example text, between brackets; configuration_verification over the template as it
is gives "" for both rows (the example is not taken as written). That the audit does not touch the row is checked by P07's
tests, which run the audit over a configuration with this template.
Usage, from the repository root: python3 -I tests/acceptance/P93_template_on_merge.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import P93_board_reads_configuration as C  # noqa: E402  (where the template is)
import json  # noqa: E402

INTRO = "Dónde se prueba la aplicación antes del sí, y qué pasa al darlo"
ROW = ("| Al unir | [Qué pasa cuando quien acepta une: «se publica sola»; «la despliega después [quién]»; o «pasa por la "
       "revisión de la tienda, y la envía [quién]». Con varios repositorios que publican distinto, uno por uno: «web: …; "
       "app: …»] |")


def scenarios(inf):
    problems = []
    if not C.TEMPLATE.is_file():
        raise flow.Montaje(f"the configuration template is not at {C.TEMPLATE}")
    text = C.TEMPLATE.read_text(encoding="utf-8")
    ver = text.split("## Verificación", 1)[1] if "## Verificación" in text else ""
    if not ver:
        problems.append("the template has no section «## Verificación»")
    else:
        if INTRO not in ver:
            problems.append(f"«Verificación» does not say «{INTRO}»")
        lines = [l.rstrip() for l in ver.split("\n")]
        if ROW not in lines:
            problems.append(f"«Verificación» does not have the row «{ROW[:60]}…» as approved")
        else:
            where = next((n for n, l in enumerate(lines) if l.startswith("| Dónde corre |")), None)
            if where is None or lines.index(ROW) != where + 1:
                problems.append("the row «Al unir» does not come right after «Dónde corre»")
    f = V.reader("configuration_verification", problems)
    if f is not None:
        got = V.call(f, [text], problems, "configuration_verification(the template)")
        if got is not None and got != {"donde_corre": "", "al_unir": ""}:
            problems.append(f"configuration_verification(the template) gives {json.dumps(got, ensure_ascii=False, default=str)[:240]}, not both empty")
    inf.escenario("The template", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
