#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 3 (esencial): lo que hoy pide a la carpeta, al servidor.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

3. **(esencial) Lo que hoy pide a la carpeta, al servidor.** Dado un proyecto servido, cuando el kit necesita la sección, los repositorios, el diseño, el plan, la configuración o la arquitectura, entonces pide la sección, los repositorios, las rutas, los avisos y los huecos con `lookup(project, development=true)` y el texto de cada documento con `lookup(project, deliverable=<nombre>)`; una respuesta partida (P52 y P70-13 de platform) se sigue con su `next` hasta el final antes de concluir nada de ella. No corre `follow_up.py`, `open.py`, `mirror.py` ni `close.py`, ni usa herramientas de dispositivo para eso. Si `lookup(development=true)` dice que no es un proyecto de desarrollo, va al escenario 14.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit names `lookup` with `development=true` and the section or the
repositories; one names `lookup` with `deliverable=`; one says a split answer is followed by its `next` to the end before
concluding; one names `follow_up.py`, `open.py`, `mirror.py` and `close.py` as not run; one says the device tools are not
used; one sends a project that is not a development one to scenario 14 (or shows the section in the conversation); and
every P52 or P70 it names carries its owner («P52 of platform», «P70 of platform»).
Usage, from the repository root: python3 -I tests/acceptance/P135_asks_the_server.py (0 passes, 1 fails, 2 could not be set up).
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
        T.check(problems, s, "no unit asks the section and the repositories with lookup(project, development=true)",
                r"lookup", r"development\s*=\s*true", r"section|repositor", r"path|warning|gap")
        T.check(problems, s, "no unit asks each document's text with lookup(project, deliverable=<name>)",
                r"lookup", r"deliverable\s*=")
        T.check(problems, s, "no unit says that a split answer is followed by its `next` to the end before concluding "
                "anything from it", r"\bnext\b", r"split|parts|in pieces|cut", r"\bend\b|whole|last", r"conclud|before")
        T.check(problems, s, "no unit says that in a served project follow_up.py, open.py, mirror.py and close.py are not run",
                r"follow_up\.py", r"open\.py", r"mirror\.py", r"close\.py", T.NOT)
        T.check(problems, s, "no unit says that the device tools are not used for that in a served project",
                r"device", T.NOT)
        T.check(problems, s, "no unit says that a lookup(development=true) that answers «not a development project» goes "
                "to what scenario 14 says", r"not a development|not_development|isn't a development",
                r"scenario 14|conversation|section «?Desarrollo»?")
        T.check_owner(problems, s, "P70")
        T.check_owner(problems, s, "P52")
    rep.escenario("3 · Lo que hoy pide a la carpeta, al servidor (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
