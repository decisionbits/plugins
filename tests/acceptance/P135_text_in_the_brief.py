#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 8: los escenarios y las revisiones, con el texto en el encargo.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

8. **Los escenarios y las revisiones, con el texto en el encargo.** Dado un proyecto servido, cuando el kit propone los escenarios de una pieza, entonces siguen yendo al revisor de consulta (Fable 5.2) antes de enseñarlos, con sus líneas «Diseño:» y «Revisión:», y la propuesta se guarda como nota de `taller/` (escenario 5) (regresión de P90 y P125). El encargo de ese revisor, el del agente `escenarios` (campo 5, «Materiales») y los de la skill `review` llevan copiado el texto que necesitan, leído por `lookup`, nunca una ruta de carpeta; ningún subagente llama al conector. Si falta, el subagente para y lo dice, como hoy.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit says the scenarios still go to the consultation reviewer (Fable 5.2)
before they are shown, with their lines «Diseño:» and «Revisión:», and the proposal is saved as a note of `taller/`;
one says the briefs (the reviewer's, the `escenarios` agent's field 5 and the `review` skill's) carry the text they need
copied, read with `lookup`, never a folder path; one says no subagent calls the connector. `agents/scenarios.md` has a
unit for a served project with the text copied in the brief and stopping when it is missing; field 5 of
`templates/scenarios-brief.md` says that in a served project the materials are copied text, never a folder path. The
regression of P90 and P125: their active tests still pass, run with `run.py`.
Usage, from the repository root: python3 -I tests/acceptance/P135_text_in_the_brief.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)

def field5(text):
    """Field 5 of the scenarios brief: from a heading or line that starts with 5 to the next field (6)."""
    import re
    m = re.search(r"^(#+\s*5\b|5\.|\*\*5).*?(?=^(#+\s*6\b|6\.|\*\*6)|\Z)", text or "", re.M | re.S)
    return m.group(0) if m else ""


def scenarios(rep):
    problems = []
    if not T.missing_section(problems):
        s = T.served()
        T.check(problems, s, "no unit says that the scenarios still go to the consultation reviewer (Fable 5.2) before "
                "they are shown, with «Diseño:» and «Revisión:», and the proposal is saved as a note of taller/",
                r"Fable|consultation", r"before", r"Diseño:", r"Revisión:", r"taller")
        T.check(problems, s, "no unit says that the briefs (the reviewer's, the escenarios agent's field 5 and the review "
                "skill's) carry their text copied, read with lookup, never a folder path",
                r"brief", r"cop(y|ied|ies)", r"lookup", r"review", r"never|not|no\b", r"path")
        T.check(problems, s, "no unit says that no subagent calls the connector", r"subagent", r"connector",
                r"no subagent|never|not|n't")
    sa = T.read(T.SCENARIOS_AGENT)
    T.check(problems, sa, "agents/scenarios.md has no unit for a served project with the text copied in the brief and "
            "stopping when it is missing", r"served", r"cop(y|ied|ies)", r"stop")
    f5 = field5(T.read(T.BRIEF))
    if not f5:
        problems.append("templates/scenarios-brief.md has no field 5 that can be found")
    T.check(problems, f5, "field 5 of templates/scenarios-brief.md does not say that in a served project the materials are "
            "copied text, never a folder path", r"served", r"cop(y|ied|ies)", r"\btext", r"never|not|no\b", r"path")
    T.regression(problems, "P90", "P125")
    rep.escenario("8 · Los escenarios y las revisiones, con el texto en el encargo", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
