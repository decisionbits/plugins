#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 9: la verificación en la tarjeta.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

9. La verificación en la tarjeta. Dada la tarjeta de una pieza, entonces dice su verificación como la leyó el
   seguimiento (P109), entre «Escenarios» y «Pull request». «sin verificación» sale neutra, sin color de aviso; «no
   pasa» y «no se pudo verificar» sin hueco, en el color del aviso. Sin la columna en el seguimiento, o con «—», la
   tarjeta no dice nada.

How, from two places:
- the card, tarjetaPieza(dv, "P04") run with node as P92 and P97 run it, over P91's complete kit with P04 carrying 3
  approved scenarios, its pull request (https://github.com/muestra/portal/pull/24) and, by case, its «verificacion»:
  - «verificada», «verificada en otro commit», «sin verificación», and «no se pudo verificar · H2» with a gap H2 in
    `dv.huecos` that expires on 2099-12-31: the card has <dt>Verificación</dt> after <dt>Escenarios</dt> and before
    <dt>Pull request</dt>, followed by a <dd data-verificacion> that says the cell as written, without data-aviso;
  - «no pasa · 2, 4», «no se pudo verificar · el entorno de prueba no arrancó», «no se pudo verificar · H1» with H1
    expired on 2020-01-01, and «no se pudo verificar · H2» with `dv.huecos` None: the same, with data-aviso on the
    <dd>;
  - «—», and without the key: no <dt>Verificación</dt> and no data-verificacion; the other <dt> stay.
  The gaps' dates are far from any today, so the card's «today» (D.hoy or the computer's) does not change the result.
- the reader, context_core.dev_view.follow_up_verifications(text) over the entry follow_up.py saves with P109's data
  gives P01 «no se pudo verificar · H1», P04 «no se pudo verificar · H2» and P07 «no se pudo verificar · el entorno de
  prueba no arrancó», and {} over an entry without the column.
Usage, from the repository root: python3 -I tests/acceptance/P110_verification_on_the_card.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (an entry without the column)
import json, re  # noqa: E402

PID = "P04"
PR = "https://github.com/muestra/portal/pull/24"
FAR = [{"id": "H2", "hueco": "El pago real", "cubre": "El modo de prueba del proveedor", "vence": "2099-12-31", "acepto": "Ana Pérez"}]
OLD = [{"id": "H1", "hueco": "El correo", "cubre": "Un buzón de prueba", "vence": "2020-01-01", "acepto": "Ana Pérez"}]
NEUTRAL = (("verificada", None), ("verificada en otro commit", None), ("sin verificación", None),
           ("no se pudo verificar · H2", FAR))
WARNING = (("no pasa · 2, 4", None), ("no se pudo verificar · el entorno de prueba no arrancó", None),
           ("no se pudo verificar · H1", OLD + FAR), ("no se pudo verificar · H2", None))


def dv_for(verification="drop", gaps=None):
    dv = W.dv_with(huecos=gaps)
    z = next(x for x in dv["plan"]["piezas"] if x["id"] == PID)
    z["escenarios_aprobados"], z["pr"] = 3, PR
    if verification != "drop":
        z["verificacion"] = verification
    return dv


def dt(c, name):
    m = re.search(r"<dt\b[^>]*>\s*" + re.escape(name) + r"\s*</dt\s*>", c)
    return m.start() if m else -1


def card_side(problems):
    for cases, warn in ((NEUTRAL, False), (WARNING, True)):
        for v, gaps in cases:
            what = f"«{v}»" + (f" with the gaps {[g['id'] + ' ' + g['vence'] for g in gaps]}" if gaps else " without gaps")
            c = W.card(dv_for(v, gaps), PID, problems)
            if c is None:
                continue
            esc, ver, pr = dt(c, "Escenarios"), dt(c, "Verificación"), dt(c, "Pull request")
            if esc < 0 or pr < 0:
                problems.append(f"{what}: the card has no <dt>Escenarios</dt> or <dt>Pull request</dt>: {W.text(c)[:200]}")
                continue
            if ver < 0:
                problems.append(f"{what}: the card has no <dt>Verificación</dt>")
                continue
            if not esc < ver < pr:
                problems.append(f"{what}: <dt>Verificación</dt> is not between «Escenarios» and «Pull request»")
            dd, at = W.element(c, "data-verificacion")
            if at < 0:
                problems.append(f"{what}: the card has no element data-verificacion")
                continue
            if not dd.lower().startswith("<dd") or not ver < at < pr:
                problems.append(f"{what}: data-verificacion is not the <dd> after <dt>Verificación</dt>")
            if v not in W.text(dd):
                problems.append(f"{what}: the card says «{W.text(dd)[:160]}», not «{v}» as the follow-up read it")
            if W.warned(dd) != warn:
                problems.append(f"{what}: the verification {'has no' if warn else 'has a'} data-aviso")
    for what, v in (("«—»", "—"), ("without the key", "drop")):
        c = W.card(dv_for(v), PID, problems)
        if c is None:
            continue
        if dt(c, "Verificación") >= 0 or re.search(r"\sdata-verificacion\b", c):
            problems.append(f"{what}: the card says something of the verification")
        if dt(c, "Escenarios") < 0 or dt(c, "Pull request") < 0:
            problems.append(f"{what}: the card lost «Escenarios» or «Pull request»")


def reader(problems):
    got = W.read("follow_up_verifications", [W.follow_up_entry()], problems, "follow_up_verifications(the entry with the column)")
    if got is not None:
        want = {"P01": "no se pudo verificar · H1", "P04": "no se pudo verificar · H2",
                "P07": "no se pudo verificar · el entorno de prueba no arrancó"}
        if not isinstance(got, dict) or {k: got.get(k) for k in want} != want:
            problems.append(f"follow_up_verifications gives {json.dumps(got, ensure_ascii=False, default=str)[:300]}, "
                            f"not {json.dumps(want, ensure_ascii=False)}")
    old = V.entry_with_versions([("P01 · Lista", "unida", "#21", "1.0.0")])
    got = W.read("follow_up_verifications", [old], problems, "follow_up_verifications(an entry without the column)")
    if got is not None and got != {}:
        problems.append(f"follow_up_verifications over an entry without the column gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not {{}}")


def scenarios(inf):
    problems = []
    card_side(problems)
    reader(problems)
    inf.escenario("La verificación en la tarjeta", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
