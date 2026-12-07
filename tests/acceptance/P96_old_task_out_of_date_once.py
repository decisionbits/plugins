#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

16. An old task is out of date once. Given a task whose prompt still carries MODO or is in English, when `data.py prompt`
    compares it, then it prints «true» and the board asks for «actualiza el tablero» once; after rewriting it, «false».

How: the old prompt is task-prompt.md of 2.2.2 (main at 19bd2c4, copied in P96_prompt_in_spanish.py), filled with the
three values and MODO `completo`, and again with `publico` (a board from before 1.18). `data.py prompt` with
`huecos.json` of the three values compares it with the new task-prompt.md: exit 0 and «true». The same task rewritten
from the new template (its three slots substituted): «false». That the board asks for «actualiza el tablero» once is
read in `skills/board/SKILL.md`, «## Update»: it still says that Inicio marks it and asks for «actualiza el tablero»
once, and its comparison of the prompt no longer goes «with the MODO its prompt already says» (no «MODO» in the
section). What the page shows is left for the verification on screen.

Usage, from the repository root: python3 -I tests/acceptance/P96_old_task_out_of_date_once.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P96_prompt_in_spanish as S  # noqa: E402  (the paths, the old prompt and running data.py)


def scenarios(rep):
    p = []
    for modo in ("completo", "publico"):
        old = S.filled(S.OLD_PROMPT, S.SLOTS, modo=modo)
        rc, out, err = S.compare(old, S.SLOTS)
        if rc != 0 or out.strip() != "true":
            p.append(f"the old prompt (MODO {modo}, in English) compared with three values: exit {rc}, «{out.strip()}» "
                     f"(«{err.strip()[:160]}»), not «true»")
    rewritten = S.filled(S.read(S.PROMPT), S.SLOTS)
    rc, out, err = S.compare(rewritten, S.SLOTS)
    if rc != 0 or out.strip() != "false":
        p.append(f"after rewriting it from the new template: exit {rc}, «{out.strip()}» («{err.strip()[:160]}»), not «false»")
    sec = S.section(S.read(S.SKILL), "Update")
    if sec is None:
        p.append("board/SKILL.md has no section «## Update»")
    else:
        if not re.search(r"actualiza el tablero»? once", sec):
            p.append("board/SKILL.md, «Update», no longer says that the board asks for «actualiza el tablero» once")
        if "MODO" in sec:
            i = sec.index("MODO")
            p.append(f"board/SKILL.md, «Update», still compares the prompt with MODO: «…{' '.join(sec[max(0, i - 90):i + 60].split())}…»")
    rep.escenario("An old task is out of date once", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
