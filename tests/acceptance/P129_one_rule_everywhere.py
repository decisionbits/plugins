#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 9: la misma regla en todos los textos.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

9. Dados la skill `review` (introducción, «When», el paso 1, el ejemplo del paso 4 y el ejemplo final), la plantilla
   `templates/claude-md.md`, el `CLAUDE.md` de este repositorio, `CONTRIBUTING.md` y el comentario de cabecera de
   `review.yml`, entonces todos dicen la misma regla de tamaño y ninguno dice ya «three … for a version»; la auditoría de
   la arquitectura sigue con sus tres lentes, y la cláusula de la Review de Claude Ship de la plantilla queda igual.

Definitions approved with the scenarios: la plantilla trae la fila «Delicado» para que cada proyecto ponga sus rutas; la
de este repositorio dice: `hooks/`, `skills/session/permissions.py`, `verify.sh`, `skills/development/templates/`,
`lib/context_core/`, `.github/workflows/`, `tests/acceptance/run.py`, `tests/acceptance/flow.py`,
`tests/acceptance/test_control.py` y `.claude-plugin/plugin.json`.

How (the texts):
- No unit (paragraph, list item, table row) of the skill's introduction, «When», «Step 1», «Step 4» or «Example», of the
  row «How it is reviewed» of the template and of `CLAUDE.md`, of the review bullet of `CONTRIBUTING.md` or of the header
  comment of `review.yml` gives three lenses (or errors, risks and objective) «for a version», «a version or a phase»
  or the like.
- The same rule: the introduction names the errors lens, something delicate and a phase; the row «How it is reviewed» of
  the template and of `CLAUDE.md` names the errors, risks and objective lenses, «Delicado» and a phase; `CONTRIBUTING.md`'s
  review bullet and `review.yml`'s header comment name the risks lens with something delicate; the final example, if it
  proposes three lenses, gives as its reason something delicate and a phase that closes, or «a fondo».
- The template has a row «Delicado» and keeps «o la Review de Claude Ship, si la configuración lo dice» in «How it is
  reviewed»; this repository's `CLAUDE.md` has a row «Delicado» whose paths in backticks are exactly the ten above.
- «The architecture audit» still proposes the three lenses, errors, risks and objective.
Usage, from the repository root: python3 -I tests/acceptance/P129_one_rule_everywhere.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402


CLAUDE_SHIP = "o la Review de Claude Ship, si la configuración lo dice"


def scenarios(rep):
    skill = R.read(R.SKILL)
    template, claude, contributing, yml = (R.read(f) for f in (R.TEMPLATE, R.CLAUDE_MD, R.CONTRIBUTING, R.REVIEW_YML))
    m = re.search(r"^# [^\n]*\n(.*?)(?=^## )", skill, re.M | re.S)
    intro = m.group(1) if m else ""
    header = "\n".join(l.lstrip("# ") for l in yml.split("\n")[: next((i for i, l in enumerate(yml.split("\n"))
                                                                     if l.startswith("on:")), 0)] if l.startswith("#"))
    bullet = "\n".join(l for l in contributing.split("\n") if re.match(r"\s*- ", l) and "`review`" in l)
    t_row, c_row = R.row(template, "How it is reviewed"), R.row(claude, "How it is reviewed")
    problems = []
    texts = (("the skill's introduction", intro), ("the skill's «When»", R.section(skill, "When")),
             ("the skill's «Step 1»", R.section(skill, "Step 1")), ("the skill's «Step 4»", R.section(skill, "Step 4")),
             ("the skill's «Example»", R.section(skill, "Example")),
             ("the template's «How it is reviewed»", t_row or ""), ("CLAUDE.md's «How it is reviewed»", c_row or ""),
             ("CONTRIBUTING.md's review bullet", bullet), ("review.yml's header comment", header))
    for name, text in texts:
        for u in R.says_three_for_a_version(text):
            problems.append(f"{name} still gives three lenses for a version: «{u.strip()[:160]}»")
    if not R.some(intro, r"errors", r"delicate", r"phase"):
        problems.append("the skill's introduction does not say the rule: the errors lens, and more for something delicate or "
                        "a phase that closes")
    for name, cell in (("templates/claude-md.md", t_row), ("CLAUDE.md", c_row)):
        if cell is None:
            problems.append(f"{name} has no row «How it is reviewed»")
        elif not all(re.search(p, cell, re.I) for p in (r"errors", r"risks", r"objective", r"Delicado", r"phase")):
            problems.append(f"the row «How it is reviewed» of {name} does not say the rule: the errors lens, risks for what "
                            "is in «Delicado», objective for a phase that closes")
    if t_row is not None and CLAUDE_SHIP not in t_row:
        problems.append("the template's row «How it is reviewed» no longer says «" + CLAUDE_SHIP + "»")
    if R.row(template, "Delicado") is None:
        problems.append("templates/claude-md.md has no row «Delicado» for the project's paths")
    d = R.row(claude, "Delicado")
    if d is None:
        problems.append("CLAUDE.md has no row «Delicado»")
    else:
        got = re.findall(r"`([^`]+)`", d)
        if sorted(got) != sorted(R.DELICATE):
            problems.append(f"CLAUDE.md's row «Delicado» lists {got}, not exactly {list(R.DELICATE)}")
    if not R.some(bullet, r"risks", r"delicate"):
        problems.append("CONTRIBUTING.md's review bullet does not say that something delicate adds the risks lens")
    if not R.some(header, r"risks", r"delicate"):
        problems.append("review.yml's header comment does not say that something delicate adds the risks lens")
    example = R.section(skill, "Example")
    if re.search(R.THREE, example, re.I) and not (
            (re.search(r"delicate|Delicado", example, re.I) and re.search(R.CLOSES, example, re.I))
            or re.search(r"a fondo", example, re.I)):
        problems.append("the skill's final example proposes three lenses without something delicate and a phase that "
                        "closes, nor «a fondo»")
    if not R.near(R.section(skill, "The architecture audit"), r"three lenses", r"errors, risks and objective"):
        problems.append("«The architecture audit» no longer proposes the three lenses, errors, risks and objective")
    rep.escenario("9 · La misma regla en todos los textos", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
