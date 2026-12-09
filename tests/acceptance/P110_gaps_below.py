#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 7: los huecos, debajo.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

7. Los huecos, debajo. Dados huecos aceptados, entonces van en una lista corta bajo los pasos, con lo que los cubre, su
   vencimiento y la cuenta del seguimiento (P109); uno vencido, en el color del aviso. Sin huecos, no sale nada.

How, from two places:
- the page, as P110_how_we_work_in_its_place.py runs it (D.hoy 2026-12-03), with `dv.huecos` H1 (covered by «La
  verificación en local», vence 2027-06-30), H2 («Las capturas de la vista previa», vence 2026-11-30, expired) and H3
  («Una revisión a mano», vence 2026-12-03, today: not expired), and `dv.huecos_citas` {H1: 2, H2: 1}: the area of «Cómo
  se trabaja» has one element data-huecos after the last step, with one data-hueco per gap; each says its cover and its
  date (as written, as datetime="…" or as the page writes dates); H1's says 2 and H2's says 1 (a whole number on its
  own, not inside a date); only H2 carries data-aviso. With `huecos` None and [], the tab has no data-huecos; with gaps
  and `huecos_citas` None, the list is still there;
- the readers: context_core.dev_view.configuration_gaps(text) over the kit's template with those three gaps (as P108
  fills it) gives three items with «id», «hueco», «cubre», «vence» and «acepto» as written, and nothing (None or [])
  over the template as it is (its example row reads as no gap); follow_up_gaps(text) over the entry follow_up.py saves
  with P109's data gives H1 2, H2 1 and H3 1, and None over an entry without the block.
Usage, from the repository root: python3 -I tests/acceptance/P110_gaps_below.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P108_the_cited_gap_is_checked as C  # noqa: E402  (the configuration with «Huecos aceptados»)
import P92_follow_up_writes_version as V  # noqa: E402  (an entry without the block)
import json, re  # noqa: E402

GAPS = [{"id": "H1", "hueco": "El pago real", "cubre": "La verificación en local", "vence": "2027-06-30", "acepto": "Ana Pérez"},
        {"id": "H2", "hueco": "Las capturas de la tienda", "cubre": "Las capturas de la vista previa", "vence": "2026-11-30",
         "acepto": "Ana Pérez"},
        {"id": "H3", "hueco": "El correo", "cubre": "Una revisión a mano", "vence": W.TODAY, "acepto": "Luis Gómez"}]
CITES = {"H1": 2, "H2": 1}


def number(n):
    return re.compile(rf"(?<![0-9A-Za-z#/-]){n}(?![0-9A-Za-z/-])")


def page_side(problems):
    h = W.page(W.dv_with(huecos=GAPS, huecos_citas=CITES), problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None:
        lst, at = W.element(a, "data-huecos")
        if at < 0:
            problems.append(f"with three gaps, «{W.TITLE}» has no element data-huecos")
        else:
            if at < W.steps_end(a):
                problems.append("the gaps' list is not under the steps")
            for g in GAPS:
                el, k = W.element(lst, "data-hueco", g["id"])
                if k < 0:
                    problems.append(f"the gaps' list has no data-hueco=\"{g['id']}\"")
                    continue
                t = W.text(el)
                if g["cubre"] not in t:
                    problems.append(f"{g['id']} does not say what covers it («{g['cubre']}»): «{t[:200]}»")
                if not W.has_date(el, g["vence"]):
                    problems.append(f"{g['id']} does not say its date {g['vence']}: «{t[:200]}»")
                if g["id"] in CITES and not number(CITES[g["id"]]).search(t):
                    problems.append(f"{g['id']} does not say the follow-up's count {CITES[g['id']]}: «{t[:200]}»")
                if W.warned(el) != (g["id"] == "H2"):
                    problems.append(f"{g['id']} {'has no' if g['id'] == 'H2' else 'has a'} data-aviso "
                                    f"(it expires on {g['vence']}, D.hoy is {W.TODAY})")
    for what, gaps in (("huecos None", None), ("huecos []", [])):
        h = W.page(W.dv_with(huecos=gaps, huecos_citas=CITES), problems)
        if h is not None and re.search(r"\sdata-huecos\b", h):
            problems.append(f"with {what}, the tab has a gaps' list (data-huecos)")
    h = W.page(W.dv_with(huecos=GAPS, huecos_citas=None), problems)
    if h is not None and not re.search(r"\sdata-huecos\b", h):
        problems.append("with gaps and huecos_citas None, the tab has no gaps' list (data-huecos)")


def readers(problems):
    t = C.configuration([(g["id"], g["hueco"], g["cubre"], g["vence"], g["acepto"]) for g in GAPS])
    got = W.read("configuration_gaps", [t], problems, "configuration_gaps(the template with three gaps)")
    if got is not None:
        keys = ("id", "hueco", "cubre", "vence", "acepto")
        if not isinstance(got, list) or [{k: (x or {}).get(k) for k in keys} for x in got] != GAPS:
            problems.append(f"configuration_gaps gives {json.dumps(got, ensure_ascii=False, default=str)[:300]}, not "
                            f"{json.dumps(GAPS, ensure_ascii=False)[:300]}")
    got = W.read("configuration_gaps", [W.template_text()], problems, "configuration_gaps(the template as it is)")
    if got:
        problems.append(f"configuration_gaps over the template's example row gives {json.dumps(got, ensure_ascii=False)[:200]}")
    got = W.read("follow_up_gaps", [W.follow_up_entry()], problems, "follow_up_gaps(the entry with P109's block)")
    if got is not None:
        want = {"H1": "2", "H2": "1", "H3": "1"}
        if not isinstance(got, dict) or {k: str(got.get(k)) for k in want} != want:
            problems.append(f"follow_up_gaps gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not "
                            f"{json.dumps(want)} (as numbers)")
    old = V.entry_with_versions([("P01 · Lista", "unida", "#21", "1.0.0")])
    got = W.read("follow_up_gaps", [old], problems, "follow_up_gaps(an entry without the block)")
    if got is not None:
        problems.append(f"follow_up_gaps over an entry without the block gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not None")


def scenarios(inf):
    problems = []
    page_side(problems)
    readers(problems)
    inf.escenario("Los huecos, debajo", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
