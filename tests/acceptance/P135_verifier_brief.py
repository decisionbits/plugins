#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 10 (esencial): el encargo del verificador.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

10. **(esencial) El encargo del verificador.** Dado un proyecto servido, cuando la sesión lanza el `verificador`, entonces el encargo lleva copiados:
    - las filas «Dónde corre», «Tipo de producto», «Cuentas de prueba» y «Datos de prueba» de la configuración leída por `lookup`;
    - las esenciales de las otras piezas, que la sesión saca con el escenario 9 del `SUMMARY.md` de la rama por defecto de cada repositorio de «Repositorios»;
    - si la pieza cita un hueco, su vigencia como la dio `lookup(development=true)` el mismo día del lanzamiento (de otro día, se pide de nuevo).
    El verificador no corre `follow_up.py` ni llama al conector en un proyecto servido: usa lo que trae el encargo, y `collect_github.py --verificacion` como hoy. En una carpeta, `--essentials` y `--hueco` siguen como hoy.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: in the section «A served project» (or `agents/verifier.md`), one unit says the verifier's brief carries copied the
rows «Dónde corre», «Tipo de producto», «Cuentas de prueba» and «Datos de prueba» read with `lookup`; one says it carries
the other pieces' essentials, taken with scenario 9 (`--resumen`) from the `SUMMARY.md` of the default branch of each
repository of «Repositorios»; one says a cited gap carries its validity as `lookup(development=true)` gave it the same day,
asked again if from another day. `agents/verifier.md` has a unit for a served project that does not run `follow_up.py`
nor call the connector and uses `collect_github.py --verificacion` as today, and one where in a folder `--essentials` and
`--hueco` stay as today.
Usage, from the repository root: python3 -I tests/acceptance/P135_verifier_brief.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)

def scenarios(rep):
    problems = []
    v = T.read(T.VERIFIER)
    if not v:
        problems.append("agents/verifier.md is not there")
    if not T.missing_section(problems):
        both = T.served() + "\n\n" + v
        T.check(problems, both, "no unit says that the verifier's brief carries copied the rows «Dónde corre», «Tipo de "
                "producto», «Cuentas de prueba» and «Datos de prueba» of the configuration read with lookup",
                r"Dónde corre", r"Tipo de producto", r"Cuentas de prueba", r"Datos de prueba", r"lookup")
        T.check(problems, both, "no unit says that the brief carries the other pieces' essentials, taken with --resumen "
                "(scenario 9) from the SUMMARY.md of each repository's default branch",
                r"essential|esencial", r"SUMMARY\.md", r"default branch", r"--resumen|scenario 9")
        T.check(problems, both, "no unit says that a cited gap carries its validity as lookup(development=true) gave it the "
                "same day, asked again if from another day", r"\bgap|hueco", r"development\s*=\s*true",
                r"same day", r"again|anew|another day|other day")
    T.check(problems, v, "agents/verifier.md has no unit saying that in a served project it does not run follow_up.py nor "
            "call the connector, and uses collect_github.py --verificacion as today",
            r"served", r"follow_up\.py", r"connector", T.NOT, r"collect_github\.py\s+--verificacion")
    T.check(problems, v, "agents/verifier.md has no unit saying that in a folder --essentials and --hueco stay as today",
            r"folder", r"--essentials", r"--hueco")
    rep.escenario("10 · El encargo del verificador (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P135", scenarios)
