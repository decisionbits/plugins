#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 4: quién escribe y quién construye.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

4. **Quién escribe y quién construye.** Dado un proyecto servido, cuando el kit decide quién escribe o conecta un repositorio con escritura, entonces escribe quien tiene en `open_session` el papel `responsible` o `collaborator`; quién construye, acepta o audita se toma comparando el nombre que el servidor da de la persona con «Construye», «Acepta» y «Audita», y si no casa se pregunta una vez. Quien solo lee (`reader`) no escribe: lo que cambiaría se prepara en la conversación para quien construye. Un `member` sin papel no lee la configuración ni `taller/`: el kit lo dice y no sigue.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit says who writes: the role `responsible` or `collaborator` of
`open_session`; one says who builds, accepts or audits by comparing the name the server gives with «Construye»,
«Acepta» and «Audita», asking once if it does not match; one says a `reader` does not write and what would change is
prepared in the conversation for whoever builds; one says a `member` without a role does not read the configuration nor
`taller/`, and the kit says so and stops.
Usage, from the repository root: python3 -I tests/acceptance/P135_who_writes.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)

def scenarios(rep):
    problems = []
    if not T.missing_section(problems):
        s = T.served()
        T.check(problems, s, "no unit says that whoever has the role responsible or collaborator in open_session writes",
                r"open_session", r"responsible", r"collaborator", r"\bwrit")
        T.check(problems, s, "no unit says that who builds, accepts or audits is taken by comparing the server's name of "
                "the person with «Construye», «Acepta» and «Audita», asking once when it does not match",
                r"Construye", r"Acepta", r"Audita", r"\bname", r"\bonce\b", r"ask")
        T.check(problems, s, "no unit says that a reader does not write and what would change is prepared in the "
                "conversation for whoever builds", r"\breader\b", T.NOT, r"\bwrit", r"conversation", r"build")
        T.check(problems, s, "no unit says that a member without a role does not read the configuration nor taller/, and "
                "the kit says so and stops", r"\bmember\b", r"configuration", r"taller", T.NOT,
                r"stop|does not go on|doesn't go on|not go on")
    rep.escenario("4 · Quién escribe y quién construye", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
