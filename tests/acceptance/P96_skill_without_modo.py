#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

19. The skill does not need MODO. `board-task` runs the same whether the prompt brings MODO or not.

How: reading `skills/board-task/SKILL.md`: it carries no «{{MODO}}» among the values it is given; the `huecos.json` it
writes for `data.py prompt` carries no «"MODO"» key; it does not speak of «four values»; and any sentence that still
names MODO says it is ignored or not needed (with or without it, an old prompt may bring it).

Usage, from the repository root: python3 -I tests/acceptance/P96_skill_without_modo.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P96_prompt_in_spanish as S  # noqa: E402  (the paths)

IGNORED = re.compile(r"ignor|not used|is not needed|no se usa|with or without|whether .* or not|con o sin|old prompt|"
                     r"prompt from before|tasks? from before|older task", re.I)


def scenarios(rep):
    t = S.read(S.BOARD_TASK)
    p = []
    if "{{MODO}}" in t:
        p.append("board-task/SKILL.md still takes {{MODO}} as one of its values")
    if re.search(r'"MODO"\s*:', t):
        p.append("board-task/SKILL.md still writes MODO in huecos.json")
    if re.search(r"\bfour values\b", t, re.I):
        p.append("board-task/SKILL.md still speaks of «four values»")
    for x in re.split(r"(?<=[.;])\s+", t):
        if re.search(r"\bMODO\b", x) and not IGNORED.search(x):
            p.append(f"board-task/SKILL.md names MODO as something it uses: «{x.strip()[:200]}»")
            break
    rep.escenario("The skill does not need MODO", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
