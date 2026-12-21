#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 2 (esencial): la sesión no se pierde sin carpeta.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

2. **(esencial) La sesión no se pierde sin carpeta.** Dado un proyecto servido, cuando se abre la sesión para trabajo del kit, entonces la skill `session` no pasa por `no-folder.md` ni dice «Memoria no conectada»: abre con `open_session(project)` del conector, y el cierre va por `close_session` del conector; el seguimiento que hoy corre el cierre (P100, P119) no corre, porque lo escribe el servidor (escenario 7).

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: `skills/session/no-folder.md` has one unit that names the Decisionbits connector, `open_session(project)` and
`close_session` for a project that connector opens (a served project), and one unit that says «Memoria no conectada»
is not said for it; the section «A served project» of the development skill has one unit that says the follow-up the
close runs today (P100, P119) does not run, because the server writes it.
Usage, from the repository root: python3 -I tests/acceptance/P135_session_without_folder.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)

def scenarios(rep):
    problems = []
    nf = T.read(T.NO_FOLDER)
    if not nf:
        problems.append("skills/session/no-folder.md is not there")
    T.check(problems, nf, "no unit of skills/session/no-folder.md says that a project the Decisionbits connector opens "
            "is opened with open_session(project) and closed with close_session",
            r"Decisionbits", r"connector", r"open_session\(\s*project\s*\)", r"close_session")
    T.check(problems, nf, "no unit of skills/session/no-folder.md says that «Memoria no conectada» is not said for a "
            "project the connector opens", r"Memoria no conectada", T.NOT, r"connector|served")
    if not T.missing_section(problems):
        T.check(problems, T.served(), "no unit of «A served project» says that the follow-up the close runs today does "
                "not run, because the server writes it", r"follow[- ]up", r"\bclos", T.NOT, r"server")
    rep.escenario("2 · La sesión no se pierde sin carpeta (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
