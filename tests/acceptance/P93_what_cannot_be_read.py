#!/usr/bin/env python3
"""P93 · What cannot be read (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

14. (esencial) What cannot be read. When GitHub refuses `CLAUDE.md` or the control (no access, rate limit), it records
    «sin comprobar: <motivo>», exits with 3 as today, and nothing is saved.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, over P81's sample root with an
earlier follow-up, one repository whose pull requests are read and whose kit files are refused, three times: CLAUDE.md
answers 403 with the rate limit spent (X-RateLimit-Remaining: 0); CLAUDE.md answers 403 «Resource not accessible by
integration» (no access); the control answers 500. Each time it exits with 3, the root is the same byte for byte (the
earlier follow-up included), and what it prints says «sin comprobar: » followed by a reason.
Usage, from the repository root: python3 -I tests/acceptance/P93_what_cannot_be_read.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the earlier follow-up, snapshot)
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents and refusals)
import re  # noqa: E402

CASES = [("CLAUDE.md refused with the rate limit spent (403)", K.RATE_LIMIT, K.control()),
         ("CLAUDE.md refused without access (403)", K.NOT_ACCESSIBLE, K.control()),
         ("the control refused (500)", K.claude_md(), K.SERVER_ERROR)]


def scenarios(inf):
    problems = []
    for what, claude, ctrl in CASES:
        gh = K.KitGitHub(K.repository("muestra/portal", claude, ctrl))
        root = G.follow_up_root(G.PREVIOUS)
        before = G.snapshot(root)
        rc, out, err, ran, asked = G.follow_up(root, api=gh.url)
        if rc != 3:
            problems.append(f"{what}: follow_up.py --save exited with {rc}, not 3: {G.short(out + err, 300)}")
        if G.snapshot(root) != before:
            problems.append(f"{what}: the root changed: something was saved")
        if not re.search(r"sin comprobar: \S", out + err):
            problems.append(f"{what}: what it prints does not say «sin comprobar: <motivo>»: {G.short(out + err, 300)}")
        if ran:
            problems.append(f"{what}: a `gh` process was started")
    inf.escenario("What cannot be read (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
