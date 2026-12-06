#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

15. The comparison with three values. Given `huecos.json` with the three values, when `data.py prompt` compares a task
    written from the new template, then it prints «false».

How: the task's prompt is `skills/board/task-prompt.md` with its three slots substituted (ORGANIZACION «Muestra», a
macOS RUTA_RAIZ with spaces, an artifact URL), as setting up or rewriting the task leaves it; `huecos.json` carries those
three values and nothing else. `python3 -I data.py prompt <prompt> task-prompt.md huecos.json` exits with 0 and prints
exactly «false». If the task's prompt keeps a slot in double braces after substituting the three, the template has a
fourth one: that is said too.

Usage, from the repository root: python3 -I tests/acceptance/P96_comparison_three_values.py (0 passes, 1 fails, 2 not set
up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P96_prompt_in_spanish as S  # noqa: E402  (the paths, the values and running data.py)


def scenarios(rep):
    live = S.filled(S.read(S.PROMPT), S.SLOTS)
    p = []
    left = re.findall(r"\{\{[A-Z_]+\}\}", live)
    if left:
        p.append(f"a task written from task-prompt.md with the three values still carries {sorted(set(left))}")
    rc, out, err = S.compare(live, S.SLOTS)
    if rc != 0 or out.strip() != "false":
        p.append(f"data.py prompt with the three values exited with {rc} and printed «{out.strip()}» "
                 f"(«{err.strip()[:200]}»), not «false»")
    rep.escenario("The comparison with three values", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
