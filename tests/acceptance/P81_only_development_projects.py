#!/usr/bin/env python3
"""P81 · Only a project with «Desarrollo» (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

2. Only a project with «Desarrollo». Given the task receives a project that does not exist or has no «Desarrollo»
   section, when it runs, then it does nothing to the folder and its summary says why.

From two sides (decided in the scenarios' brief): follow_up.py --save, run as P81_never_gh.py runs it (fake `gh`, the
fake GitHub), over test_follow_up.py's sample root with a project ventas/nada that does not exist and a project
ventas/notas whose proyecto.md has no «## Desarrollo» section: it exits with a code other than 0, the root stays the
same byte for byte, and its output names the project that does not exist or says «Desarrollo»; and the board task's text
(board-task/SKILL.md): the section that names «Actualizar desarrollo de» says that it stops when follow_up.py refuses the
project. What the summary of the task finally reads like is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P81_only_development_projects.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)
import P81_button_updates_development as B  # noqa: E402  (how the board task's text is read)
import re  # noqa: E402

MISSING, NO_DEVELOPMENT = "ventas/nada", "ventas/notas"
NOTES = {"ventas/notas/proyecto.md": "---\nestado: vigente\nactualizado: 2026-11-20\n---\n\n# Notas\n\n## Objetivo\n"
                                     "Ordenar las notas de ventas.\n\n## Quién participa\nResponsable: Ana Pérez\n"}
STOPS = re.compile(r"\bstops?\b|\bdoes nothing\b|\bnothing else\b", re.I)


def scenarios(inf):
    problems = []
    for project, what, says in ((MISSING, "a project that does not exist", MISSING),
                                (NO_DEVELOPMENT, "a project without «## Desarrollo»", "Desarrollo")):
        gh = G.FakeGitHub(G.routes())
        r = G.follow_up_root(G.PREVIOUS, NOTES)
        before = G.snapshot(r)
        rc, out, err, ran, asked = G.follow_up(r, project, api=gh.url)
        if rc == 0 or rc is None:
            problems.append(f"follow_up.py {project} --save, {what}, exited with {rc}, not with an error")
        if G.snapshot(r) != before:
            problems.append(f"follow_up.py {project} --save, {what}, changed the folder")
        if says not in out + err:
            problems.append(f"the output of follow_up.py {project}, {what}, does not say «{says}»: {G.short(out + err)}")
    # the board task stops when follow_up.py refuses the project
    sec = B.task_section(problems)
    if sec:
        if "follow_up.py" not in sec:
            problems.append(f"the section of board-task/SKILL.md that names «{B.TRIGGER_TEXT}» does not name follow_up.py")
        if not STOPS.search(sec):
            problems.append(f"the section of board-task/SKILL.md that names «{B.TRIGGER_TEXT}» does not say that it stops "
                            "(«stop», «stops», «does nothing» or «nothing else») when follow_up.py refuses the project")
    inf.escenario("Only a project with «Desarrollo»", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
