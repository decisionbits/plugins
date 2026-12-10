#!/usr/bin/env python3
"""P125 · El modelo de consulta revisa cada propuesta de escenarios · scenarios 17 to 20.

From decisionbits-product/plugin#2026-12-09-7. Scenarios reviewed by Fable 5.2 («aprobar con cambios», its changes
included) and approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Si», in the thread), for version 2.3.6 (F22), in
decisionbits-product/plugin/taller/escenarios-F22.md:

17. Cada propuesta pasa por el modelo de consulta (esencial). La skill `development` («A piece's scenarios») dice que
    cada propuesta se revisa, antes de mostrarla para aprobar, con el modelo de consulta (el último Fable; el último
    Opus si Fable construyó) y la lente de errores: ¿se puede construir y probar cada escenario? Su veredicto va en la
    propuesta, en una línea «Revisión:», con lo que objetó y cómo se resolvió; ese es el revisor que la skill ya nombra.
    La plantilla del encargo de escenarios, campo 1, copia esa línea: el subagente no se lanza sin ella.
18. La pieza muy básica lo dice. La skill `development` dice que la propuesta de una pieza muy básica (solo texto o
    documentación, sin datos, contrato, permisos ni script que cambie el comportamiento) lleva en «Revisión:» que no
    pasó por el modelo de consulta y por qué; quien acepta la ve antes de aprobar y puede pedirla, y entonces corre
    antes del sí.
19. Sin el modelo, se dice. Si el modelo de consulta no está, la revisión corre en el más capaz disponible que no
    construyó y «Revisión:» dice cuál; si no hay ninguno, lo dice y quien acepta decide. La sección «Models» de la
    skill lo dice igual: para la revisión de escenarios deja de valer «solo la consulta se puede saltar».
20. El proyecto que no puede pagarla. Lo declara en «Huecos aceptados» de `entregables/configuracion.md`, con quién lo
    aceptó y cuándo vence; «Revisión:» cita el hueco, y vencido, la revisión vuelve.

How (the text of the skill and the template, since what Claude does with it is not run here): paragraphs of
`skills/development/SKILL.md` and field 1 of `skills/development/templates/scenarios-brief.md`.
Usage, from the repository root: python3 -I tests/acceptance/P125_consultation_reviews_scenarios.py (0 passes, 1 fails).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
DEV = REPO / "plugins/decisionbits-local/skills/development"


def read(p):
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text or "") if p.strip()]


def some(text, *checks):
    """Whether one paragraph of the text matches every pattern (case ignored)."""
    return any(all(re.search(c, p, re.I) for c in checks) for p in paragraphs(text))


def scenarios(inf):
    skill = read(DEV / "SKILL.md")
    scen = section(skill, "A piece's scenarios")
    models = section(skill, "Models")
    brief = read(DEV / "templates/scenarios-brief.md")
    field1 = re.search(r"^## 1\..*?(?=^## 2\.|\Z)", brief, re.M | re.S)
    field1 = field1.group(0) if field1 else ""

    p17 = []
    if not some(scen, r"consultation model", r"latest Fable", r"latest Opus if Fable built", r"errors lens",
                r"built and tested", r"before .*shown", r"«Revisión:»", r"object"):
        p17.append("no paragraph of «A piece's scenarios» says that every proposal goes to the consultation model (the "
                   "latest Fable; the latest Opus if Fable built) with the errors lens, before it is shown, and that its "
                   "verdict goes in a line «Revisión:» with what it objected")
    if "«Revisión:»" not in field1 or not re.search(r"not launched without", field1):
        p17.append("field 1 of templates/scenarios-brief.md does not copy the line «Revisión:» nor say the subagent is "
                   "not launched without it")
    inf.escenario("Cada propuesta pasa por el modelo de consulta (esencial)", p17)

    p18 = []
    if not some(scen, r"very basic", r"documentation", r"permissions", r"«Revisión:»", r"why", r"ask for", r"before the yes"):
        p18.append("no paragraph of «A piece's scenarios» says that a very basic piece's proposal says in «Revisión:» "
                   "that it skipped the consultation model and why, and that whoever accepts can ask for it before the yes")
    inf.escenario("La pieza muy básica lo dice", p18)

    p19 = []
    if not some(scen + "\n\n" + models, r"not available", r"most capable", r"did not build", r"«Revisión:»", r"decides"):
        p19.append("the skill does not say that without the consultation model the scenarios' review runs on the most "
                   "capable available that did not build, said in «Revisión:», and that without any whoever accepts decides")
    if not some(models, r"scenarios' review", r"cannot be skipped|is not skipped|never skipped"):
        p19.append("«Models» does not say that the scenarios' review cannot be skipped like the consultation")
    inf.escenario("Sin el modelo, se dice", p19)

    p20 = []
    if not some(scen, r"Huecos aceptados", r"entregables/configuracion\.md", r"expires", r"«Revisión:»", r"cites?"):
        p20.append("no paragraph of «A piece's scenarios» says that a project that cannot pay for the review declares it "
                   "in «Huecos aceptados» of `entregables/configuracion.md`, «Revisión:» cites the gap, and once it "
                   "expires the review comes back")
    inf.escenario("El proyecto que no puede pagarla", p20)


if __name__ == "__main__":
    flow.principal("P125", scenarios)
