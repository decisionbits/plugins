#!/usr/bin/env python3
"""P97 · What cannot be read (esencial) (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

3. (esencial) What cannot be read. When GitHub refuses the summary with anything other than 404 (no access, rate limit,
   a 500, a file over 1 MB), it records «sin comprobar: <motivo>», exits with 3 as today, and nothing is saved.

Through follow_up.py --save against the fake GitHub of P97_finds_the_summary.py, over P81's sample root with an earlier
follow-up, one repository `muestra/portal` with the kit's CLAUDE.md and its control (`ACEPTACION: tests/acceptance`):
`tests/acceptance/SUMMARY.md` refused with the rate limit spent (403, `X-RateLimit-Remaining: 0`), refused without access
(403 «Resource not accessible by integration»), refused with a 500, and answered as GitHub answers a file over 1 MB
(«encoding: none», empty «content»); added: SUMMARY.md 404 and RESUMEN.md refused with a 500. Each: exit 3, the root the
same byte for byte, and what it prints says «sin comprobar: » and a reason.
Usage, from the repository root: python3 -I tests/acceptance/P97_what_cannot_be_read.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the earlier follow-up, snapshot)
import P93_follow_up_reads_rules as K  # noqa: E402  (the refusals)
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries)
import re  # noqa: E402

SUMMARY = "tests/acceptance/SUMMARY.md"
CASES = [("SUMMARY.md refused with the rate limit spent (403)", {SUMMARY: K.RATE_LIMIT}),
         ("SUMMARY.md refused without access (403)", {SUMMARY: K.NOT_ACCESSIBLE}),
         ("SUMMARY.md refused with a 500", {SUMMARY: K.SERVER_ERROR}),
         ("a SUMMARY.md over 1 MB", {SUMMARY: S.too_big(SUMMARY)}),
         ("(added) SUMMARY.md 404 and RESUMEN.md refused with a 500", {"tests/acceptance/RESUMEN.md": K.SERVER_ERROR})]


def scenarios(inf):
    problems = []
    for what, summaries in CASES:
        gh = K.KitGitHub(S.repository("muestra/portal", summaries, p81_pulls=True))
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
    flow.principal("P97", scenarios)
