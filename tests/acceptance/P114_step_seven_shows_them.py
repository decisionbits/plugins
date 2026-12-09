#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 4: el paso 7 los muestra.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

4. El paso 7 los muestra. Dado el seguimiento con el bloque, cuando se abre la pestaña Desarrollo, entonces el paso 7 de
   «Cómo se trabaja» lleva, como los pasos 4 a 6, dos líneas por repositorio: «Pull requests de bots que esperan» y
   «Alertas de seguridad abiertas», con lo que dice el seguimiento, su fecha y un enlace a cada lista en GitHub. Con una
   entrada anterior sin el bloque, dice «sin comprobar» con la frase para pedir el seguimiento.

How: the reader context_core.dev_view.follow_up_bots over the entry follow_up.py saves (`muestra/portal` with two bot
pull requests open, the oldest #21 of 9 days, and two alerts, medium and high; `muestra/api` with none and its alerts
refused with 403) gives {"repos": [...]} with, per repository in order, "repo", "abiertos", "mas_antiguo", "dias",
"alertas", "grave" and "alertas_motivo" (2, 21, 9, 2, "alta", None for portal; 0, None, None, None, None and the reason
for api); over an entry without the block, None. Then the page as P110 runs it, with «Ver todo» open, two repositories
and «bots» that reader's answer: step 7 holds, for each repository (data-repo), one data-mecanismo="bots" that says
«Pull requests de bots que esperan» and one data-mecanismo="alertas" that says «Alertas de seguridad abiertas», each with
the follow-up's date and a link (href) to https://github.com/<repo>/pulls… and https://github.com/<repo>/security/dependabot
respectively; portal's say «#21» and «alta», api's «ninguno» and «Sin comprobar». With nothing open
(2.3.3, P111, scenario 5, approved by Juanjo Jiménez-Alfaro on 2026-12-09: «Ver todo» is gone), the same
data-mecanismo="bots" is there; before 2.3.3, none. With «bots» None, both lines of each repository say «Sin comprobar», «Cómo se trabaja» gives the
sentence «haz el seguimiento de ventas/portal», and step 7 carries no data-aviso.
Usage, from the repository root: python3 -I tests/acceptance/P114_step_seven_shows_them.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P110_mechanism_behind_see_all as M  # noqa: E402
import P114_follow_up_lists_them as B  # noqa: E402
import P114_security_alerts as A  # noqa: E402
import P97_row_in_the_base as R  # noqa: E402
import re  # noqa: E402

KEYS = ("repo", "abiertos", "mas_antiguo", "dias", "alertas", "grave")
PORTAL = {"repo": "muestra/portal", "abiertos": 2, "mas_antiguo": 21, "dias": 9, "alertas": 2, "grave": "alta"}
API = {"repo": "muestra/api", "abiertos": 0, "mas_antiguo": None, "dias": None, "alertas": None, "grave": None}
ASK = "haz el seguimiento de ventas/portal"


def bots_of(problems):
    """follow_up_bots over the entry of portal + api; None with the reason."""
    f = V.reader("follow_up_bots", problems)
    if f is None:
        return None
    repos = {"muestra/portal": B.repository("muestra/portal", B.PORTAL_PULLS, alerts=[A.alert("medium"), A.alert("high")]),
             "muestra/api": B.repository("muestra/api", alerts=K.Refusal(403, "Resource not accessible by integration"))}
    rc, out, text, gh = B.run(repos)
    if not B.saved("portal and api", rc, out, text, problems):
        return None
    got = V.call(f, [text], problems, "follow_up_bots(the entry)")
    if not isinstance(got, dict) or not isinstance(got.get("repos"), list) or len(got["repos"]) != 2:
        problems.append(f"follow_up_bots gives {got}, not {{\"repos\": [two repositories]}}")
        return None
    for want, r in zip((PORTAL, API), got["repos"]):
        mine = {k: r.get(k) for k in KEYS}
        if mine != want:
            problems.append(f"follow_up_bots gives {mine} for {want['repo']}, not {want}")
    if got["repos"][0].get("alertas_motivo") is not None or not str(got["repos"][1].get("alertas_motivo") or "").strip():
        problems.append(f"«alertas_motivo» is {got['repos'][0].get('alertas_motivo')!r} for portal and "
                        f"{got['repos'][1].get('alertas_motivo')!r} for api, not None and the reason")
    old = V.call(f, [R.entry(R.ROWS, [R.PORTAL])], problems, "follow_up_bots(an entry without the block)")
    if old is not None:
        problems.append(f"follow_up_bots over an entry without the block gives {old}, not None")
    return got


def line(a, repo, key, problems, what):
    return M.mechanism(a, "7", repo, key, problems, what)


def href(el, start):
    return any(h.startswith(start) for h in re.findall(r"\shref\s*=\s*[\"']([^\"']+)[\"']", el or ""))


def scenarios(rep):
    problems = []
    bots = bots_of(problems)
    seg = W.dv_with()["fuentes"]["seguimiento"]["fecha"]
    if bots is not None:
        d = M.dv()
        d["bots"] = bots
        (hc, ac), (ho, ao) = M.both(d, problems, "with the block")
        # 2.3.3 (P111, scenario 5): the mechanism is always in sight, with nothing open too
        if hc is not None and not re.search(r"\sdata-mecanismo\s*=\s*[\"']bots[\"']", hc):
            problems.append("with nothing open step 7 has no data-mecanismo=\"bots\"")
        if ao is not None:
            for repo, says in (("muestra/portal", ("#21", "alta")), ("muestra/api", ("ninguno", "Sin comprobar"))):
                for key, title, link, word in (("bots", "Pull requests de bots que esperan", f"https://github.com/{repo}/pulls", says[0]),
                                               ("alertas", "Alertas de seguridad abiertas", f"https://github.com/{repo}/security/dependabot", says[1])):
                    el = line(ao, repo, key, problems, "with the block")
                    if el is None:
                        continue
                    t = W.text(el)
                    if title not in t or word not in t:
                        problems.append(f"the line «{key}» of {repo} says «{t[:200]}», without «{title}» or «{word}»")
                    if not W.has_date(el, seg):
                        problems.append(f"the line «{key}» of {repo} does not carry the follow-up's date {seg}")
                    if not href(el, link):
                        problems.append(f"the line «{key}» of {repo} has no link to {link}…")
    d = M.dv()
    d["bots"] = None
    (hc, ac), (ho, ao) = M.both(d, problems, "without the block")
    if ao is not None:
        for repo in M.REPOS:
            for key in ("bots", "alertas"):
                el = line(ao, repo, key, problems, "without the block")
                if el is not None and "Sin comprobar" not in W.text(el):
                    problems.append(f"without the block, the line «{key}» of {repo} says «{W.text(el)[:160]}», not «Sin comprobar»")
        if ASK not in W.text(ao):
            problems.append(f"without the block, «{W.TITLE}» does not give the sentence «{ASK}»")
    for a in (ac, ao):
        st = W.step(a, "7", problems, "without the block: ") if a is not None else None
        if st is not None and W.warned(st):
            problems.append("without the block, step 7 carries data-aviso: «sin comprobar» does not warn")
    rep.escenario("El paso 7 los muestra", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
