#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 6: la versión los absorbe.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

6. La versión los absorbe. Dado que hay pull requests de bot abiertos cuando se prepara una versión, entonces la sesión
   que construye trae sus cambios a la rama de la versión, escribe «Incluye: #N» en la descripción del pull request de
   versión, y el kit lo dice así en la skill de desarrollo; un pull request de bot que no se absorbe se cierra con un
   comentario que dice por qué. La plantilla `claude-md.md` no cambia.

Narrowed by P129 (2.3.9), with the yes of Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10-4,
scenario 10 of decisionbits-product/plugin/taller/escenarios-F25.md), so the scenario now reads: «La plantilla
`claude-md.md` no cambia, salvo su fila «How it is reviewed» y su fila nueva «Delicado» (P129).»

How: the development skill's SKILL.md has one paragraph that names the bots' pull requests («bot»), the version's
branch, the line «Incluye: #» of the version's pull request, and closing the one not absorbed with a comment («comment»
and «close»); and the template claude-md.md, with its row «How it is reviewed» put back as 2.3.1 had it (ROW_2_3_1
below) and its row «Delicado» taken out (as_2_3_1), is byte for byte the one of 2.3.1 (its SHA-256 below): those two rows
are P129's, and nothing else of the template changes.
Usage, from the repository root: python3 -I tests/acceptance/P114_version_absorbs_them.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import hashlib, re  # noqa: E402

SKILL = G.DEVELOPMENT / "SKILL.md"
TEMPLATE = G.DEVELOPMENT / "templates" / "claude-md.md"
TEMPLATE_2_3_1 = "4f568e970e807c24514bfd4cfda1553c1e35ca33d760cf4333b02de24bc1378b"
# 2.3.9 (narrowed by P129, yes of Juanjo Jiménez-Alfaro, 2026-12-10): the row «How it is reviewed» as 2.3.1 had it
ROW_2_3_1 = (
    '| How it is reviewed | Through the `review` skill of the Decisionbits Local plugin (or the one the team '
    'uses; o la Review de Claude Ship, si la configuración lo dice), sized to the risk: one reviewer with the '
    'errors lens for a piece or a fix; three, one reviewer each with the errors, risks and objective lenses, '
    'for a version, a phase, or a change that touches what is delicate or hard to reverse; fixes are not '
    "reviewed again unless a fix changes the mechanism. The result goes on the pull request's line «Review:», "
    'with no report file |')
WORDS = ("bot", "version's branch", "Incluye: #", "comment", "close")


def as_2_3_1(text):
    """The template with its row «How it is reviewed» put back as 2.3.1 had it and its row «Delicado» taken out (P129):
    what is left has to be 2.3.1's byte for byte."""
    text = re.sub(r"^\| How it is reviewed \|.*$", lambda m: ROW_2_3_1, text, flags=re.M)
    return re.sub(r"^\| Delicado \|.*\n", "", text, flags=re.M)


def scenarios(rep):
    problems = []
    for f in (SKILL, TEMPLATE):
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(G.REPO)} is not there")
    paragraphs = re.split(r"\n\s*\n", SKILL.read_text(encoding="utf-8"))
    hits = [p for p in paragraphs if all(w.lower() in p.lower() for w in WORDS)]
    if len(hits) != 1:
        problems.append(f"the development skill has {len(hits)} paragraphs that say all of {WORDS}, not one")
    got = hashlib.sha256(as_2_3_1(TEMPLATE.read_text(encoding="utf-8")).encode("utf-8")).hexdigest()
    if got != TEMPLATE_2_3_1:
        problems.append(f"templates/claude-md.md changed beyond its rows «How it is reviewed» and «Delicado»: with them as "
                        f"2.3.1 had them its SHA-256 is {got}, not 2.3.1's {TEMPLATE_2_3_1}")
    rep.escenario("La versión los absorbe", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
