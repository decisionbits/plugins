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
Narrowed again by P132 (2.4.0, decisionbits-product/plugin#2026-12-16), with the yes of Juanjo Jiménez-Alfaro asked in the
version's pull request: «…salvo su fila «How it is reviewed», su fila nueva «Delicado» (P129), y el párrafo «**Tests by
level**» y la frase que lo señala en «How it is tested» (P132).»

How: the development skill's SKILL.md has one paragraph that names the bots' pull requests («bot»), the version's
branch, the line «Incluye: #» of the version's pull request, and closing the one not absorbed with a comment («comment»
and «close»); and the template claude-md.md, with its row «How it is reviewed» put back as 2.3.1 had it (ROW_2_3_1
below) and its row «Delicado» taken out (as_2_3_1), after P132's paragraph «**Tests by level**» and its pointer in «How it
is tested» are taken out (before_2_4_0), is byte for byte the one of 2.3.1 (its SHA-256 below): those two rows are P129's,
the paragraph and the pointer P132's, and nothing else of the template changes.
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


# 2.4.0 (narrowed by P132): the paragraph «**Tests by level**», up to its blank line, and its pointer in «How it is tested»
# P132's paragraph, exactly as the template has it (and the blank line after it): pinned by its text, so a bullet added
# or changed in it later is a change P114 sees, and P132's own scenarios read its terms
BY_LEVEL = (
    "**Tests by level** (kit 2.4, decisionbits-product/plugin#2026-12-16). The acceptance control runs by the pull request's level, and the repository's own CI follows the same levels:\n"
    "- In a draft, only the cheap checks run (the version, the dependency audit, the secrets, typecheck and lint) and the acceptance tests of the title's pieces; marked ready, and on every push after, everything runs; on main, after each merge, everything runs again.\n"
    '- Before marking it ready, the session runs the whole suite and every active piece, and pastes their summary lines in the pull request.\n'
    "- A piece's tests commit is pushed alone, so its red shows; the other pushes go in batches.\n"
    "- The verification's result is added as a comment, not by editing the description: editing it runs the ready level again.\n"
    '- With main red (the issue «Las pruebas de aceptación fallan en main» open), only a fix or a revert merges, and no deploy is approved until main is green again.\n'
    '- Only a commit whose main run is green is deployed; a commit another push left without a run gets one by re-running its cancelled run on GitHub, when no main run is waiting (a run that starts waiting replaces the one that was).\n'
    '- An expensive preparation (a database with data, a migrated database) is built once per run and restored for each test, with a check after each restore and a switch to turn it off; that narrows a check, so its pull request says what guarantee it gave, what gives it now and the gap whoever accepts accepts.\n'
    '\n'
)
POINTER = ". The CI runs it by level, as «Tests by level» says |"


def before_2_4_0(text):
    """The template without what P132 added: the paragraph «**Tests by level**» with its list and the blank line after
    it, exactly as written in BY_LEVEL, and the pointer at the end of «How it is tested». Nothing else is taken out."""
    text = text.replace(BY_LEVEL, "", 1)
    return re.sub(r"^(\| How it is tested \|.*\])" + re.escape(POINTER) + "$", lambda m: m.group(1) + " |", text,
                  count=1, flags=re.M)


def as_2_3_1(text):
    """The template with P132's paragraph and pointer taken out (before_2_4_0), its row «How it is reviewed» put back
    as 2.3.1 had it and its row «Delicado» taken out (P129): what is left has to be 2.3.1's byte for byte."""
    text = before_2_4_0(text)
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
        problems.append(f"templates/claude-md.md changed beyond its rows «How it is reviewed» and «Delicado» and P132's "
                        f"paragraph «**Tests by level**»: with them as 2.3.1 had them its SHA-256 is {got}, not 2.3.1's "
                        f"{TEMPLATE_2_3_1}")
    rep.escenario("La versión los absorbe", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
