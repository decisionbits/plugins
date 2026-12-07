#!/usr/bin/env python3
r"""P92 · Only the last segment, only a version (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

5. Only the last segment, only a version. The version is the last « · » segment of the title when it is a version number
   (`2.2.0`, `2.0.0-rc1` stays as written); «P77 · the invitation comes as a box» gives «—», and so does «Versión 2.0.0
   · release.sh» (the number is not the last segment).

Through follow_up.py --save, as P92_follow_up_writes_version.py runs it, with one merged pull request per piece of P81's
sample root: «P01 · Lista · 2.0.0-rc1» gives «2.0.0-rc1» as written; «P02 · la invitación llega como caja» gives «—»;
«P03 · Versión 2.0.0 · release.sh» gives «—»; «P04 · Pago · 2.2.0+build.7» gives «2.2.0+build.7» (a version number is the
brief's `^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$`). The four are «entregada».
Usage, from the repository root: python3 -I tests/acceptance/P92_last_segment_only.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (how follow_up.py is run and its table read)


def scenarios(inf):
    problems = []
    pulls = [V.merged(1, "P01 · Lista · 2.0.0-rc1", "2026-11-18T10:00:00Z"),
             V.merged(2, "P02 · la invitación llega como caja", "2026-11-18T11:00:00Z"),
             V.merged(3, "P03 · Versión 2.0.0 · release.sh", "2026-11-18T12:00:00Z"),
             V.merged(4, "P04 · Pago · 2.2.0+build.7", "2026-11-18T13:00:00Z")]
    rc, out, err, r, text, gh = V.run_follow_up(pulls)
    what = "follow_up.py --save with four titles"
    V.exit_problems(what, rc, out, err, problems)
    V.check_rows(what, text, {"P01": ("entregada", "2.0.0-rc1"), "P02": ("entregada", V.NONE),
                              "P03": ("entregada", V.NONE), "P04": ("entregada", "2.2.0+build.7")}, problems)
    inf.escenario("Only the last segment, only a version", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
