#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 8: los evals sobre main, cada lunes de madrugada.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied),
the weekly run on Monday early morning:

8. Dado `evals.yml`, entonces corre además los 22 sobre main una vez por semana, el lunes de madrugada, y su resumen
   queda como comentario en un solo issue del repositorio; un fallo ahí se trata como el escenario 6. Es un cambio del
   kit que da al workflow permiso de escribir issues.

How (the workflow's text, and parsed with PyYAML when it is installed): `.github/workflows/evals.yml` keeps its two
triggers and adds `schedule:` with one `cron` on Monday (day of the week 1 or MON) between 06:00 and 11:59 UTC (midnight
to 6 in Mexico City, UTC-6: «de madrugada»); the job's `if:` lets the schedule through; outside `on:`, a step tells the
scheduled run apart (`schedule`) and runs every scenario (run.py without a list, or all of them); its summary goes with
`gh issue comment` (or the API's issue comments) to one issue: if the workflow creates an issue, it first looks for it
(`gh issue list`); `issues: write` is granted at a job's `permissions:`, not at the workflow's top level, and nothing is
`write-all`. `tests/evals/README.md` or `SUMMARY.md` says the weekly run, and that a failure there is treated as a
failing eval (not run again until it passes, scenario 6).
Usage, from the repository root: python3 -I tests/acceptance/P130_weekly_run.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402


def monday_early(cron):
    f = cron.split()
    if len(f) != 5:
        return False
    minute, hour, dom, month, dow = f
    if dom != "*" or month != "*" or dow.upper() not in ("1", "MON"):
        return False
    return hour.isdigit() and 6 <= int(hour) <= 11 and minute.isdigit()


def top_level(text, key):
    """The block of a top-level key («permissions:»), up to the next top-level key."""
    m = re.search(rf"^{key}:[^\n]*\n((?:[ \t]+[^\n]*\n|\s*\n)*)", text or "", re.M)
    return (m.group(0) if m else "")


def scenarios(rep):
    t = S.read(S.EVALS_YML)
    problems = []
    on = top_level(t, "on")
    crons = re.findall(r"cron:\s*['\"]([^'\"]+)['\"]", on)
    if "schedule:" not in on or not crons:
        problems.append("evals.yml has no «schedule:» with a «cron» in «on:»")
    elif not any(monday_early(c) for c in crons):
        problems.append(f"no cron of evals.yml is Monday between 06:00 and 11:59 UTC (de madrugada in Mexico City): {crons}")
    for trigger in ("pull_request:", "workflow_dispatch:"):
        if trigger not in on:
            problems.append(f"evals.yml lost its trigger «{trigger}»")
    rest = t.replace(on, "", 1)
    ifs = re.findall(r"^    if:\s*(.+)$", rest, re.M)   # the jobs' «if:»
    if ifs and not all("schedule" in i for i in ifs):
        problems.append(f"a job's «if:» does not let the schedule through: {ifs}")
    if "schedule" not in rest:
        problems.append("no step of evals.yml tells the scheduled run apart («schedule»)")
    elif not S.near(rest, r"schedule", r"\ball\b|todos|scenarios/\*|ls tests/evals/scenarios|run\.py\"?\s*(--|$|\n)", span=900):
        problems.append("evals.yml does not say that the scheduled run runs every scenario")
    if not re.search(r"gh issue comment|issues/[^\s/]+/comments", rest):
        problems.append("no step of evals.yml leaves the summary as a comment on an issue (gh issue comment)")
    if re.search(r"gh issue create", rest) and not re.search(r"gh issue list", rest):
        problems.append("evals.yml creates an issue without looking for the one it already has: the summaries would not "
                        "stay on one issue")
    top = top_level(t, "permissions")
    if re.search(r"issues:\s*write", top):
        problems.append("evals.yml grants «issues: write» at its top level, to every job, not only where it is needed")
    if not re.search(r"^\s{4,}issues:\s*write", rest, re.M) or re.search(r"^\s{4,}issues:\s*write", top, re.M):
        problems.append("no job of evals.yml gets «issues: write» in its own «permissions:»")
    if re.search(r"write-all", t):
        problems.append("evals.yml uses «write-all»")
    try:
        import yaml
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            d = yaml.safe_load(t)
        except yaml.YAMLError as e:
            problems.append(f"evals.yml is not valid YAML: {str(e)[:160]}")
        else:
            trig = d.get("on", d.get(True)) or {}   # PyYAML reads the key «on» as True
            sched = trig.get("schedule") if isinstance(trig, dict) else None
            if not (isinstance(sched, list) and any(isinstance(s, dict) and monday_early(str(s.get("cron", ""))) for s in sched)):
                problems.append("parsed, evals.yml's on.schedule has no cron on Monday de madrugada")
            if "issues" in (d.get("permissions") or {}):
                problems.append("parsed, evals.yml's top-level permissions name «issues»")
            if not any((j.get("permissions") or {}).get("issues") == "write" for j in (d.get("jobs") or {}).values()
                       if isinstance(j, dict) and isinstance(j.get("permissions"), dict)):
                problems.append("parsed, no job of evals.yml has «issues: write» in its permissions")
    docs = S.read(S.EVALS_README) + "\n" + S.read(S.EVALS_SUMMARY)
    if not S.near(docs, r"every week|weekly|each week|cada semana|Monday|lunes", r"\bmain\b", r"issue"):
        problems.append("neither tests/evals/README.md nor SUMMARY.md says the weekly run on main, with its summary on an issue")
    elif not S.near(docs, r"every week|weekly|each week|cada semana|Monday|lunes",
                    r"(not|never) (be )?(re-?run|run again|repeated)|scenario 6|as any failing eval|like any (other )?failing eval|stale|flicker"):
        problems.append("neither README.md nor SUMMARY.md of the evals says a failure of the weekly run is treated as a "
                        "failing eval (scenario 6)")
    rep.escenario("8 · Los evals sobre main, cada lunes de madrugada", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
