#!/usr/bin/env python3
"""P92 · The piece's card shows it (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

7. (esencial) The piece's card shows it. Given the newest entry gives P81 «2.2.0», when P81's card opens, then it shows
   «Versión: 2.2.0» between «Estado» and «Pull request». The chip on the plan keeps only the identifier.

From the three places the version goes through (decided in the scenarios' brief):
- the reader, pure Python: context_core.dev_view.follow_up_versions(text) over a follow-up whose newest entry has the
  «Versión» column («| P01 · Lista de productos | entregada | muestra/portal#12 | 2.2.0 |», P02 with «—») gives
  {"P01": "2.2.0"}, and nothing (no key, or an empty value) for P02;
- the board's generator (build_view.py) over P61's sample root with that follow-up: in desarrollo/ventas--portal.json,
  the piece P01 of plan.piezas carries "version": "2.2.0" (development_view puts it in the piece), with its state and
  pull request as today, and P02 carries no version;
- the page, run with node as P59 does: tarjetaPieza(dv, "P03"), with P03 at «2.2.0» and its pull request, reads «Estado»,
  then «Versión» and «2.2.0» (a colon between them also counts), then «Pull request»; and the chip of P03 in «Plan»
  (the element data-pieza="P03") says only «P03», as chipPieza({…, version: "2.2.0"}) does.
P01 and P03 stand for the scenario's P81. How the version looks on the card is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P92_piece_card.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test, a follow-up with versions)
import P92_phase_line_version as B  # noqa: E402  (dv with versions, the cards)
import json, re  # noqa: E402

PR12 = "https://github.com/muestra/portal/pull/12"
ROWS = [("P01 · Lista de productos", "entregada", "muestra/portal#12", "2.2.0"),
        ("P02 · Precios", "en curso", "muestra/portal#13", "—"),
        ("P03 · Pedido en línea", "pendiente", "—", "—")]


def generated_pieces(text, problems):
    """{piece: its dict} of plan.piezas in desarrollo/ventas--portal.json, with that follow-up in the sample root."""
    r = P61.root(files={P05.SEGUIMIENTO: text})
    d = P61.development_data(*P61.generate_in(r), problems)
    if d is None:
        return None, r
    return P05.por_clave(P05.saca(d, "plan", "piezas"), "id"), r


def card_order(text, version, problems, what):
    i = text.find("Estado")
    m = re.search(r"Versión\s*:?\s*" + re.escape(version), text)
    j = text.find("Pull request")
    if i < 0 or j < 0:
        problems.append(f"{what}: the card does not say «Estado» and «Pull request»: «{text[:200]}»")
    elif not m:
        problems.append(f"{what}: the card does not say «Versión: {version}»: «{text[:200]}»")
    elif not (i < m.start() and m.end() <= j):
        problems.append(f"{what}: «Versión: {version}» is not between «Estado» and «Pull request»: «{text[:200]}»")


def scenarios(inf):
    problems = []
    text = V.entry_with_versions(ROWS)
    # the reader
    f = V.reader("follow_up_versions", problems)
    if f is not None:
        got = V.call(f, [text], problems, "follow_up_versions(an entry with «Versión»)")
        if got is not None and not isinstance(got, dict):
            problems.append(f"follow_up_versions(...) returned {json.dumps(got, ensure_ascii=False, default=str)[:160]}, not a dict")
        elif got is not None:
            if got.get("P01") != "2.2.0":
                problems.append(f"follow_up_versions gives P01 {json.dumps(got.get('P01'), ensure_ascii=False)}, not «2.2.0»")
            if got.get("P02"):
                problems.append(f"follow_up_versions gives P02 {json.dumps(got.get('P02'), ensure_ascii=False)}: «—» is no version")
    # the generator: development_view puts the version in the piece
    pieces, _ = generated_pieces(text, problems)
    if pieces is not None:
        p1, p2 = pieces.get("P01") or {}, pieces.get("P02") or {}
        if p1.get("version") != "2.2.0":
            problems.append(f"the generator leaves P01 with version {json.dumps(p1.get('version'), ensure_ascii=False)}, not «2.2.0»")
        if p1.get("estado") != "entregada" or p1.get("pr") != PR12:
            problems.append(f"the generator leaves P01 with estado {json.dumps(p1.get('estado'), ensure_ascii=False)} and pr "
                            f"{json.dumps(p1.get('pr'))}, not «entregada» and {PR12} as today")
        if p2.get("version"):
            problems.append(f"the generator leaves P02 («—») with version {json.dumps(p2.get('version'), ensure_ascii=False)}")
    # the page: the card and the chip
    dv = B.dv_with(pieces={"P03": "2.2.0"}, prs={"P03": PR12})
    c = B.card("tarjetaPieza", dv, "P03", problems)
    if c is not None:
        card_order(c, "2.2.0", problems, "tarjetaPieza of P03 at «2.2.0»")
    h = B.development_tab(dv, problems)
    if h is not None:
        chips = {a.get("data-pieza"): t for _, a, t in P61.with_tag(P59.section(h, "Plan"), "data-pieza")}
        if chips.get("P03") != "P03":
            problems.append(f"the chip of P03 in «Plan» says «{chips.get('P03')}», not only «P03»")
    ch = P59.html_of("chipPieza", [{"id": "P03", "nombre": "Carrito", "estado": "unida", "version": "2.2.0"}], problems)
    if ch is not None and P59.text_of(ch) != "P03":
        problems.append(f"chipPieza of P03 at «2.2.0» says «{P59.text_of(ch)}», not only «P03»")
    inf.escenario("The piece's card shows it (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P92", scenarios)
