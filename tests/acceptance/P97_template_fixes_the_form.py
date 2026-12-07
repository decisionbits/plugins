#!/usr/bin/env python3
"""P97 · The template asks for the form (scenario 14 of P97, added on 2026-12-07 with Juanjo Jiménez-Alfaro's yes after
the 2.2.5 review).

14. The template asks for it. `agents/scenarios.md` and the scenarios brief's template fix the summary's form and name:
    `SUMMARY.md` or `RESUMEN.md` in the acceptance folder; one section «## <ID> · <name>» per piece; a table whose
    first column starts with «Título»; one row per approved scenario, «(esencial)» at the end when it is; control cases
    starting with «Añadido». Neither leaves the name to the repository's `CLAUDE.md`.

Read as text, from the repository root: plugins/decisionbits-local/agents/scenarios.md and
plugins/decisionbits-local/skills/development/templates/scenarios-brief.md. Each must name SUMMARY.md and RESUMEN.md,
«## <ID> · », «Título», «(esencial)» and «Añadido», and neither may say «the name the repository's `CLAUDE.md` gives».
Usage, from the repository root: python3 -I tests/acceptance/P97_template_fixes_the_form.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILES = ("plugins/decisionbits-local/agents/scenarios.md",
         "plugins/decisionbits-local/skills/development/templates/scenarios-brief.md")
MUST = ("SUMMARY.md", "RESUMEN.md", "## <ID> · ", "Título", "(esencial)", "Añadido")
MUST_NOT = "the name the repository's `CLAUDE.md` gives"


def scenarios(inf):
    problems = []
    for rel in FILES:
        p = ROOT / rel
        if not p.is_file():
            problems.append(f"{rel} is not there")
            continue
        t = p.read_text(encoding="utf-8")
        missing = [m for m in MUST if m not in t]
        if missing:
            problems.append(f"{rel} does not fix the summary's form: it lacks {missing}")
        if MUST_NOT in t:
            problems.append(f"{rel} still leaves the summary's name to the repository's CLAUDE.md")
    inf.escenario("The template asks for the form", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
