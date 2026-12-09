#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 2 (esencial): los ocho pasos, con lo que pone el kit.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

2. Los ocho pasos, con lo que pone el kit (esencial). Dada la sección «Cómo se trabaja», entonces su tabla tiene la
   cabecera `| # | Paso | Responde | Fuerza | Cómo se hace | Estado |` y una fila por paso, con estos textos del kit
   (the eight rows below, in STEPS). «Responde» nombra roles de la sección «Desarrollo», nunca personas: el tablero los
   cambia por nombres (P110). La primera celda es el número del paso, nunca «R…» ni «PL…», y la auditoría y el tablero
   no la leen como una de sus filas.

How: the configuration template read as text; its «## Cómo se trabaja» section's first table has exactly that header and
exactly eight rows, each with six cells, whose first four are, byte for byte, the approved ones. That the audit and the
board do not read these rows as theirs is checked by P106_filled_configuration_same.py (scenario 9), with the section
filled in.
Usage, from the repository root: python3 -I tests/acceptance/P106_eight_steps.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates and how a section is read)

HEADER = "| # | Paso | Responde | Fuerza | Cómo se hace | Estado |"
STEPS = [
    ("1", "Contexto y alcance", "Acepta", "Guía"),
    ("2", "Diseño aprobado, con cómo se probará", "Acepta", "Guía"),
    ("3", "Plan por fases y piezas", "Construye; aprueba Acepta", "Guía; la auditoría comprueba la puesta en marcha"),
    ("4", "Construcción con pruebas automáticas", "Construye", "Bloquea: el check obligatorio «pruebas de aceptación»"),
    ("5", "Verificación independiente", "Un revisor y un modelo que no construyó",
     "Bloquea que la línea de revisión («Review:» o «Revisión:») esté; guía el resto"),
    ("6", "Aprobación y liberación", "Acepta; despliega Administra",
     "Bloquea con dos o más personas; con una, descansa en su acto"),
    ("7", "Operación, monitoreo y mantenimiento", "La organización", "La declara la organización"),
    ("8", "Validación", "Acepta", "La declara la organización; el kit pide la nota en el pull request"),
]
TITLE = "Cómo se trabaja"


def rows(problems):
    """The body rows of «Cómo se trabaja» as lists of cells, or None with the reason in problems."""
    sec = T.section(T.read(T.CONFIGURATION), TITLE)
    if sec is None:
        problems.append(f"the configuration template has no section «## {TITLE}»")
        return None
    head, body = T.table(sec)
    if head is None:
        problems.append(f"the section «{TITLE}» has no table")
        return None
    if head != HEADER:
        problems.append(f"the table of «{TITLE}» has the header «{head}», not «{HEADER}»")
    return [T.cells(r) for r in body]


def scenarios(rep):
    problems = []
    got = rows(problems)
    if got is not None:
        if len(got) != len(STEPS):
            problems.append(f"the table of «{TITLE}» has {len(got)} rows, not {len(STEPS)}")
        for want, c in zip(STEPS, got):
            if len(c) != 6:
                problems.append(f"the row of step {want[0]} has {len(c)} cells, not 6: {' | '.join(c)[:160]}")
            if tuple(c[:4]) != want:
                problems.append(f"the row of step {want[0]} says «{' | '.join(c[:4])}», not «{' | '.join(want)}»")
    rep.escenario("Los ocho pasos, con lo que pone el kit (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
