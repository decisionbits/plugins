#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 5 (esencial): guardar por el conector.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

5. **(esencial) Guardar por el conector.** Dado un proyecto servido, cuando el kit guarda un documento (la propuesta de escenarios o un encargo en `taller/`, `arquitectura.md`, la configuración, también la de «Declara cómo se trabaja», que es una sola escritura), entonces usa `save` en dos pasos: la vista previa se enseña tal como quedará y se escribe con el sí, con su `preview_digest`. En concreto:
   - un borrador se reescribe con `save`;
   - un documento vigente lo reescribe con `save` solo quien responde del proyecto o del área, y sigue vigente; cualquier otro guarda el cambio como nota de `taller/` con `tie` al nombre del documento;
   - una nota nueva de `taller/` lleva siempre `tie` (la pieza, la decisión o el documento al que sirve);
   - publicar un borrador va con `record` (`document publish`, P53 de platform), solo de quien responde, y su sí; una decisión, con `record` (`decision take`) y su sí;
   - `allow_shrink` solo con el sí a una reescritura que quita más de la mitad;
   - si `save` o `record` lo niegan, dice por qué y no lo guarda en otro sitio (ni una carpeta, ni «Claude outputs», ni los archivos del proyecto de Claude).

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project», one unit each: `save` in two steps, the preview shown as it will be and written
with the yes and its `preview_digest`; a draft rewritten with `save`; a document in force rewritten with `save` only by
whoever answers for the project or the area, and it stays in force, anyone else saving a note of `taller/` with `tie` to
the document's name; a new note of `taller/` always with `tie`; publishing a draft with `record` (`document publish`,
«P53 of platform») only by whoever answers, and its yes, and a decision with `record` (`decision take`) and its yes;
`allow_shrink` only with the yes to a rewrite that removes more than half; a `save` or `record` refused is said, with its
reason, and kept nowhere else (no folder, no «Claude outputs», no files of Claude's project).
Usage, from the repository root: python3 -I tests/acceptance/P135_saves_through_the_connector.py (0 passes, 1 fails, 2 could not be set up).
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
        T.check(problems, s, "no unit says save in two steps: the preview shown as it will be, written with the yes and "
                "its preview_digest", r"\bsave\b", r"preview", r"\byes\b", r"preview_digest")
        T.check(problems, s, "no unit says a draft is rewritten with save", r"\bdraft|borrador", r"\bsave\b", r"rewrit")
        T.check(problems, s, "no unit says a document in force is rewritten with save only by whoever answers for the "
                "project or the area, and stays in force", r"in force|vigente", r"\bsave\b", r"\bonly\b",
                r"answers? for|responsible|responds", r"area", r"stays|remains|still")
        T.check(problems, s, "no unit says anyone else saves the change as a note of taller/ tied to the document's name",
                r"in force|vigente|anyone else|everyone else|any other", r"taller", r"\btie\b")
        T.check(problems, s, "no unit says a new note of taller/ always carries tie (the piece, the decision or the "
                "document it serves)", r"taller", r"\bnote", r"always", r"\btie\b")
        T.check(problems, s, "no unit says publishing a draft goes with record (document publish), only by whoever answers, "
                "with its yes", r"\brecord\b", r"document publish", r"draft|borrador", r"\byes\b", r"only")
        T.check(problems, s, "no unit says a decision goes with record (decision take) and its yes",
                r"\brecord\b", r"decision take", r"\byes\b")
        T.check(problems, s, "no unit says allow_shrink only with the yes to a rewrite that removes more than half",
                r"allow_shrink", r"\bonly\b", r"\byes\b", r"half")
        T.check(problems, s, "no unit says that a save or record refused is said, with why, and not kept anywhere else "
                "(no folder, «Claude outputs» or Claude's project files)",
                r"refus|den(y|ies|ied)", r"\bsave\b", r"\brecord\b", r"\bwhy\b|reason", r"elsewhere|anywhere else|another place|other place",
                r"Claude outputs", r"folder", r"project files|project's files")
        T.check_owner(problems, s, "P53")
    rep.escenario("5 · Guardar por el conector (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
