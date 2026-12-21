#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 15 (esencial): una sola skill, la carpeta igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

15. **(esencial) Una sola skill, la carpeta igual.** Dados `skills/development/SKILL.md` (con su `description`), `agents/verifier.md`, `agents/scenarios.md`, `templates/scenarios-brief.md` y `skills/session/no-folder.md`, cuando se leen, entonces una sección «Proyecto servido» en la skill nombra cada paso que usa `follow_up.py`, `drawings.py`, `audit.py`, `mirror.py`, `open.py`, `close.py`, `<root>` o las herramientas de dispositivo y dice qué hace en un proyecto servido, y cada agente tiene su rama de proyecto servido; nada de lo que hace sobre la carpeta cambia: las pruebas activas de P90, P97, P108, P109, P125 y P129 siguen pasando (regresión).

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: the closed list: the section «A served project» names, at least once each, `follow_up.py`, `drawings.py`,
`audit.py`, `mirror.py`, `open.py`, `close.py`, `<root>` and the device tools (the section is what each does in a served
project); the skill's frontmatter `description` names a served project; `agents/verifier.md` and `agents/scenarios.md`
each have a unit for a served project. The folder the same: the active tests of P90, P97, P108, P109, P125 and P129 still
pass, run with `run.py` (a regression: that part passes before the piece too).
Usage, from the repository root: python3 -I tests/acceptance/P135_one_skill_folder_same.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)

NAMES = (("follow_up.py", r"follow_up\.py"), ("drawings.py", r"drawings\.py"), ("audit.py", r"(?<![\w_])audit\.py"),
         ("mirror.py", r"mirror\.py"), ("open.py", r"(?<![\w_])open\.py"), ("close.py", r"(?<![\w_])close\.py"),
         ("<root>", r"<root>"), ("the device tools", r"device tools?|device_bash"))


def scenarios(rep):
    import re
    problems = []
    if not T.missing_section(problems):
        s = T.served()
        for name, pattern in NAMES:
            if not re.search(pattern, s, re.I):
                problems.append(f"the section «A served project» does not name {name} and what it does in a served project")
    if not re.search(r"served", re.sub(r"(?s)^.*?\bdescription:", "", T.frontmatter(T.read(T.SKILL)), count=1) if
                     "description:" in T.frontmatter(T.read(T.SKILL)) else "", re.I):
        problems.append("the description in the frontmatter of skills/development/SKILL.md does not name a served project")
    for name, f in (("agents/verifier.md", T.VERIFIER), ("agents/scenarios.md", T.SCENARIOS_AGENT)):
        if not T.some(T.read(f), r"served project|served by the|Decisionbits connector"):
            problems.append(f"{name} has no paragraph or bullet for a served project")
    T.regression(problems, "P90", "P97", "P108", "P109", "P125", "P129")
    rep.escenario("15 · Una sola skill, la carpeta igual (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
