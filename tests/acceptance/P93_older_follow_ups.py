#!/usr/bin/env python3
"""P93 · Older follow-ups (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

18. Older follow-ups. Given the newest entry has no block, the section says that the last follow-up does not say how the
    kit is, with the sentence to ask for it (`haz el seguimiento de <project>`); it adds nothing to «Kit incompleto».

From the three places, with a follow-up whose newest entry has no kit block:
- the reader: context_core.dev_view.follow_up_kit(text) gives None;
- the generator over P61's sample root with that follow-up: «kit_repositorios» is None (or missing);
- the page, as P93_board_shows_it.py runs it, over P91's complete kit with «kit_repositorios» None and without the key:
  one <h3> «Repositorios» whose section has no data-repo and says «haz el seguimiento de Portal» or «haz el seguimiento
  de ventas/portal» (the project's name, as «Kit incompleto» says it, or its path, as the «Plan» button copies it); and
  kitIncompleto(p, dv, hoy) gives [] for that complete kit, and the same two gaps with or without the key over P91's
  kit without architecture and a follow-up of 20 days (the architecture and the follow-up), so no «Kit incompleto»
  notice comes from the missing block.
Usage, from the repository root: python3 -I tests/acceptance/P93_older_follow_ups.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the generator over the sample root)
import P91_kit_notice as P91  # noqa: E402  (the complete kit, its gaps, kitIncompleto)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test, a follow-up entry)
import P93_board_shows_it as S  # noqa: E402  (the section)
import json  # noqa: E402

SENTENCES = ("haz el seguimiento de Portal", "haz el seguimiento de ventas/portal")


def scenarios(inf):
    problems = []
    text = V.entry_with_versions(S.ROWS)
    f = V.reader("follow_up_kit", problems)
    if f is not None:
        got = V.call(f, [text], problems, "follow_up_kit(an entry without the block)")
        if got is not None:
            problems.append(f"follow_up_kit(an entry without the block) gives {json.dumps(got, ensure_ascii=False, default=str)[:160]}, not None")
    d = P61.development_data(*P61.generate_in(P61.root(files={P05.SEGUIMIENTO: text})), problems)
    if d is not None and d.get("kit_repositorios") is not None:
        problems.append(f"with an entry without the block, the generator's kit_repositorios is {json.dumps(d.get('kit_repositorios'), ensure_ascii=False)[:160]}, not None")
    for key in (True, False):
        what = "with kit_repositorios None" if key else "without kit_repositorios"
        dv = S.dv_with_kit(None, key=key)
        h, sec = S.section(dv, problems)
        if sec is not None:
            if "data-repo" in sec:
                problems.append(f"{what}, «{S.TITLE}» lists repositories")
            if not any(s in P59.text_of(sec) for s in SENTENCES):
                problems.append(f"{what}, «{S.TITLE}» does not give the sentence «{SENTENCES[0]}»: «{P59.text_of(sec)[:200]}»")
        k = P91.kit(dv, problems)
        if k is not None and k != []:
            problems.append(f"{what}, kitIncompleto over a complete kit gives {k}, not []")
        if h is not None and "data-kit-incompleto" in h:
            problems.append(f"{what}, the «Desarrollo» tab of a complete kit carries the «Kit incompleto» notice")
    gaps = P91.with_gaps("arquitectura", follow_up_days=20)
    base = P91.kit(gaps, problems)
    gaps["kit_repositorios"] = None
    other = P91.kit(gaps, problems)
    if base is not None and other is not None and base != other:
        problems.append(f"kitIncompleto changes with kit_repositorios None: {other}, not {base}")
    inf.escenario("Older follow-ups", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
