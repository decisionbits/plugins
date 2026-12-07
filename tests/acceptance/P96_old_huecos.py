#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

17. An old `huecos.json`. Given `huecos.json` brings MODO too, then it is ignored; given one of the three is missing, it
    exits with 2 and prints nothing, as today.

How: a task written from the new task-prompt.md (its three slots substituted). `data.py prompt` with a `huecos.json` of
the three values plus `"MODO": "completo"` exits with 0 and prints «false», the same as with the three; and with
`"MODO": "publico"`, too. With each of the three left out in turn (and MODO present), it exits with 2 and prints nothing
on stdout.

Usage, from the repository root: python3 -I tests/acceptance/P96_old_huecos.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P96_prompt_in_spanish as S  # noqa: E402  (the paths, the values and running data.py)


def scenarios(rep):
    live = S.filled(S.read(S.PROMPT), S.SLOTS)
    p = []
    for modo in ("completo", "publico"):
        rc, out, err = S.compare(live, dict(S.SLOTS, MODO=modo))
        if rc != 0 or out.strip() != "false":
            p.append(f"with huecos.json bringing MODO «{modo}» too: exit {rc}, «{out.strip()}» («{err.strip()[:160]}»), "
                     "not «false»")
    for k in S.SLOTS:
        values = {x: v for x, v in S.SLOTS.items() if x != k}
        values["MODO"] = "completo"
        rc, out, err = S.compare(live, values)
        if rc != 2 or out.strip():
            p.append(f"without {k} in huecos.json: exit {rc} and «{out.strip()}» on stdout, not exit 2 and nothing")
    rep.escenario("An old huecos.json", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
