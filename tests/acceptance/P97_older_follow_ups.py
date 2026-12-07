#!/usr/bin/env python3
"""P97 · Older follow-ups (scenarios of P97, «The approved scenarios on the board», approved by Juanjo Jiménez-Alfaro
on 2026-12-07, «Sí, los 12»).

10. Older follow-ups. Given the newest entry has no block, or there is no follow-up, the section says «Sin comprobar»
    with the sentence to ask for it (`haz el seguimiento de <project>`). Nothing is added to «Kit incompleto», and the
    board fails nowhere.

From the three places, as P97_row_in_the_base.py runs them:
- the reader: follow_up_scenarios gives None for an entry of 2.2.4 (four columns, the rules' block, no «**Escenarios
  aprobados:**»), and for a follow-up whose newest entry has no block and an older one has it;
- the generator over P61's sample root with the 2.2.4 entry, and with the sample's own follow-up: it exits with 0 and
  «escenarios» is None (or missing);
- the page: with «escenarios» None, without the key, and with no follow-up at all (and no key), the «Desarrollo» tab is
  built, has the section «Escenarios de prueba» between «Protecciones del repositorio» and «Plan», which says «Sin
  comprobar» and «haz el seguimiento de Portal» (or of ventas/portal), with no link «Ver el resumen ↗»;
  kitIncompleto(p, dv, hoy) gives [] for the complete kit with «escenarios» None or without the key, and the same gaps
  with or without the key over P91's kit without architecture and with a follow-up of 20 days.
Usage, from the repository root: python3 -I tests/acceptance/P97_older_follow_ups.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample's follow-up)
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P91_kit_notice as P91  # noqa: E402  (kitIncompleto, the kit with gaps)
import P97_row_in_the_base as B  # noqa: E402  (the follow-up, the generator, the page's section)
import json  # noqa: E402


def scenarios(inf):
    problems = []
    old = B.entry(B.ROWS)   # 2.2.4: four columns, the rules' block, no scenarios' block
    newer_without = B.entry(B.ROWS, date="2026-11-25",
                            older="\n" + B.entry(B.ROWS, [B.PORTAL]).split("# Seguimiento\n\n", 1)[1])
    for what, text in (("an entry of 2.2.4", old), ("a newest entry without the block over an older one with it", newer_without)):
        got = B.scenarios_of(text, problems, what)
        if got is not False and got is not None:
            problems.append(f"follow_up_scenarios({what}) gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not None")
    for what, text in (("an entry of 2.2.4", old), ("the sample's follow-up", P05.MUESTRA[P05.SEGUIMIENTO])):
        d = B.generated(text, problems)
        if d is not None and d.get("escenarios") is not None:
            problems.append(f"with {what}, the generator's «escenarios» is {json.dumps(d.get('escenarios'), ensure_ascii=False)[:200]}, not None")
    for what, dv in (("«escenarios» None", B.dv_with(None)), ("without «escenarios»", B.dv_with(key=False)),
                     ("without a follow-up", B.dv_with(key=False, follow_up=False))):
        h, sec = B.section(dv, problems)
        if sec is None:
            continue
        t = P59.text_of(sec)
        if "Sin comprobar" not in t:
            problems.append(f"{what}, «{B.TITLE}» does not say «Sin comprobar»: «{t[:300]}»")
        if not any(s in t for s in B.FOLLOW):
            problems.append(f"{what}, «{B.TITLE}» does not give «{B.FOLLOW[0]}»: «{t[:300]}»")
        if B.summary_links(sec):
            problems.append(f"{what}, «{B.TITLE}» has a link «{B.LINK_TEXT}»")
    for what, dv in (("«escenarios» None", B.dv_with(None)), ("without «escenarios»", B.dv_with(key=False))):
        k = P91.kit(dv, problems)
        if k is not None and k != []:
            problems.append(f"{what}, kitIncompleto over a complete kit gives {k}, not []")
    gaps = P91.with_gaps("arquitectura", follow_up_days=20)
    base = P91.kit(gaps, problems)
    gaps["escenarios"] = None
    other = P91.kit(gaps, problems)
    if base is not None and other is not None and base != other:
        problems.append(f"kitIncompleto changes with «escenarios» None: {other}, not {base}")
    inf.escenario("Older follow-ups", problems)


if __name__ == "__main__":
    flow.principal("P97", scenarios)
