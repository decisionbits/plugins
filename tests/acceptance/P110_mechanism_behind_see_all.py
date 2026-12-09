#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 4: el mecanismo, detrás de «Ver todo».

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

4. El mecanismo, detrás de «Ver todo». Dado «Ver todo», entonces cada paso que bloquea enseña su mecanismo con las
   líneas de hoy y la fecha de cada una («Comprobado · fecha»): R1, R2, «pruebas antes que el código» y R3 en el paso 4;
   la línea de las reglas del repositorio en el 5; R5 en el 6. Un mecanismo «No se cumple» o «Sin comprobar» pone el
   aviso en la fila de su paso, también con «Ver todo» cerrado.

How: the page as P110_how_we_work_in_its_place.py runs it, all eight steps declared and both verification rows written,
with two repositories (`muestra/portal`, `muestra/api`), the follow-up of P91's complete kit (two days before D.hoy)
and, by case, what the configuration and the follow-up's rules say:
- all in order (every R1, R2, R3 and R5 «cumple · 2026-11-28», but R3 of `muestra/api` «no aplica»; the rules «al día»
  in both): with «Ver todo» closed, «Cómo se trabaja» has a button data-ver="pasos" and no element data-mecanismo in
  the whole tab, and steps 4, 5 and 6 carry no data-aviso; with it open (ver.pasos), step 4 holds, for each repository
  (an element data-repo inside the step), one data-mecanismo each of "R1", "R2", "pruebas" and "R3", step 5 one
  "reglas" and step 6 one "R5", and no step holds another's; each R… and «pruebas» says «Comprobado» and 2026-11-28
  (as written, as datetime="…" or as the page writes dates), but R3 of `muestra/api` («No aplica»); «reglas» has the
  follow-up's date and not «Sin comprobar»; still no data-aviso on 4, 5 and 6 («No aplica» is not a warning);
- R2 of `muestra/portal` «no cumple · 2026-11-20»: step 4 carries data-aviso with «Ver todo» closed and open, and steps 5
  and 6 do not; open, that R2 says «No se cumple» and 2026-11-20;
- R5 of `muestra/api` empty: step 6 carries data-aviso, closed and open, and step 4 does not; open, it says «Sin
  comprobar»;
- no rules read by the follow-up (`kit_repositorios` None): step 5 carries data-aviso, closed and open; open, «reglas»
  says «Sin comprobar».
Changed in 2.3.3 (P111, scenario 5, approved by Juanjo Jiménez-Alfaro on 2026-12-09): «Ver todo» is gone and the mechanism is
always in sight. «Closed» is the page with nothing open (ver {}), which must now hold the elements data-mecanismo and no
button data-ver="pasos"; «open» (ver.pasos) is the same page, and every other check stays as it was.
The mechanisms' sentences and who does each are today's (P93's) and are not checked again here.
Usage, from the repository root: python3 -I tests/acceptance/P110_mechanism_behind_see_all.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import re  # noqa: E402

REPOS = ["muestra/portal", "muestra/api"]
IN_STEP = {"4": ["R1", "R2", "pruebas", "R3"], "5": ["reglas"], "6": ["R5"]}
ALL = [k for ks in IN_STEP.values() for k in ks]


def config(**cells):
    """Both repositories' R1, R2, R3 and R5 met, R3 of muestra/api «no aplica»; cells {"portal_R2": "…"} change one."""
    c = {r: {k: W.OK for k in ("R1", "R2", "R3", "R5")} for r in REPOS}
    c["muestra/api"]["R3"] = "no aplica"
    for k, v in cells.items():
        repo, row = k.split("_")
        c["muestra/" + repo][row] = v
    return c


def dv(rules=True, **cells):
    return W.dv_with(repositorios=list(REPOS), configuracion_repos=config(**cells),
                     kit_repositorios=[{"repo": r, "reglas": "al día"} for r in REPOS] if rules else None)


def both(d, problems, what):
    """(closed area, open area), each None when it could not be read."""
    out = []
    for see in (False, True):
        h = W.page(d, problems, see_all=see)
        out.append((h, W.area(h, problems) if h is not None else None))
    return out


def mechanism(a, n, repo, key, problems, what):
    st = W.step(a, n, problems, what + ": ")
    if st is None:
        return None
    r, at = W.element(st, "data-repo", repo)
    if at < 0:
        problems.append(f"{what}: step {n} has no element data-repo=\"{repo}\"")
        return None
    el, at = W.element(r, "data-mecanismo", key)
    if at < 0:
        problems.append(f"{what}: step {n} has no data-mecanismo=\"{key}\" for {repo}")
        return None
    return el


def warnings(a, steps, problems, what):
    for n in ("4", "5", "6"):
        st = W.step(a, n, problems, what + ": ")
        if st is not None and W.warned(st) != (n in steps):
            problems.append(f"{what}: step {n} {'has no' if n in steps else 'has a'} data-aviso")


def scenarios(inf):
    problems = []
    seg = W.dv_with()["fuentes"]["seguimiento"]["fecha"]
    what = "all in order"
    (hc, ac), (ho, ao) = both(dv(), problems, what)
    if ac is not None:
        # 2.3.3 (P111, scenario 5): no «Ver todo», and the mechanism in sight with nothing open
        if re.search(r"\sdata-ver\s*=\s*[\"']pasos[\"']", ac):
            problems.append(f"{what}: «{W.TITLE}» still has the button data-ver=\"pasos\" («Ver todo»)")
        if not re.search(r"\sdata-mecanismo\b", hc):
            problems.append(f"{what}: with nothing open the tab has no elements data-mecanismo")
        warnings(ac, (), problems, what + ", closed")
    if ao is not None:
        warnings(ao, (), problems, what + ", open")
        for n, keys in IN_STEP.items():
            st = W.step(ao, n, problems, what + ": ")
            if st is not None:
                got = re.findall(r"\sdata-mecanismo\s*=\s*[\"']([^\"']+)[\"']", st)
                want = [k for r in REPOS for k in keys]
                if sorted(got) != sorted(want):
                    problems.append(f"{what}: step {n} holds the mechanisms {got}, not {keys} once per repository")
            for repo in REPOS:
                for k in keys:
                    el = mechanism(ao, n, repo, k, problems, what)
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
            ("R2 of muestra/portal not met", dv(portal_R2="no cumple · 2026-11-20"), "4", "muestra/portal", "R2",
             "No se cumple", "2026-11-20"),
            ("R5 of muestra/api empty", dv(api_R5=""), "6", "muestra/api", "R5", "Sin comprobar", None),
            ("no rules read by the follow-up", dv(rules=False), "5", "muestra/portal", "reglas", "Sin comprobar", None)):
        (hc, ac), (ho, ao) = both(d, problems, what)
        if ac is not None:
            warnings(ac, (n,), problems, what + ", «Ver todo» closed")
            if not re.search(r"\sdata-mecanismo\b", hc):
                problems.append(f"{what}: with nothing open the tab has no elements data-mecanismo")
        if ao is not None:
            warnings(ao, (n,), problems, what + ", «Ver todo» open")
            el = mechanism(ao, n, repo, key, problems, what)
            if el is not None and (says not in W.text(el) or (date and not W.has_date(el, date))):
                problems.append(f"{what}: {key} of {repo} says «{W.text(el)[:160]}», not «{says}{' · ' + date if date else ''}»")
    inf.escenario("El mecanismo, detrás de «Ver todo»", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
