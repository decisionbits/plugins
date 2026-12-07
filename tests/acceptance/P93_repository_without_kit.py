#!/usr/bin/env python3
"""P93 · A repository without the kit (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

13. A repository without the kit. Without `CLAUDE.md`, or with one without the kit's table, it records «sin kit»; without
    the acceptance control, «sin control de aceptación». Neither stops the follow-up: it was read, and the entry is saved
    (exit 0).

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with three repositories:
`muestra/portal` without CLAUDE.md (404) and with its control; `muestra/api` with a CLAUDE.md of prose, without the kit's
table, and with its control; `muestra/web` with the kit's CLAUDE.md and without the control (404). It exits with 0, the
entry is saved with the kit's block, the lines of `muestra/portal` and `muestra/api` say «sin kit», that of `muestra/web`
says «sin control de aceptación», and none says «sin comprobar» (a 404 is an answer: the file is not there).
Usage, from the repository root: python3 -I tests/acceptance/P93_repository_without_kit.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": K.repository("muestra/portal", None, K.control()),
             "muestra/api": K.repository("muestra/api", K.WITHOUT_TABLE, K.control(), pulls=[]),
             "muestra/web": K.repository("muestra/web", K.claude_md(), None, pulls=[])}
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("repositories without CLAUDE.md, without the kit's table and without the control", rc, out, text, problems):
        lines = K.repo_lines(text)
        for repo, expected, why in (("muestra/portal", "sin kit", "without CLAUDE.md"),
                                    ("muestra/api", "sin kit", "with a CLAUDE.md without the kit's table"),
                                    ("muestra/web", "sin control de aceptación", "without the acceptance control")):
            got = lines.get(repo)
            if got is None:
                problems.append(f"the kit's block has no line for `{repo}` ({why}): {K.block(text)[1]}")
            elif expected not in got:
                problems.append(f"the line of `{repo}` ({why}) does not say «{expected}»: «{got[:200]}»")
            elif "sin comprobar" in got:
                problems.append(f"the line of `{repo}` ({why}) says «sin comprobar»: a 404 is an answer")
    inf.escenario("A repository without the kit", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
