#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 11 (esencial): un hueco solo cubre si vale hoy.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

11. **(esencial) Un hueco solo cubre si vale hoy.** Dado un «no se pudo verificar · H2» en un proyecto servido, cuando la sesión decide si la pieza se une, entonces solo «vale hasta <fecha>» de `lookup(development=true)`, leído entero (escenario 3), lo cubre. «Vencido el…», «su «Vence» no es una fecha», «la configuración no está en el registro», «huecos: solo para quien tiene papel en el proyecto», o un H2 que no está en la lista completa (el kit lo dice como «no está en la configuración») lo hacen un fallo del momento, y la pieza no se une.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit says that a «no se pudo verificar · H2» is covered only by «vale hasta
<fecha>» of `lookup(development=true)`, read whole; and, within 600 characters, «Vencido», «Vence», «no está en el
registro», «solo para quien tiene papel» and «no está en la configuración» are named as a failure of the moment, with the
piece not merged.
Usage, from the repository root: python3 -I tests/acceptance/P135_gap_valid_today.py (0 passes, 1 fails, 2 could not be set up).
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
        T.check(problems, s, "no unit says that only «vale hasta <fecha>» of lookup(development=true), read whole, covers a "
                "«no se pudo verificar · H…»", r"no se pudo verificar|could not be verified", r"vale hasta",
                r"development\s*=\s*true", r"\bonly\b|solo", r"whole|entire|scenario 3|next")
        if not T.near(s, r"Vencido", r"Vence\b", r"no est[aá] en el registro", r"solo para quien tiene papel",
                      r"no est[aá] en la configuraci[oó]n", r"failure|fail|fallo", r"(not|never|n't)\s+(be\s+)?merge|no se une"):
            problems.append("the section does not say, together, that «Vencido el…», «su «Vence» no es una fecha», «la "
                            "configuración no está en el registro», «huecos: solo para quien tiene papel en el proyecto» "
                            "or an H not in the full list («no está en la configuración») make it a failure of the moment "
                            "and the piece is not merged")
    rep.escenario("11 · Un hueco solo cubre si vale hoy (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
