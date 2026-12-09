#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 3: una muestra acotada.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

3. Una muestra acotada. Dados más de diez pull requests unidos desde esa fecha en un repositorio, entonces mira los
   diez últimos por fecha de unión y dice «10 de N»; con varios repositorios, diez de cada uno. Sin ninguno, dice
   «ningún pull request que medir». Si la lista no se leyó entera, lo dice, como R6. Si ninguno de los mirados pasa,
   dice «dentro del presupuesto» con el más lento y sus minutos.

How:
- end to end: twelve pull requests, #60 to #71, merged on 1 to 12 November (after --desde 2026-10-28); #60, the first
  merged, was updated last, so GitHub lists it first. #60 and #61 (the two oldest by merge date) take 20 minutes, #70
  takes 12, the others 4. collect_github.py gives «checks» to the ten newest by merge date and `null` with
  «fuera de la muestra» to #60 and #61, and never asks GitHub for the check runs of their head commits (contract,
  field 3); audit.py says «10 de 12», warns #70 with 12 minutes, and no line names 60 or 61 with 20 minutes;
- by hand: two repositories («Repositorios: muestra/portal, muestra/api»), with 12 and 11 merged pull requests: «10 de
  12» and «10 de 11»; none merged: «ningún pull request que medir»; the list not read whole («completo.prs» false, with
  its reason): a line that is not R6's says it («no se leyó entera» or the reason); three that do not pass, the slowest
  #52 with 7 minutes: one line with «dentro del presupuesto», 52 and 7.
Usage, from the repository root: python3 -I tests/acceptance/P107_bounded_sample.py (0 passes, 1 fails, 2 could not be
set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the fake GitHub, the data, the audit's runs)

NONE = "ningún pull request que medir"
TWO = [(A.PROYECTO_MD, "Repositorios: muestra/portal", "Repositorios: muestra/portal, muestra/api")]
CUT = "llegó al límite de 1 página"


def twelve():
    prs = []
    for k, n in enumerate(range(60, 72)):
        p = H.pr(n, f"P01 · Cambio {n}", f"2026-11-{k + 1:02d}T10:00:00Z")
        prs.append(p)
    prs[0]["updated_at"] = "2026-11-29T10:00:00Z"   # a late comment: listed first by update
    return prs


def slow_suite(n, minutes):
    return [H.run_("secretos", "09:00:00", "09:00:30", 600 + n), H.run_("pruebas", "09:00:00", f"09:{minutes:02d}:00", 600 + n)]


def many(data, numbers, repo=None, slow=None):
    """Hand-made data with those merged pull requests (merged in that order, 1 November on), the first two out of the
    sample as collect_github.py leaves them when there are more than ten."""
    d = H.with_checks(data, {}, keep=[])
    d["prs"] = [H.merged_pr(data, n, merged=f"2026-11-{k + 1:02d}T10:00:00Z") for k, n in enumerate(numbers)]
    out = len(numbers) - 10
    d = H.with_checks(d, {n: (None if k < out else H.suite_of((slow or {}).get(n, 240), 600 + n))
                          for k, n in enumerate(numbers)})
    if repo:
        d["repo"] = repo
    return d


def scenarios(rep):
    problems = []
    prs = twelve()
    runs = {H.head(n): slow_suite(n, 20) for n in (60, 61)}
    runs[H.head(70)] = slow_suite(70, 12)
    data, path, seen = H.collect(problems, H.github(prs, check_runs=runs))
    if data is not None:
        got = {p.get("number"): p for p in data.get("prs") or []}
        for n in range(60, 72):
            p = got.get(n)
            if p is None:
                problems.append(f"collect_github.py does not give #{n}, merged since 2026-10-28")
            elif n in (60, 61):
                if p.get("checks", "absent") is not None or p.get("checks_motivo") != "fuera de la muestra":
                    problems.append(f"#{n}, one of the two oldest by merge date, carries checks "
                                    f"{json.dumps(p.get('checks'), ensure_ascii=False)[:80]} and checks_motivo "
                                    f"{json.dumps(p.get('checks_motivo'), ensure_ascii=False)}, not null and «fuera de la muestra»")
            elif not isinstance(p.get("checks"), list):
                problems.append(f"#{n}, among the ten newest by merge date, carries no list of checks: "
                                f"{json.dumps(p.get('checks'), ensure_ascii=False)[:80]}")
        asked = [c for c in seen if "check-runs" in c]
        for n in (60, 61):
            if any(H.head(n) in c for c in asked):
                problems.append(f"collect_github.py asked GitHub for the check runs of #{n}, out of the sample")
        if not any(H.head(70) in c for c in asked):
            problems.append("collect_github.py did not ask GitHub for the check runs of #70's head commit")
        text = H.text_of(problems, path)
        if text:
            if "10 de 12" not in text:
                problems.append(f"with twelve merged pull requests the audit does not say «10 de 12»: {H.show(text)}")
            if not H.lines_with(text, H.number(70), H.number(12)):
                problems.append(f"#70 (12 minutes, inside the sample) is not warned with its 12 minutes: {H.show(text)}")
            for n in (60, 61):
                if H.lines_with(text, H.number(n), H.number(20)):
                    problems.append(f"the audit warns #{n}, out of the sample: {H.lines_with(text, H.number(n), H.number(20))[0][:160]}")
    b = H.base(problems)
    if b is not None:
        portal, api = many(b, list(range(60, 72))), many(b, list(range(80, 91)), repo="muestra/api")
        text = H.text_of(problems, [portal, api], changes=TWO)
        for want in ("10 de 12", "10 de 11"):
            if text and want not in text:
                problems.append(f"with two repositories of 12 and 11 merged pull requests, the audit does not say "
                                f"«{want}»: {H.show(text)}")
        empty = H.with_checks(b, {}, keep=[])
        text = H.text_of(problems, empty)
        if text and NONE not in text.lower():
            problems.append(f"without any merged pull request, the audit does not say «{NONE}»: {H.show(text)}")
        cut = H.with_checks(b, {})
        cut["completo"] = dict(cut.get("completo") or {}, prs=False)
        cut["completo_motivo"] = dict(cut.get("completo_motivo") or {}, prs=CUT)
        text = H.text_of(problems, cut)
        if text:
            outside_r6 = [l for l in text.splitlines() if not re.search(r"(?<![A-Za-z0-9])R6(?![0-9])", l)]
            if not any("no se leyó entera" in l.lower() or CUT in l for l in outside_r6):
                problems.append("with the list of pull requests not read whole, nothing but R6 says so: "
                                f"{H.show(text)}")
        within = H.with_checks(b, {52: H.suite_of(420, 801), 53: H.suite_of(300, 802), 54: H.suite_of(120, 803)},
                               keep=[52, 53, 54])
        text = H.text_of(problems, within)
        if text and not H.lines_with(text, H.WITHIN, H.number(52), H.number(7)):
            problems.append(f"with none over the budget, no line says «{H.WITHIN}» with the slowest, #52, and its 7 "
                            f"minutes: {H.show(text)}")
    rep.escenario("Una muestra acotada", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
