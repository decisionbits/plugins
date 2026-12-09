#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 5 (solo texto): la receta por tipo de producto.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

5. La receta por tipo de producto (solo texto). Dados `agents/verifier.md` y «The verification» de la skill, entonces
   dicen cómo se prueba el producto en marcha según la fila «Tipo de producto»: una web, en un navegador contra la
   vista previa o el entorno de prueba; una API, con llamadas al servicio en marcha; un plugin, instalado en una raíz
   de prueba; otro tipo, lo que diga la celda; con capturas donde haya pantalla. Sin la fila, lo dice y prueba con lo
   que dice «Dónde corre». El encargo lleva «Cuentas de prueba» y «Datos de prueba» de la configuración.

How: the text of plugins/decisionbits-local/agents/verifier.md (the agent, which tests) and of the section «## The
verification» of plugins/decisionbits-local/skills/development/SKILL.md (up to the next «## »: what the session puts in
the brief). Key phrases, case-insensitive, English or Spanish, each on one line (a line is a paragraph or a bullet):
- verifier.md names «Tipo de producto» and «Dónde corre»;
- a line with «web» and «browser»/«navegador» and «preview»/«vista previa»/«test environment»/«entorno de prueba»;
- a line with «API» and «call»/«llamada» and «running»/«en marcha»;
- a line with «plugin» and «install»/«instal» and «test root»/«raíz de prueba»;
- a line with «other»/«otro» and «cell»/«celda»;
- «screenshot», «capture» or «captura»;
- a line with «Dónde corre» and «without»/«sin»/«missing»/«no row»/«falta» (without the row, it says so and uses
  «Dónde corre»);
- the section of the skill names «Tipo de producto», «Cuentas de prueba» and «Datos de prueba».
What the agent really does with it is left to the evals and the verification of the candidate.

This file also holds what the other text tests of P108 share: how the two texts are read.
Usage, from the repository root: python3 -I tests/acceptance/P108_recipe_by_product_type.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "decisionbits-local"
VERIFIER = PLUGIN / "agents" / "verifier.md"
SKILL = PLUGIN / "skills" / "development" / "SKILL.md"
SECTION = "## The verification"


def verifier():
    if not VERIFIER.is_file():
        raise flow.Montaje(f"the agent is not at {VERIFIER.relative_to(REPO)}")
    return VERIFIER.read_text(encoding="utf-8")


def section():
    """The section «## The verification» of the development skill, up to the next «## », or "" without it."""
    if not SKILL.is_file():
        raise flow.Montaje(f"the skill is not at {SKILL.relative_to(REPO)}")
    lines = SKILL.read_text(encoding="utf-8").split("\n")
    out, inside = [], False
    for l in lines:
        if l.startswith("## "):
            if inside:
                break
            inside = l.strip() == SECTION
        if inside:
            out.append(l)
    return "\n".join(out)


def line_with(text, *patterns):
    """Whether one line of the text matches every pattern (regex, case-insensitive)."""
    return any(all(re.search(p, l, re.I) for p in patterns) for l in text.split("\n"))


def need(problems, where, text, what, *patterns):
    if not line_with(text, *patterns):
        problems.append(f"{where} has no line that says {what} ({' + '.join(patterns)})")


V, S = "agents/verifier.md", "«## The verification» of the development skill"


def scenarios(rep):
    problems = []
    v, s = verifier(), section()
    if not s:
        problems.append(f"the development skill has no section «{SECTION}»")
    need(problems, V, v, "«Tipo de producto»", r"Tipo de producto")
    need(problems, V, v, "a web in a browser against the preview or the test environment",
         r"\bweb\b", r"browser|navegador", r"preview|vista previa|test environment|entorno de prueba")
    need(problems, V, v, "an API with calls to the running service", r"\bAPI\b", r"\bcall|llamada", r"running|en marcha")
    need(problems, V, v, "a plugin installed on a test root", r"\bplugin\b", r"install|instal", r"test root|ra[ií]z de prueba")
    need(problems, V, v, "another type, what its cell says", r"\bother\b|\botro\b", r"\bcell\b|\bcelda\b")
    need(problems, V, v, "captures where there is a screen", r"screenshot|capture|captura")
    need(problems, V, v, "without the row, it says so and tests with «Dónde corre»", r"D[oó]nde corre",
         r"\bwithout\b|\bsin\b|missing|no row|falta")
    for name in ("Tipo de producto", "Cuentas de prueba", "Datos de prueba"):
        need(problems, S, s, f"«{name}» in the brief", re.escape(name))
    rep.escenario("La receta por tipo de producto (solo texto)", problems)


if __name__ == "__main__":   # the other text tests of P108 import what they share from here
    flow.principal("P108", scenarios)
