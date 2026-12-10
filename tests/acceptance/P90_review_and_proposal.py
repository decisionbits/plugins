#!/usr/bin/env python3
"""P90 · El diseño al día · scenarios 15 and 16: the review and the scenarios proposal look at the design.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, todo», decision card of the thread; decisionbits-product/plugin
#2026-12-09-5), for version 2.3.6 (F22), in decisionbits-product/plugin/taller/escenarios-F22.md:

15. La revisión mira la línea. Dado un PR de pieza en revisión, la skill `review` comprueba que lleva «Design:
    unchanged» o «Design: <sección> changed, yes of <Nombre>», y que con «changed» el nombre está en «Acepta». Si
    falta o no cuadra, es un hallazgo que bloquea.
16. La propuesta de escenarios dice el impacto. La skill `development` y la plantilla del encargo de escenarios piden
    en cada propuesta una línea «Diseño:» con el impacto en el diseño, que quien acepta ve antes de aprobar. Esa línea
    es solo de la propuesta: el seguimiento lee únicamente la línea «Design:» de los PR.

How (the text of the skills and the template, since what Claude does with it is not run here):
- 15: one paragraph of `skills/review/SKILL.md` names «Design: unchanged», «changed, yes of», «Acepta» and says that a
  line missing or not matching blocks («bloquea» or «blocks»).
- 16: the section «A piece's scenarios» of `skills/development/SKILL.md` has one paragraph that names a line
  «Diseño:» in each proposal, that whoever accepts sees it before approving, and that the follow-up reads only
  «Design:»; `skills/development/templates/scenarios-brief.md` names «Diseño:».
Usage, from the repository root: python3 -I tests/acceptance/P90_review_and_proposal.py (0 passes, 1 fails).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
SKILLS = REPO / "plugins/decisionbits-local/skills"


def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text or "") if p.strip()]


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def read(p):
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def scenarios(inf):
    p15 = []
    review = read(SKILLS / "review/SKILL.md")
    if not any(all(x in p for x in ("Design: unchanged", "changed, yes of", "Acepta")) and re.search(r"bloquea|blocks", p)
               for p in paragraphs(review)):
        p15.append("no paragraph of skills/review/SKILL.md names «Design: unchanged», «changed, yes of» and «Acepta» and "
                   "says that a missing or wrong line blocks")
    inf.escenario("La revisión mira la línea", p15)

    p16 = []
    sec = section(read(SKILLS / "development/SKILL.md"), "A piece's scenarios")
    if not sec:
        p16.append("skills/development/SKILL.md has no section «A piece's scenarios»")
    elif not any("«Diseño:" in p and "Design:" in p and re.search(r"before (approving|they approve|it is approved)|antes de aprobar", p)
                 for p in paragraphs(sec)):
        p16.append("no paragraph of «A piece's scenarios» names the proposal's line «Diseño:», that whoever accepts sees "
                   "it before approving, and that the follow-up reads only «Design:»")
    if "Diseño:" not in read(SKILLS / "development/templates/scenarios-brief.md"):
        p16.append("templates/scenarios-brief.md does not name the line «Diseño:»")
    inf.escenario("La propuesta de escenarios dice el impacto", p16)


if __name__ == "__main__":
    flow.principal("P90", scenarios)
