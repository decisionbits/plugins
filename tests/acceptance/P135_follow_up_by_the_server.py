#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 7: el seguimiento lo escribe el servidor.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

7. **El seguimiento lo escribe el servidor.** Dado un proyecto servido, cuando se pide «seguimiento», entonces no corre `follow_up.py --save`:
   - da la entrada más nueva del seguimiento, leída con `lookup(project, deliverable=<la ruta «Seguimiento» que da development=true>)`, con su fecha y sin darla como el estado de hoy si es de otro día;
   - un seguimiento que no está en el registro se dice como tal (el servidor no escribe uno hasta que una persona lo crea);
   - un repositorio de «Repositorios» sin `.github/workflows/seguimiento.yml`, visto clonándolo en lectura, se dice, y se propone añadirlo en el siguiente pull request de kit, con las dos variables del repositorio (`DECISIONBITS_ORGANIZACION`, `DECISIONBITS_PROYECTO`) que pone una persona, no el pull request;
   - una pregunta de estado («¿cómo va el desarrollo?») se responde igual, o clonando el repositorio para leer, como hoy.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit each: «seguimiento» does not run `follow_up.py --save`; the newest entry
read with `lookup(project, deliverable=<the path «Seguimiento» that development=true gives>)`, with its date, and not
given as today's state if it is from another day; a follow-up not in the record is said as such; a repository of
«Repositorios» without `.github/workflows/seguimiento.yml`, seen by cloning it to read, is said and adding it is proposed
in the next kit pull request, with `DECISIONBITS_ORGANIZACION` and `DECISIONBITS_PROYECTO` set by a person, not the pull
request; a status question is answered the same, or by cloning the repository to read, as today.
Usage, from the repository root: python3 -I tests/acceptance/P135_follow_up_by_the_server.py (0 passes, 1 fails, 2 could not be set up).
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
        T.check(problems, s, "no unit says that «seguimiento» in a served project does not run follow_up.py --save",
                r"follow_up\.py\s+--save", T.NOT)
        T.check(problems, s, "no unit says the newest entry of the follow-up is read with lookup(project, deliverable=…) "
                "at the path «Seguimiento» that development=true gives, with its date, and not as today's state if it is "
                "from another day", r"lookup", r"deliverable", r"Seguimiento", r"development\s*=\s*true",
                r"newest|latest|last|most recent", r"\bdate\b", r"today|another day|other day")
        T.check(problems, s, "no unit says that a follow-up not in the record is said as such",
                r"follow[- ]up|seguimiento", r"not in the record|isn't in the record|not on the record")
        T.check(problems, s, "no unit says that a repository without .github/workflows/seguimiento.yml, seen by cloning it "
                "to read, is said, and adding it is proposed in the next kit pull request with the two variables a person "
                "sets", r"seguimiento\.yml", r"clon", r"propos", r"\bkit\b", r"DECISIONBITS_ORGANIZACION",
                r"DECISIONBITS_PROYECTO", r"person")
        T.check(problems, s, "no unit says that a status question («¿cómo va el desarrollo?») is answered the same, or by "
                "cloning the repository to read, as today", r"c[oó]mo va|status question|question", r"clon", r"as today")
    rep.escenario("7 · El seguimiento lo escribe el servidor", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
