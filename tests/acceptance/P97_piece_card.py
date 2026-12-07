#!/usr/bin/env python3
"""P97 · The piece's card (esencial) (scenarios of P97, «The approved scenarios on the board», approved by Juanjo
Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

11. (esencial) The piece's card. Given the newest entry gives P93 «14», when P93's card opens, then it shows «Escenarios:
    14» after «Versión» and before «Pull request». A piece with «—» or from an older entry shows no such line; a
    technical piece keeps «Técnica: sin escenarios ni verificación» and no count.

From the reader, and from the generator to the card, as P97_row_in_the_base.py runs them, over a follow-up whose newest
entry has the five columns and the block: P01 «entregada», «muestra/portal#12», «2.2.0», «14»; P02 «—»; P03 «3», with
P03 made a technical piece in P61's sample plan («Pieza técnica, sin escenarios.» in its «Hecha cuando»). P01 stands for
the scenario's P93.
- the reader: follow_up_scenarios gives «piezas» with P01 14 (as a number or as text) and nothing for P02 (no key, or an
  empty value);
- the generator over P61's sample root with that follow-up, and tarjetaPieza(dv, id) of the page, run with node, over the
  desarrollo/ventas--portal.json it leaves (so the card is checked whatever key the generator gives the count): P01's
  card has `<dt>Escenarios</dt><dd>14</dd>` (attributes and spaces allowed), after the <dt> «Versión» and before the
  <dt> «Pull request»; P02's card has no <dt> «Escenarios»; P03's card has the <dt> «Técnica» with «sin escenarios ni
  verificación» and no <dt> «Escenarios»;
- with the entry of 2.2.4 (four columns, no block), P01's card has no <dt> «Escenarios» and keeps «Versión».
Usage, from the repository root: python3 -I tests/acceptance/P97_piece_card.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample's plan)
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run)
import P97_row_in_the_base as B  # noqa: E402  (the follow-up with the block, the reader, the generator)
import json, re  # noqa: E402

TECHNICAL = [(P05.PLAN, "### P03 · Pedido en línea\nAprobó: Ana Pérez, 2026-11-14\n",
              "### P03 · Pedido en línea\nPieza técnica, sin escenarios.\nAprobó: Ana Pérez, 2026-11-14\n")]
BLOCK_REPOS = [{"repo": "muestra/portal", "ruta": "tests/acceptance/SUMMARY.md", "escenarios": 17, "piezas": 2, "esenciales": 5}]


def dt(h, name):
    """Where the <dt> «name» starts in h, or -1."""
    m = re.search(r"<dt\b[^>]*>\s*" + re.escape(name) + r"\s*</dt\s*>", h or "")
    return m.start() if m else -1


def card(dv, pid, problems):
    return P59.html_of("tarjetaPieza", [dv, pid], problems)


def scenarios(inf):
    problems = []
    text = B.entry(B.ROWS, BLOCK_REPOS)
    got = B.scenarios_of(text, problems, "an entry with P01 «14»")
    if got is not False:
        pz = got.get("piezas") if isinstance(got, dict) else None
        if not isinstance(pz, dict):
            problems.append(f"follow_up_scenarios(...) gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, without a dict «piezas»")
        else:
            if str(pz.get("P01")) != "14":
                problems.append(f"follow_up_scenarios gives P01 {json.dumps(pz.get('P01'))}, not 14")
            if pz.get("P02"):
                problems.append(f"follow_up_scenarios gives P02 {json.dumps(pz.get('P02'), ensure_ascii=False)}: «—» is no count")
    dv = B.generated(text, problems, changes=TECHNICAL)
    if dv is not None:
        z3 = next((z for z in (dv.get("plan") or {}).get("piezas", []) if z.get("id") == "P03"), {})
        if not z3.get("tecnica"):
            raise flow.Montaje("P03 did not come out technical from the sample plan: the test's sample is wrong")
        c = card(dv, "P01", problems)
        if c is not None:
            v, e, p = dt(c, "Versión"), dt(c, "Escenarios"), dt(c, "Pull request")
            if not re.search(r"<dt\b[^>]*>\s*Escenarios\s*</dt\s*>\s*<dd\b[^>]*>\s*14\s*</dd\s*>", c):
                problems.append(f"P01's card, with «14», does not have <dt>Escenarios</dt><dd>14</dd>: «{P59.text_of(c)[:200]}»")
            elif v < 0 or p < 0 or not v < e < p:
                problems.append(f"in P01's card «Escenarios» is not after «Versión» and before «Pull request»: «{P59.text_of(c)[:200]}»")
        c = card(dv, "P02", problems)
        if c is not None and dt(c, "Escenarios") >= 0:
            problems.append(f"P02's card, with «—», has a line «Escenarios»: «{P59.text_of(c)[:200]}»")
        c = card(dv, "P03", problems)
        if c is not None:
            if dt(c, "Técnica") < 0 or "sin escenarios ni verificación" not in P59.text_of(c):
                problems.append(f"P03's card, a technical piece, lost «Técnica: sin escenarios ni verificación»: «{P59.text_of(c)[:200]}»")
            if dt(c, "Escenarios") >= 0:
                problems.append(f"P03's card, a technical piece with «3» in the entry, has a line «Escenarios»: «{P59.text_of(c)[:200]}»")
    dv = B.generated(B.entry(B.ROWS), problems)
    if dv is not None:
        c = card(dv, "P01", problems)
        if c is not None:
            if dt(c, "Escenarios") >= 0:
                problems.append(f"with an entry of 2.2.4, P01's card has a line «Escenarios»: «{P59.text_of(c)[:200]}»")
            if dt(c, "Versión") < 0:
                problems.append(f"with an entry of 2.2.4, P01's card lost «Versión»: «{P59.text_of(c)[:200]}»")
    inf.escenario("The piece's card (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
