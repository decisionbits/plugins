#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 8: Claude declara los pasos.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

8. Claude declara los pasos. Dada la frase `declara cómo se trabaja en <proyecto>`, entonces la skill de desarrollo
   propone las filas de «Cómo se trabaja» que faltan, con lo que el proyecto ya tiene (alcance, diseño, prototipos,
   plan, configuración), las enseña enteras y con el sí las escribe con fecha de hoy; no toca filas ya declaradas.

How, by words as P114_version_absorbs_them.py checks the skill: the development skill's SKILL.md (written in English with
the kit's Spanish terms) has exactly one paragraph (text between blank lines) that says, case aside, each of these, any
one of the alternatives of each group:
- the phrase `declara cómo se trabaja en <proyecto>`, and «Cómo se trabaja»;
- that it proposes («propos») the missing rows («missing», «undeclared», «sin declarar» or «faltan»);
- what the project has: «scope» or «alcance»; «design» or «diseño»; «prototyp»; «plan»; «configuration»,
  «configuración» or «configuracion.md»;
- that it shows them whole («whole», «in full» or «enteras»), writes them with the yes («yes» or «sí») with today's date
  («today»);
- that it does not touch the rows already declared («already declared» or «ya declarad»).
That a session really does it is left to the evals and the verification on the candidate.
Usage, from the repository root: python3 -I tests/acceptance/P111_claude_declares_the_steps.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (where the development skill is)
import re  # noqa: E402

SKILL = G.DEVELOPMENT / "SKILL.md"
GROUPS = (("declara cómo se trabaja en <proyecto>",), ("cómo se trabaja",), ("propos",),
          ("missing", "undeclared", "sin declarar", "faltan"), ("scope", "alcance"), ("design", "diseño"), ("prototyp",),
          ("plan",), ("configuration", "configuración", "configuracion.md"), ("whole", "in full", "enteras"),
          ("yes", "sí"), ("today",), ("already declared", "ya declarad"))


def says(p, group):
    low = p.lower()
    return any(re.search(r"(?<!\w)" + re.escape(w.lower()), low) for w in group)


def scenarios(rep):
    problems = []
    if not SKILL.is_file():
        raise flow.Montaje(f"{SKILL.relative_to(G.REPO)} is not there")
    paragraphs = re.split(r"\n\s*\n", SKILL.read_text(encoding="utf-8"))
    hits = [p for p in paragraphs if all(says(p, g) for g in GROUPS)]
    if len(hits) != 1:
        named = [p for p in paragraphs if says(p, GROUPS[0])]
        missing = [g for g in GROUPS if named and not says(named[0], g)]
        problems.append(f"the development skill has {len(hits)} paragraphs that say all of {[g[0] for g in GROUPS]}, not "
                        f"one" + (f"; the one that names the phrase lacks {[g[0] for g in missing]}" if named else
                                  "; none names «declara cómo se trabaja en <proyecto>»"))
    rep.escenario("Claude declara los pasos", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
