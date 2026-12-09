#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 8 (esencial): una sola línea de resultado.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

8. Una sola línea de resultado (esencial). Dado el informe, entonces termina con una sola línea, que la sesión copia
   al pull request (el verificador no escribe): `Verificación: verificada · <commit>`, `Verificación: no pasa ·
   <escenarios>` o `Verificación: no se pudo verificar · <motivo>`, con los siete primeros caracteres del commit
   verificado. Con «no pasa» o con un fallo del momento (el entorno caído, la CI sin respaldar), el informe dice arriba
   que no se une. Un hueco del proyecto se cita por su identificador de «Huecos aceptados» (`no se pudo verificar ·
   H2`).

How (the brief: the line's format and «the session copies it» are text; P109 parses the format): the text of
plugins/decisionbits-local/agents/verifier.md and of the section «## The verification» of the development skill (how
they are read: P108_recipe_by_product_type.py). Key phrases, case-insensitive, each on one line:
- verifier.md has the three forms «Verificación: verificada · », «Verificación: no pasa · » and «Verificación: no se
  pudo verificar · »;
- a line with «seven»/«7»/«siete» and «character»/«caracter»;
- a line with «end»/«termina»/«last» and «one line»/«single line»/«una sola línea»;
- a line with «not merged»/«no se une»/«not be merged» and «top»/«arriba»;
- «Huecos aceptados»;
- a line that says the verifier does not write in the pull request («do not»/«does not»/«never»/«no» … «write»/
  «post»/«escribe» … «pull request»);
- the skill's section has «Verificación:» and a line with «cop…» (copies the line) and «pull request».
Usage, from the repository root: python3 -I tests/acceptance/P108_one_result_line.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_recipe_by_product_type as T  # noqa: E402  (how the texts are read)

FORMS = ("Verificación: verificada · ", "Verificación: no pasa · ", "Verificación: no se pudo verificar · ")


def scenarios(rep):
    problems = []
    v, s = T.verifier(), T.section()
    for f in FORMS:
        if f not in v:
            problems.append(f"{T.V} does not have the form «{f}…»")
    T.need(problems, T.V, v, "the first seven characters of the commit", r"\b(seven|7|siete)\b", r"character|caracter")
    T.need(problems, T.V, v, "that the report ends with one line", r"\bend|termina|\blast\b",
           r"one line|single line|una sola l[ií]nea")
    T.need(problems, T.V, v, "at the top that it is not merged", r"not merged|not be merged|no se une", r"\btop\b|arriba")
    T.need(problems, T.V, v, "«Huecos aceptados»", r"Huecos aceptados")
    T.need(problems, T.V, v, "that the verifier does not write in the pull request",
           r"\b(do not|does not|don't|never|no)\b.{0,40}\b(write|post|escribe)\b.{0,60}pull request")
    if not s:
        problems.append(f"the development skill has no section «{T.SECTION}»")
    T.need(problems, T.S, s, "«Verificación:»", r"Verificaci[oó]n:")
    T.need(problems, T.S, s, "that the session copies the line to the pull request", r"\bcop(y|ies|ia)\b", r"pull request")
    rep.escenario("Una sola línea de resultado (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
