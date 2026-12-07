#!/usr/bin/env python3
"""P92 · Older follow-ups (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

8. Older follow-ups. Given the newest entry has the three columns of today (no «Versión»), the board shows no version on
   the cards, reads the states and pull requests as today, and fails nowhere. The entries already saved are not
   rewritten.

From the same three places as P92_piece_card.py, with a follow-up whose newest entry is «| Pieza | Estado | Pull request
|» (P01 entregada muestra/portal#12, P02 en curso muestra/portal#13, P03 pendiente «—»):
- the reader: follow_up_versions(text) gives {} (without raising), follow_up_pulls(text, ["muestra/portal"]) gives P01
  and P02 their links as today, and read_follow_up gives the three states;
- the generator over P61's sample root with that follow-up, and with the sample's own (two columns, «| Pieza | Estado
  |»): it exits with 0, each piece keeps its state (and P01 its pull request), no piece carries a version, and
  seguimiento.md is the same byte for byte afterwards («not rewritten»);
- the page: tarjetaPieza(dv, "P03") over P61's dev_by_hand() (no piece has a version) says «Estado» and «Pull request»
  and not «Versión»; the «Desarrollo» tab is built without error.
Usage, from the repository root: python3 -I tests/acceptance/P92_older_follow_ups.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths and its follow-up)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test, a follow-up without «Versión»)
import P92_phase_line_version as B  # noqa: E402  (dv by hand, the cards)
import P92_piece_card as C  # noqa: E402  (the generator over a follow-up)
import json  # noqa: E402

ROWS = [("P01 · Lista de productos", "entregada", "muestra/portal#12", ""),
        ("P02 · Precios", "en curso", "muestra/portal#13", ""),
        ("P03 · Pedido en línea", "pendiente", "—", "")]
STATES = {"P01": "entregada", "P02": "en curso", "P03": "pendiente"}
PULLS = {"P01": C.PR12, "P02": "https://github.com/muestra/portal/pull/13"}


def scenarios(inf):
    problems = []
    text = V.entry_with_versions(ROWS, four=False)
    # the reader
    f = V.reader("follow_up_versions", problems)
    if f is not None:
        got = V.call(f, [text], problems, "follow_up_versions(an entry of three columns)")
        if got is not None and got != {}:
            problems.append(f"follow_up_versions(an entry of three columns) gives {json.dumps(got, ensure_ascii=False, default=str)[:160]}, not {{}}")
    pulls = V.call(V.dev_view().follow_up_pulls, [text, ["muestra/portal"]], problems, "follow_up_pulls")
    if pulls is not None and pulls != PULLS:
        problems.append(f"follow_up_pulls(an entry of three columns) gives {pulls}, not {PULLS} as today")
    states = V.call(V.dev_view().read_follow_up, [text], problems, "read_follow_up")
    if states is not None and (states[0] != V.FOLLOW_UP_DATE or states[1] != STATES):
        problems.append(f"read_follow_up(an entry of three columns) gives {states}, not ({V.FOLLOW_UP_DATE}, {STATES})")
    # the generator, with three columns and with the sample's two
    for what, t, expected in (("three columns", text, STATES), ("the sample's two columns", P05.MUESTRA[P05.SEGUIMIENTO], P05.ULTIMO)):
        pieces, r = C.generated_pieces(t, problems)
        if pieces is None:
            continue
        for pid, s in expected.items():
            if (pieces.get(pid) or {}).get("estado") != s:
                problems.append(f"with a follow-up of {what}, the generator leaves {pid} «{(pieces.get(pid) or {}).get('estado')}», not «{s}»")
        if what == "three columns" and (pieces.get("P01") or {}).get("pr") != C.PR12:
            problems.append(f"with a follow-up of three columns, the generator leaves P01 without its pull request {C.PR12}")
        with_version = [pid for pid, z in pieces.items() if (z or {}).get("version")]
        if with_version:
            problems.append(f"with a follow-up of {what}, the generator gives a version to {with_version}")
        if (r / P05.SEGUIMIENTO).read_text(encoding="utf-8") != t:
            problems.append(f"with a follow-up of {what}, seguimiento.md changed after the generator ran")
    # the page
    dv = B.dv_with(prs={"P03": C.PR12})
    c = B.card("tarjetaPieza", dv, "P03", problems)
    if c is not None:
        if "Estado" not in c or "Pull request" not in c:
            problems.append(f"tarjetaPieza of P03 without a version does not say «Estado» and «Pull request»: «{c[:200]}»")
        if "Versión" in c:
            problems.append(f"tarjetaPieza of P03 without a version says «Versión»: «{c[:200]}»")
    B.development_tab(dv, problems)
    inf.escenario("Older follow-ups", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
