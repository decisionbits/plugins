#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 5: arriba, lo que espera demasiado.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

5. Arriba, lo que espera demasiado. Dado un pull request de bot abierto hace más de 14 días, o una alerta abierta alta o
   crítica, entonces el aviso de arriba de Desarrollo lo dice en palabras simples («Un pull request de Dependabot espera
   desde hace 20 días: entra en la próxima versión») y la pestaña Proyecto lleva la misma línea que los demás
   pendientes. Lo demás no avisa.

How: kitIncompleto(p, dv, D.hoy) and the page of P91's complete kit (its follow-up two days before D.hoy), with «bots»
as follow_up_bots gives it for `muestra/portal`:
- its oldest bot pull request of 18 days at the follow-up (20 today): one more item, whose «falta» says «espera desde
  hace 20 días», «muestra/portal» and «próxima versión»; the «Desarrollo» tab's notice carries it, the «Proyecto» tab
  has P91's line «Kit incompleto · revísalo en Desarrollo», and step 7 of «Cómo se trabaja» carries data-aviso;
- an open alert «alta», and another «crítica»: one more item, whose «falta» says «alerta», the severity and
  «muestra/portal»; step 7 carries data-aviso;
- the oldest of 12 days (14 today), an alert «media», alerts not read, no bot pull request, or «bots» None: no item
  (kitIncompleto gives [] as P91's complete kit), no notice, and step 7 without data-aviso.
Usage, from the repository root: python3 -I tests/acceptance/P114_warns_what_waits.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P91_kit_notice as N  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402

REPO = "muestra/portal"
LINE = "Kit incompleto · revísalo en Desarrollo"


def bots(abiertos=0, dias=None, alertas=0, grave=None, motivo=None):
    return {"repos": [{"repo": REPO, "abiertos": abiertos, "mas_antiguo": 21 if abiertos else None, "dias": dias,
                       "alertas": alertas, "grave": grave, "alertas_motivo": motivo, "entraron": []}]}


def dv_with(b):
    d = W.dv_with()
    d["bots"] = b
    return d


WARN = [("a bot pull request of 20 days", bots(1, 18), ("espera desde hace 20 días", REPO, "próxima versión")),
        ("an alert «alta»", bots(alertas=1, grave="alta"), ("alerta", "alta", REPO)),
        ("an alert «crítica»", bots(alertas=2, grave="crítica"), ("alerta", "crítica", REPO))]
QUIET = [("a bot pull request of 14 days", bots(1, 12)), ("an alert «media»", bots(alertas=3, grave="media")),
         ("alerts not read", bots(motivo="Resource not accessible by integration", alertas=None)),
         ("nothing open", bots()), ("«bots» None", None)]


def step7(d, problems, what):
    h = W.page(d, problems)
    a = W.area(h, problems) if h is not None else None
    return W.step(a, "7", problems, what + ": ") if a is not None else None


def scenarios(rep):
    problems = []
    for what, b, words in WARN:
        d = dv_with(b)
        got = N.kit(d, problems)
        if got is None:
            continue
        hits = [x for x in got if all(w in x["falta"] for w in words)]
        if len(got) != 1 or len(hits) != 1:
            problems.append(f"{what}: kitIncompleto gives {[x['falta'] for x in got]}, not one item that says {words}")
        h = N.development_tab(d, problems)
        if h is not None:
            n, at, items = N.notice(h)
            if at < 0 or not any(all(w in P59.clean(li) for w in words) for li in items):
                problems.append(f"{what}: the «Desarrollo» tab's notice does not say {words}: {items}")
        h = N.project_tab(d, problems)
        if h is not None and LINE not in P59.text_of(h):
            problems.append(f"{what}: the «Proyecto» tab does not say «{LINE}»")
        st = step7(d, problems, what)
        if st is not None and not W.warned(st):
            problems.append(f"{what}: step 7 carries no data-aviso")
    for what, b in QUIET:
        d = dv_with(b)
        got = N.kit(d, problems)
        if got is not None and got:
            problems.append(f"{what}: kitIncompleto gives {[x['falta'] for x in got]}, not []")
        h = N.development_tab(d, problems)
        if h is not None and N.notice(h)[1] >= 0:
            problems.append(f"{what}: the «Desarrollo» tab has a notice")
        st = step7(d, problems, what)
        if st is not None and W.warned(st):
            problems.append(f"{what}: step 7 carries data-aviso")
    rep.escenario("Arriba, lo que espera demasiado", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
