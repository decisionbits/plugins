#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 6: los pasos 5 y 6 con lo de hoy.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

6. Los pasos 5 y 6 con lo de hoy. Dadas las filas «Dónde corre» y «Al unir», entonces lo que hoy sale como «Antes de tu
   sí se prueba en» y «Cuando aceptas» sale en «Cómo se hace» de los pasos 5 y 6. Una de ellas vacía o entre corchetes
   deja su paso «sin declarar», aunque su «Estado» diga declarado.

How: the page as P110_how_we_work_in_its_place.py runs it, all eight steps «declarado · 2026-11-20» and the
repository's mechanisms in order, with `dv.verificacion` written by hand:
- both rows written: step 5's data-col="como" has the row «Dónde corre» and step 6's the row «Al unir», neither step
  carries data-aviso nor says «sin declarar»; the tab has no element data-linea and no <dl class="camino">;
- «Dónde corre» "" (empty, or in brackets, which the reader gives as ""): step 5 says «sin declarar» in its
  data-col="estado", carries data-aviso and comes first; step 6 does not;
- «Al unir» "": the same for step 6, not for step 5;
- `verificacion` None: both steps «sin declarar», with data-aviso, first (5, 6, then the rest);
and the reader keeps reading the brackets as empty: context_core.dev_view.configuration_verification over the kit's
template as it is gives both rows "" (as today, P93).
Added, beyond the scenario: what the rows say is data: a «<script>» in «Dónde corre» comes out escaped.
Usage, from the repository root: python3 -I tests/acceptance/P110_steps_five_and_six.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import json, re  # noqa: E402


def check(v, empty, problems, what):
    """empty: the steps («5», «6») that must be «sin declarar»."""
    h = W.page(W.dv_with(verificacion=v), problems)
    a = W.area(h, problems) if h is not None else None
    if h is not None:
        if re.search(r"\sdata-linea\b", h):
            problems.append(f"{what}: the tab still has elements data-linea")
        if re.search(r"<dl\b[^>]*\bclass\s*=\s*[\"'][^\"']*\bcamino\b", h):
            problems.append(f"{what}: the tab still has the <dl class=\"camino\">")
    if a is None:
        return
    for n, row, value in (("5", "Dónde corre", (v or {}).get("donde_corre")), ("6", "Al unir", (v or {}).get("al_unir"))):
        st = W.step(a, n, problems, what + ": ")
        if st is None:
            continue
        como, estado = W.col(st, "como") or "", W.col(st, "estado") or ""
        if n in empty:
            if W.NOT_DECLARED not in estado:
                problems.append(f"{what}: step {n}'s «estado» is «{estado}», not «{W.NOT_DECLARED}» (its «{row}» is empty)")
            if not W.warned(st):
                problems.append(f"{what}: step {n}, «sin declarar», has no data-aviso")
        else:
            if value and value not in como:
                problems.append(f"{what}: step {n}'s «Cómo se hace» is «{como[:200]}», without «{row}»: «{value}»")
            if W.NOT_DECLARED in estado or W.warned(st):
                problems.append(f"{what}: step {n}, with «{row}» written and declared, is «sin declarar» or a warning")
    order = W.steps_order(a)
    want = sorted(empty) + [x for x in map(str, range(1, 9)) if x not in empty]
    if sorted(order) == [str(x) for x in range(1, 9)] and order != want:
        problems.append(f"{what}: the steps come in the order {order}, not {want}")


def scenarios(inf):
    problems = []
    check({"donde_corre": W.WHERE, "al_unir": W.ON_MERGE}, (), problems, "both rows written")
    check({"donde_corre": "", "al_unir": W.ON_MERGE}, ("5",), problems, "«Dónde corre» empty")
    check({"donde_corre": W.WHERE, "al_unir": ""}, ("6",), problems, "«Al unir» empty")
    check(None, ("5", "6"), problems, "verificacion None")
    got = W.read("configuration_verification", [W.template_text()], problems, "configuration_verification(the template)")
    if got is not None and got != {"donde_corre": "", "al_unir": ""}:
        problems.append(f"configuration_verification over the template gives {json.dumps(got, ensure_ascii=False)[:200]}, "
                        "not both rows \"\"")
    inf.escenario("Los pasos 5 y 6 con lo de hoy", problems)
    problems = []
    h = W.page(W.dv_with(verificacion={"donde_corre": "<script>alert(1)</script>", "al_unir": W.ON_MERGE}), problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None and "<script" in a:
        problems.append(f"«{W.TITLE}» carries a <script> from «Dónde corre», not escaped")
    inf.escenario("Añadido: lo que dicen «Dónde corre» y «Al unir» se escapa", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
