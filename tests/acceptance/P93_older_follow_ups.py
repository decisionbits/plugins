#!/usr/bin/env python3
"""P93 · Older follow-ups (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`, approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

18. Older follow-ups. Given the newest entry has no block of rules (or there is no follow-up), the line from the rules
    says «Sin comprobar», with the sentence to ask for the follow-up (`haz el seguimiento de <project>`); the lines from
    `configuracion.md` keep their states; nothing is added to «Kit incompleto».

From the three places, with a follow-up whose newest entry has no block of rules (as 2.2.3 wrote it, or 2.2.4's first
version with «**El kit en cada repositorio:**»):
- the reader: context_core.dev_view.follow_up_rules(text) gives None for both;
- the generator over P61's sample root with that follow-up: «kit_repositorios» is None (or missing);
- the page, as P93_board_shows_protections.py runs it, with «kit_repositorios» None and without the key (and its
  configuration): the line «reglas» of each repository says «Sin comprobar», without «Escrito en las reglas», and the
  section gives «haz el seguimiento de Portal» (or of ventas/portal); R1 of portal still says «Comprobado»; and
  kitIncompleto(p, dv, hoy) gives [] for the complete kit, and the same two gaps with or without the key over P91's kit
  without architecture and a follow-up of 20 days.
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
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section, a line)
import copy  # noqa: E402
import json  # noqa: E402

ROWS = [("P01 · Lista de productos", "entregada", "muestra/portal#12", "2.2.0"),
        ("P02 · Precios", "en curso", "muestra/portal#13", "—")]
FIRST_VERSION_BLOCK = ("**El kit en cada repositorio:**\n- `muestra/portal` — revisión: Un revisor; pruebas: make test; "
                       "camino ligero: sí\n\n")


def scenarios(inf):
    problems = []
    plain = V.entry_with_versions(ROWS)
    first = plain.replace("**Publicado por quien no acepta:**", FIRST_VERSION_BLOCK + "**Publicado por quien no acepta:**", 1)
    f = V.reader("follow_up_rules", problems)
    if f is not None:
        for what, text in (("an entry without a block", plain), ("an entry with the first version's block", first)):
            got = V.call(f, [text], problems, f"follow_up_rules({what})")
            if got is not None:
                problems.append(f"follow_up_rules({what}) gives {json.dumps(got, ensure_ascii=False, default=str)[:160]}, not None")
    d = P61.development_data(*P61.generate_in(P61.root(files={P05.SEGUIMIENTO: plain})), problems)
    if d is not None and d.get("kit_repositorios") is not None:
        problems.append(f"with an entry without the block, the generator's kit_repositorios is {json.dumps(d.get('kit_repositorios'), ensure_ascii=False)[:160]}, not None")
    for key in (True, False):
        what = "with kit_repositorios None" if key else "without kit_repositorios"
        dv = S.dv_with(repos=["muestra/portal"], rules=None, config={"muestra/portal": S.CONFIG["muestra/portal"]})
        if not key:
            del dv["kit_repositorios"]
        h, sec = S.section(dv, problems)
        if sec is not None:
            el = S.line(sec, "muestra/portal", "reglas", problems)
            if el is not None and ("Sin comprobar" not in P59.text_of(el) or "Escrito en las reglas" in P59.text_of(el)):
                problems.append(f"{what}, the line of the rules reads «{P59.text_of(el)[:160]}», not «Sin comprobar»")
            if not any(s in P59.text_of(sec) for s in S.FOLLOW):
                problems.append(f"{what}, «{S.TITLE}» does not give «{S.FOLLOW[0]}»: «{P59.text_of(sec)[:200]}»")
            el = S.line(sec, "muestra/portal", "R1", problems)
            if el is not None and "Comprobado" not in P59.text_of(el):
                problems.append(f"{what}, R1 lost its state: «{P59.text_of(el)[:160]}»")
        k = P91.kit(dv, problems)
        # 2.3.3 (P111, scenario 7, approved by Juanjo Jiménez-Alfaro on 2026-12-09): every warning of the tab counts, so
        # what P93's configuration does not meet is there too; the rules the follow-up did not read still add nothing:
        # the list is the same as with the rules «al día» (before 2.3.3: kitIncompleto gave [])
        al_dia = copy.deepcopy(dv)
        al_dia["kit_repositorios"] = [{"repo": "muestra/portal", "reglas": "al día"}]
        k_al_dia = P91.kit(al_dia, problems)
        if k is not None and k_al_dia is not None and k != k_al_dia:
            problems.append(f"{what}, kitIncompleto gives {k}, not what it gives with the rules «al día»: {k_al_dia}")
    gaps = P91.with_gaps("arquitectura", follow_up_days=20)
    base = P91.kit(gaps, problems)
    gaps["kit_repositorios"] = None
    gaps["repositorios"] = ["muestra/portal"]
    other = P91.kit(gaps, problems)
    if base is not None and other is not None and base != other:
        problems.append(f"kitIncompleto changes with kit_repositorios None: {other}, not {base}")
    inf.escenario("Older follow-ups", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
