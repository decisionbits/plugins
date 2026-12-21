#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 12: la auditoría de configuración espera a F5 de platform.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

12. **La auditoría de configuración espera a F5 de platform.** Dado un proyecto servido, cuando se pide «audita la configuración», entonces no corre `audit.py`: dice que la auditoría sobre el servidor llega con F5 de platform, da la fecha de la última que llevan las filas de la configuración, o «sin auditar», y dice que un cambio de la configuración se propone a mano con `save` (escenario 5).

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit says that «audita la configuración» does not run `audit.py` and that
the audit on the server comes with «F5 of platform»; one gives the date of the last audit the configuration's rows carry,
or «sin auditar»; one says a change of the configuration is proposed by hand with `save`.
Usage, from the repository root: python3 -I tests/acceptance/P135_audit_waits_for_f5.py (0 passes, 1 fails, 2 could not be set up).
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
        T.check(problems, s, "no unit says that «audita la configuración» does not run audit.py and that the audit on the "
                "server comes with F5 of platform", r"audit", r"audit\.py", T.NOT, r"\bF5\b")
        T.check(problems, s, "no unit says it gives the date of the last audit the configuration's rows carry, or «sin "
                "auditar»", r"\bdate\b", r"sin auditar", r"rows?|configuration")
        T.check(problems, s, "no unit says a change of the configuration is proposed by hand with save",
                r"configuration", r"by hand|manually", r"\bsave\b", r"propos")
        T.check_owner(problems, s, "F5")
    rep.escenario("12 · La auditoría de configuración espera a F5 de platform", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
