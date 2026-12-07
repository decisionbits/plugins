#!/usr/bin/env python3
"""P92 · Only what was merged (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

6. Only what was merged. A piece `pendiente` or `en curso` gives «—», even if its open pull request's title carries a
   version; a piece `revertida` gives «—»; a piece reverted and merged again carries the version of its last merge.

Through follow_up.py --save, as P92_follow_up_writes_version.py runs it, over P81's sample root (no releases): P01 merged
as «P01 · Lista · 1.0.0», reverted, and merged again as «P01 · Lista de nuevo · 1.1.0» (entregada, «1.1.0»); P02 with
only an open «P02 · Precios · 1.1.0» (en curso, «—»); P03 merged as «P03 · Pedido · 1.0.0» and reverted after (revertida,
«—»); P04 with only «P04 · Pago · 1.2.0» closed without merging (pendiente, «—»). The reverts carry the title GitHub gives
them («Revert "P01 · Lista · 1.0.0"»).
Usage, from the repository root: python3 -I tests/acceptance/P92_only_what_was_merged.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (how follow_up.py is run and its table read)


def scenarios(inf):
    problems = []
    pulls = [V.merged(1, "P01 · Lista · 1.0.0", "2026-11-10T10:00:00Z"),
             V.merged(2, 'Revert "P01 · Lista · 1.0.0"', "2026-11-11T10:00:00Z"),
             V.merged(3, "P01 · Lista de nuevo · 1.1.0", "2026-11-12T10:00:00Z"),
             V.opened(4, "P02 · Precios · 1.1.0"),
             V.merged(5, "P03 · Pedido · 1.0.0", "2026-11-10T11:00:00Z"),
             V.merged(6, 'Revert "P03 · Pedido · 1.0.0"', "2026-11-13T10:00:00Z"),
             V.closed(7, "P04 · Pago · 1.2.0")]
    rc, out, err, r, text, gh = V.run_follow_up(pulls)
    what = "follow_up.py --save with a piece merged again, one open, one reverted and one closed"
    V.exit_problems(what, rc, out, err, problems)
    V.check_rows(what, text, {"P01": ("entregada", "1.1.0"), "P02": ("en curso", V.NONE),
                              "P03": ("revertida", V.NONE), "P04": ("pendiente", V.NONE)}, problems)
    inf.escenario("Only what was merged", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
