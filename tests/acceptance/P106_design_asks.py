#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 7: el diseño lo pregunta.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

7. El diseño lo pregunta. Dada la plantilla de diseño, entonces su lista de lo que aplica gana, después de «Un fallo en
   Prod», la línea «- Cómo se probará el producto: [el tipo de producto, dónde corre antes del sí, con qué cuentas y
   datos, o «no aplica» y por qué]». Dada la plantilla del `CLAUDE.md`, entonces sus filas «How it is reviewed» y «How it
   is tested» conservan su etiqueta (el seguimiento las busca por ella), la primera gana «; o la Review de Claude Ship,
   si la configuración lo dice» y la de la verificación dice que el verificador lee el resultado de las pruebas del mismo
   commit en vez de volver a correrlas.

How: both templates read as text.
- `templates/design.md`: the line right after the one that starts «- Un fallo en Prod» is exactly DESIGN_LINE.
- `templates/claude-md.md`: exactly one row starts «| How it is reviewed |» and it carries «; o la Review de Claude Ship,
  si la configuración lo dice»; one row starts «| How it is tested |». The verification's text: a line that speaks of the
  verification (it carries «verif», as in «verification», «verifier», «verificación» or «verificador») says «mismo
  commit» or «same commit» (the template is in English, the scenario in Spanish: either wording counts). That stable
  phrase is the only check of «lee el resultado … en vez de volver a correrlas».
Usage, from the repository root: python3 -I tests/acceptance/P106_design_asks.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates)

DESIGN_LINE = ("- Cómo se probará el producto: [el tipo de producto, dónde corre antes del sí, con qué cuentas y datos, "
               "o «no aplica» y por qué]")
REVIEWED, TESTED = "| How it is reviewed |", "| How it is tested |"
SHIP = "; o la Review de Claude Ship, si la configuración lo dice"
SAME_COMMIT = ("mismo commit", "same commit")


def scenarios(rep):
    problems = []
    design = T.read(T.DESIGN).split("\n")
    at = [n for n, l in enumerate(design) if l.startswith("- Un fallo en Prod")]
    if len(at) != 1:
        raise flow.Montaje(f"the design template has {len(at)} lines «- Un fallo en Prod», not one (it has it since 2.0.0)")
    nxt = design[at[0] + 1] if at[0] + 1 < len(design) else ""
    if nxt != DESIGN_LINE:
        problems.append(f"in the design template, after «- Un fallo en Prod» comes «{nxt[:160]}», not «{DESIGN_LINE}»")

    claude = T.read(T.CLAUDE_MD).split("\n")
    reviewed = [l for l in claude if l.strip().startswith(REVIEWED)]
    if len(reviewed) != 1:
        problems.append(f"the CLAUDE.md template has {len(reviewed)} rows «{REVIEWED}», not one")
    elif SHIP not in reviewed[0]:
        problems.append(f"the row «How it is reviewed» of the CLAUDE.md template does not carry «{SHIP}»")
    if not any(l.strip().startswith(TESTED) for l in claude):
        problems.append(f"the CLAUDE.md template has no row «{TESTED}»")
    if not any("verif" in l.lower() and any(s in l.lower() for s in SAME_COMMIT) for l in claude):
        problems.append("no line of the CLAUDE.md template about the verification says «mismo commit» (or «same "
                        "commit»): the verifier reading the result of the tests of the same commit instead of running them again")
    rep.escenario("El diseño lo pregunta", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
