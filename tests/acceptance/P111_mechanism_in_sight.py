#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 5 (esencial): el mecanismo, siempre a
la vista.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

5. El mecanismo, siempre a la vista (esencial). Dados los pasos 4, 5 y 6, entonces su mecanismo por repositorio sale
   dentro de su fila sin pulsar nada, y «Ver todo» desaparece de la sección. Lo que hoy avisa en la fila sigue avisando
   igual.

How: the page as P110 runs it with nothing open (ver = {tab: "desarrollo"}), over P110_mechanism_behind_see_all.py's
data (two repositories, `muestra/portal` and `muestra/api`, R3 of api «no aplica»):
- all in order: inside each step, per repository (data-repo), exactly the mechanisms P110 asked with «Ver todo» open:
  R1, R2, «pruebas» and R3 in step 4; «reglas» in 5; R5 in 6; and P114's «bots» and «alertas» in 7; each R… and
  «pruebas» says «Comprobado» and 2026-11-28 (R3 of api «No aplica»), «reglas» the follow-up's date; no button
  data-ver="pasos" in the tab; steps 4, 5 and 6 carry no data-aviso;
- R2 of portal «no cumple · 2026-11-20»: step 4 warned (data-aviso), 5 and 6 not; that R2 says «No se cumple» and its
  date; R5 of api empty: step 6 warned, its R5 «Sin comprobar»; no rules read by the follow-up: step 5 warned, «reglas»
  «Sin comprobar»: P110 scenario 4's cases, now with nothing open.
Usage, from the repository root: python3 -I tests/acceptance/P111_mechanism_in_sight.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P110_mechanism_behind_see_all as M  # noqa: E402
import re  # noqa: E402

IN_STEP = dict(M.IN_STEP, **{"7": ["bots", "alertas"]})


def closed(d, problems, what):
    """(the tab, «Cómo se trabaja») with nothing open, or (None, None)."""
    h = W.page(d, problems)
    if h is None:
        return None, None
    return h, W.area(h, problems)


def scenarios(inf):
    problems = []
    seg = W.dv_with()["fuentes"]["seguimiento"]["fecha"]
    what = "all in order, nothing open"
    h, a = closed(M.dv(), problems, what)
    if h is not None and re.search(r"\sdata-ver\s*=\s*[\"']pasos[\"']", h):
        problems.append(f"{what}: the tab still has the button data-ver=\"pasos\" («Ver todo»)")
    if a is not None:
        M.warnings(a, (), problems, what)
        for n, keys in IN_STEP.items():
            st = W.step(a, n, problems, what + ": ")
            if st is None:
                continue
            got = re.findall(r"\sdata-mecanismo\s*=\s*[\"']([^\"']+)[\"']", st)
            want = [k for r in M.REPOS for k in keys]
            if sorted(got) != sorted(want):
                problems.append(f"{what}: step {n} holds the mechanisms {got}, not {keys} once per repository")
            if n == "7":
                continue
            for repo in M.REPOS:
                for k in keys:
                    el = M.mechanism(a, n, repo, k, problems, what)
                    if el is None:
                        continue
                    t = W.text(el)
                    if k == "reglas":
                        if "Sin comprobar" in t or not W.has_date(el, seg):
                            problems.append(f"{what}: the rules of {repo} say «{t[:160]}», not today's line with {seg}")
                    elif repo == "muestra/api" and k == "R3":
                        if "No aplica" not in t:
                            problems.append(f"{what}: R3 of {repo} says «{t[:160]}», not «No aplica»")
                    elif "Comprobado" not in t or not W.has_date(el, "2026-11-28"):
                        problems.append(f"{what}: {k} of {repo} says «{t[:160]}», not «Comprobado · 2026-11-28»")
    for what, d, n, repo, key, says, date in (
            ("R2 of muestra/portal not met", M.dv(portal_R2="no cumple · 2026-11-20"), "4", "muestra/portal", "R2",
             "No se cumple", "2026-11-20"),
            ("R5 of muestra/api empty", M.dv(api_R5=""), "6", "muestra/api", "R5", "Sin comprobar", None),
            ("no rules read by the follow-up", M.dv(rules=False), "5", "muestra/portal", "reglas", "Sin comprobar", None)):
        h, a = closed(d, problems, what)
        if a is None:
            continue
        M.warnings(a, (n,), problems, what + ", nothing open")
        el = M.mechanism(a, n, repo, key, problems, what + ", nothing open")
        if el is not None and (says not in W.text(el) or (date and not W.has_date(el, date))):
            problems.append(f"{what}: {key} of {repo} says «{W.text(el)[:160]}», not «{says}{' · ' + date if date else ''}»")
    inf.escenario("El mecanismo, siempre a la vista (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
