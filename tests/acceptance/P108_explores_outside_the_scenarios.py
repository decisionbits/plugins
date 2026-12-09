#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 6 (solo texto): explora fuera de los escenarios.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

6. Explora fuera de los escenarios (solo texto). Dado el informe del verificador, entonces tiene tres partes: lo que
   probó (cada escenario y cada esencial de fases anteriores, con su evidencia), lo que probó fuera de los escenarios,
   y lo que no probó y por qué; empieza por la salida entera de `--verificacion`, que corre el propio verificador. Dice
   de qué commit se levantó la candidata, y es el de `--verificacion`; si no coincide, no se pudo verificar. Con
   `respalda`, no vuelve a correr las pruebas de aceptación; sin él, tampoco las corre para suplirlo: el resultado es
   «no se pudo verificar · la CI no respalda: <qué falta>».

How: the text of plugins/decisionbits-local/agents/verifier.md (how it is read: P108_recipe_by_product_type.py). Key
phrases, case-insensitive, English or Spanish, each on one line:
- «--verificacion» and «collect_github.py»;
- the three parts: «what it tested»/«what you tested»/«lo que probó»; «outside the scenarios»/«fuera de los
  escenarios»; «did not test»/«didn't test»/«no probó», on a line with «why»/«por qué»;
- «whole output»/«entire output»/«full output»/«salida entera»;
- a line with «commit» and «candidate»/«candidata»; a line with «commit» and «no se pudo verificar» (when they differ);
- a line that says not to run the acceptance tests again («not»/«never»/«no» … «run»/«re-run»/«correr» … «acceptance
  tests»/«pruebas de aceptación»), and «respalda»;
- «no se pudo verificar · la CI no respalda: »;
- and the instruction of today, «Run the acceptance tests of every active piece», is no longer there.
Usage, from the repository root: python3 -I tests/acceptance/P108_explores_outside_the_scenarios.py (0 passes, 1
fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_recipe_by_product_type as T  # noqa: E402  (how the texts are read)

OLD = "Run the acceptance tests of every active piece"


def scenarios(rep):
    problems = []
    v = T.verifier()
    T.need(problems, T.V, v, "that it runs `--verificacion` itself", r"--verificacion", r"collect_github\.py")
    T.need(problems, T.V, v, "the part of what it tested", r"what (it|you) tested|lo que prob[oó]")
    T.need(problems, T.V, v, "the part of what it tested outside the scenarios", r"outside (of )?the scenarios|fuera de los escenarios")
    T.need(problems, T.V, v, "the part of what it did not test and why", r"did not test|didn't test|no prob[oó]",
           r"\bwhy\b|por qu[eé]")
    T.need(problems, T.V, v, "that the report starts with the whole output", r"(whole|entire|full) output|salida entera")
    T.need(problems, T.V, v, "the commit the candidate was raised from", r"\bcommit\b", r"candidate|candidata")
    T.need(problems, T.V, v, "that a different commit is «no se pudo verificar»", r"\bcommit\b", r"no se pudo verificar")
    T.need(problems, T.V, v, "that it does not run the acceptance tests again",
           r"\b(not|never|no|don't)\b.{0,60}\b(re-?run|run|correr|corre)\b.{0,60}(acceptance tests|pruebas de aceptaci[oó]n)")
    T.need(problems, T.V, v, "«respalda»", r"respalda")
    T.need(problems, T.V, v, "the result «no se pudo verificar · la CI no respalda: <qué falta>»",
           r"no se pudo verificar · la CI no respalda: ")
    if OLD in v:
        problems.append(f"{T.V} still says «{OLD}»")
    rep.escenario("Explora fuera de los escenarios (solo texto)", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
