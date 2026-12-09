#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 7 (solo texto): segunda pasada tras desplegar.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

7. Segunda pasada tras desplegar (solo texto). Dada la fila «Al unir» que dice que desplegar es un paso aparte,
   entonces el encargo pide una segunda pasada sobre el entorno de prueba después de desplegar, dice que su informe va
   en un comentario del pull request ya unido y que, si falla, se propone la reversión. La segunda pasada no cambia la
   línea del pull request.

How: the brief is the session's, so the section «## The verification» of the development skill (how it is read:
P108_recipe_by_product_type.py). Key phrases, case-insensitive, English or Spanish, each on one line:
- a line with «Al unir» and «deploy»/«despleg»;
- a line with «second pass»/«segunda pasada» and «test environment»/«entorno de prueba»;
- a line with «comment»/«comentario» and «merged»/«unido»;
- a line with «revert»/«reversión»;
- a line with «second pass»/«segunda pasada» and «does not change»/«doesn't change»/«never changes»/«no cambia» and
  «line»/«línea»/«Verificación:».
Usage, from the repository root: python3 -I tests/acceptance/P108_second_pass_after_deploying.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_recipe_by_product_type as T  # noqa: E402  (how the texts are read)

PASS = r"second pass|segunda pasada"


def scenarios(rep):
    problems = []
    s = T.section()
    if not s:
        problems.append(f"the development skill has no section «{T.SECTION}»")
    T.need(problems, T.S, s, "«Al unir» saying deploying is a step apart", r"Al unir", r"deploy|despleg")
    T.need(problems, T.S, s, "a second pass on the test environment", PASS, r"test environment|entorno de prueba")
    T.need(problems, T.S, s, "that its report goes in a comment of the merged pull request", r"comment|comentario",
           r"merged|unido")
    T.need(problems, T.S, s, "that if it fails the revert is proposed", r"revert|reversi[oó]n")
    T.need(problems, T.S, s, "that the second pass does not change the pull request's line", PASS,
           r"does not change|doesn't change|never changes|no cambia", r"\bline\b|l[ií]nea|Verificaci[oó]n:")
    rep.escenario("Segunda pasada tras desplegar (solo texto)", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
