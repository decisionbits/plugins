#!/usr/bin/env python3
"""P92 · A table that moves (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

9. A table that moves. Given a title with «|», it goes as «/», as titles already do, so the columns stay in place.

From two sides:
- follow_up.py --save, as P92_follow_up_writes_version.py runs it, with merged pull requests whose titles carry «|»:
  «P01 · Lista | catálogo · 2.2.0» (its last segment is a version: «2.2.0») and «P02 · Precios · 2.2.0 | 2.2.1» (its last
  segment is not a version: «—»). Every row of the saved table keeps the header's four cells, P01 says «2.2.0» and P02
  «—» in «Versión», and no «|» of a title goes into a cell;
- context_core.dev_view.follow_up_versions over the text that was saved gives P01 «2.2.0» and nothing (no key, or an
  empty value) for P02: what the board reads stays in its column.
Usage, from the repository root: python3 -I tests/acceptance/P92_table_that_moves.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (how follow_up.py is run and its table read)
import json  # noqa: E402


def scenarios(inf):
    problems = []
    pulls = [V.merged(1, "P01 · Lista | catálogo · 2.2.0", "2026-11-18T10:00:00Z"),
             V.merged(2, "P02 · Precios · 2.2.0 | 2.2.1", "2026-11-18T11:00:00Z")]
    rc, out, err, r, text, gh = V.run_follow_up(pulls)
    what = "follow_up.py --save with titles that carry «|»"
    V.exit_problems(what, rc, out, err, problems)
    V.check_rows(what, text, {"P01": ("entregada", "2.2.0"), "P02": ("entregada", V.NONE),
                              "P03": ("pendiente", V.NONE), "P04": ("pendiente", V.NONE)}, problems)
    if text is not None:
        f = V.reader("follow_up_versions", problems)
        if f is not None:
            got = V.call(f, [text], problems, "follow_up_versions(the saved text)")
            if got is not None:
                if not isinstance(got, dict):
                    problems.append(f"follow_up_versions(...) returned {json.dumps(got, ensure_ascii=False, default=str)[:160]}, not a dict")
                else:
                    if got.get("P01") != "2.2.0":
                        problems.append(f"follow_up_versions(the saved text) gives P01 {json.dumps(got.get('P01'), ensure_ascii=False)}, not «2.2.0»")
                    if got.get("P02"):
                        problems.append(f"follow_up_versions(the saved text) gives P02 {json.dumps(got.get('P02'), ensure_ascii=False)}: «—» is no version")
    inf.escenario("A table that moves", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
