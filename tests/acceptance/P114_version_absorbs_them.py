#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 6: la versión los absorbe.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

6. La versión los absorbe. Dado que hay pull requests de bot abiertos cuando se prepara una versión, entonces la sesión
   que construye trae sus cambios a la rama de la versión, escribe «Incluye: #N» en la descripción del pull request de
   versión, y el kit lo dice así en la skill de desarrollo; un pull request de bot que no se absorbe se cierra con un
   comentario que dice por qué. La plantilla `claude-md.md` no cambia.

How: the development skill's SKILL.md has one paragraph that names the bots' pull requests («bot»), the version's
branch, the line «Incluye: #» of the version's pull request, and closing the one not absorbed with a comment («comment»
and «close»); and the template claude-md.md is byte for byte the one of 2.3.1 (its SHA-256 below).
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
WORDS = ("bot", "version's branch", "Incluye: #", "comment", "close")


def scenarios(rep):
    problems = []
    for f in (SKILL, TEMPLATE):
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(G.REPO)} is not there")
    paragraphs = re.split(r"\n\s*\n", SKILL.read_text(encoding="utf-8"))
    hits = [p for p in paragraphs if all(w.lower() in p.lower() for w in WORDS)]
    if len(hits) != 1:
        problems.append(f"the development skill has {len(hits)} paragraphs that say all of {WORDS}, not one")
    got = hashlib.sha256(TEMPLATE.read_bytes()).hexdigest()
    if got != TEMPLATE_2_3_1:
        problems.append(f"templates/claude-md.md changed: its SHA-256 is {got}, not 2.3.1's {TEMPLATE_2_3_1}")
    rep.escenario("La versión los absorbe", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
