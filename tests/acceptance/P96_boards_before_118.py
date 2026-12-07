#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

18. Boards from before 1.18. A task named «Tablero <organización> completo» keeps its name when its prompt is rewritten.

How: reading `skills/board/SKILL.md`, «## The boards from before 1.18»: it still names those boards «… completo», and one
of its sentences says that their task's prompt is rewritten (rewritten, `update_trigger`) and that the task keeps its
name; and no sentence says any longer that their prompt is not touched or not changed. (2.2.2 says «its task, with the
earlier name and prompt, is not touched» and «their prompt says MODO `publico` or `completo`, which is not changed».)

Usage, from the repository root: python3 -I tests/acceptance/P96_boards_before_118.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P96_prompt_in_spanish as S  # noqa: E402  (the paths)

KEEPS = re.compile(r"\bkeeps?\b|\bkept\b|\bstays?\b|does not change|is not changed|unchanged|conserva|mantiene|se queda", re.I)
REWRITES = re.compile(r"rewrit|update_trigger|reescrib", re.I)
UNTOUCHED = re.compile(r"not touched|is not changed|which is not changed|no se toca|no se cambia", re.I)


def scenarios(rep):
    sec = S.section(S.read(S.SKILL), "The boards from before 1.18")
    p = []
    if sec is None:
        p.append("board/SKILL.md has no section «## The boards from before 1.18»")
    else:
        sentences = [x.strip() for x in re.split(r"(?<=[.:;])\s+", sec) if x.strip()]
        if "completo" not in sec:
            p.append("the section no longer names the boards «Tablero <organización> completo»")
        if not any(re.search(r"\bname\b|nombre", x, re.I) and KEEPS.search(x) and REWRITES.search(x) and "prompt" in x
                   for x in sentences):
            p.append("no sentence of the section says that the task keeps its name when its prompt is rewritten")
        for x in sentences:
            if "prompt" in x and UNTOUCHED.search(x):
                p.append(f"the section still says the old prompt is not touched: «{x[:200]}»")
    rep.escenario("Boards from before 1.18", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
