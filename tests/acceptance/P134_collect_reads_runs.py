#!/usr/bin/env python3
"""P134 · Etapa, presupuesto y la medida de la auditoría · scenario 3 and the collector's half of 7.

Approved by Juanjo Jiménez-Alfaro on 2026-12-16 with decision decisionbits-product/plugin#2026-12-16, in
decisionbits-product/plugin/taller/escenarios-F26.md:

3. (esencial) Given a repository with pull requests merged since the last audit, when `collect_github.py --auditoria`
   runs, then it reads, for each one in the sample:
   - all its GitHub Actions runs and their jobs, with every attempt (each re-run counts), not only the last commit's
     checks;
   - the last time it was marked ready;
   - main's run of its merge commit, or that it had none because another replaced it («sin corrida: la sustituyó
     <commit>», never red).
7. (the collector's half) A pull request whose files are only Markdown outside the acceptance folder, or whose only
   change is the project's own version in its manifest and, if there is one, the project's own entry in its lock file
   (`uv.lock`, `package-lock.json`), is «trivial».

The collector's contract (what the audit reads; P134_audit_measure.py builds the same by hand), per sampled pull
request:
- «corridas»: [{"id", "workflow" (the run's path), "evento", "head_sha", "intentos", "conclusion", "creada",
  "actualizada", "nivel" («borrador», «listo», «main» or null: the annotation «Nivel» of the run's jobs), "trabajos":
  [{"nombre", "intento", "started_at", "completed_at", "conclusion", "propio" (a self-hosted runner)}]}], the runs of
  its head branch with event pull_request; null with «corridas_motivo» when GitHub refuses them; «corridas_completo»
  false when a list was cut.
- «listo_en»: the last «ready_for_review» of its events, or its creation when it never was a draft; null with
  «listo_motivo» when the events cannot be read.
- «main»: {"id", "conclusion"} of the push run of its merge commit with jobs, or {"sin_corrida": "la sustituyó
  <7 characters of the commit>"} when that commit's run was cancelled without jobs or is missing and a later main run
  ran; null with «main_motivo» otherwise.
- «trivial»: true or false (from the files and their patches, which the collector already reads).

How: end to end, `collect_github.py muestra/portal --desde 2026-10-28 --auditoria` against P107's fake GitHub,
extended here with GitHub Actions' runs (`actions/runs`, filtered by branch, event and head_sha), their jobs
(`actions/runs/<id>/jobs`, every attempt only with `filter=all`), the check runs' annotations
(`check-runs/<id>/annotations`), a pull request's events (`issues/<n>/events`) and the files' patches.
This file also holds what P134_audit_measure.py shares.
Usage, from the repository root: python3 -I tests/acceptance/P134_collect_reads_runs.py (0 passes, 1 fails, 2 not set
up).
"""
import copy, json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (extends P07's fake gh first)

CONTROL = ".github/workflows/pruebas-aceptacion.yml"
_ANCHOR = H._ANCHOR
_EXTRA = r'''
m134 = re.match(r"actions/runs$", rest)
if m134 and "corridas" in D:
    rs = D["corridas"]
    if isinstance(rs, int):
        error(rs, {403: "Resource not accessible by integration"}.get(rs, "Error"))
    sel = [r for r in rs if q.get("branch", r["head_branch"]) == r["head_branch"]
           and q.get("event", r["event"]) == r["event"] and q.get("head_sha", r["head_sha"]) == r["head_sha"]]
    reply(0, {"total_count": len(sel), "workflow_runs": paged(sel)})
m134 = re.match(r"actions/runs/(\d+)/jobs$", rest)
if m134 and "trabajos" in D:
    js = D["trabajos"].get(m134.group(1), [])
    if isinstance(js, int):
        error(js, "Error")
    run = next((r for r in D.get("corridas") or [] if str(r["id"]) == m134.group(1)), {})
    if q.get("filter") != "all":
        js = [j for j in js if j["run_attempt"] == run.get("run_attempt", 1)]
    reply(0, {"total_count": len(js), "jobs": paged(js)})
m134 = re.match(r"check-runs/(\d+)/annotations$", rest)
if m134 and "anotaciones" in D:
    reply(0, paged(D["anotaciones"].get(m134.group(1), [])))
m134 = re.match(r"issues/(\d+)/events$", rest)
if m134 and "eventos" in D:
    ev = D["eventos"].get(m134.group(1), [])
    if isinstance(ev, int):
        error(ev, "Error")
    reply(0, paged(ev))
m134 = re.match(r"pulls/(\d+)/files$", rest)
if m134 and "parches" in D:
    p = next((p for p in D["pulls"] if p["number"] == int(m134.group(1))), None)
    if p is not None:
        ps = D["parches"].get(m134.group(1), {})
        reply(0, paged([{"filename": f, "status": "modified", "additions": 1, "deletions": 1, "changes": 2,
                         "patch": ps.get(f)} for f in p["files"]]))
'''
if A.FAKE_GH.count(_ANCHOR) != 1:
    raise flow.Montaje("P07's fake gh no longer has the line where P107 and P134 extend it")
A.FAKE_GH = A.FAKE_GH.replace(_ANCHOR, _ANCHOR + _EXTRA)


def run(i, branch, sha, event="pull_request", attempt=1, conclusion="success", path=CONTROL, created="2026-11-02T09:00:00Z",
        updated=None):
    """A workflow run as GitHub gives it in actions/runs."""
    return {"id": i, "name": "pruebas de aceptación", "path": path, "event": event, "head_branch": branch,
            "head_sha": sha, "status": "completed", "conclusion": conclusion, "run_attempt": attempt,
            "created_at": created, "run_started_at": created, "updated_at": updated or created, "pull_requests": []}


def job(i, run_id, attempt, start, end, name="pruebas de aceptación", labels=("ubuntu-24.04",), conclusion="success"):
    """A job as GitHub gives it in actions/runs/<id>/jobs."""
    return {"id": i, "run_id": run_id, "run_attempt": attempt, "name": name, "status": "completed",
            "conclusion": conclusion, "started_at": start, "completed_at": end, "labels": list(labels)}


def level(message):
    return [{"annotation_level": "notice", "title": "Nivel", "message": message, "path": ".github",
             "start_line": 1, "end_line": 1}]


M53 = "b" * 40   # a later main commit, whose run replaced #52's


def github_with_runs(prs=None, **more):
    """P107's fake GitHub with #52's runs, events and main runs (scenario 3)."""
    prs = prs if prs is not None else H.PRS
    d = H.github(prs, **more)
    by = {p["number"]: p for p in prs}
    m52, m53 = by[52]["merge_commit_sha"], by[53]["merge_commit_sha"]
    d["corridas"] = [
        run(501, "rama-52", "c" * 40, created="2026-11-02T08:00:00Z"),
        run(502, "rama-52", H.head(52), attempt=2, created="2026-11-02T10:05:00Z", updated="2026-11-02T10:16:00Z"),
        run(503, "rama-52", H.head(52), path=".github/workflows/ci.yml", created="2026-11-02T10:05:00Z"),
        run(599, "rama-99", "d" * 40),
        run(601, "main", m52, event="push", conclusion="cancelled", created="2026-11-03T10:01:00Z"),
        run(602, "main", M53, event="push", created="2026-11-03T10:02:00Z"),
        run(603, "main", m53, event="push", created="2026-11-04T10:01:00Z"),
    ]
    d["trabajos"] = {
        "501": [job(5011, 501, 1, "2026-11-02T08:00:00Z", "2026-11-02T08:02:30Z")],
        "502": [job(5021, 502, 1, "2026-11-02T10:05:00Z", "2026-11-02T10:08:00Z", conclusion="failure"),
                job(5022, 502, 2, "2026-11-02T10:10:00Z", "2026-11-02T10:16:00Z")],
        "503": [job(5031, 503, 1, "2026-11-02T10:05:00Z", "2026-11-02T10:20:00Z", name="build", labels=("self-hosted",)),
                job(5032, 503, 1, "2026-11-02T10:05:00Z", "2026-11-02T10:06:00Z", name="secretos")],
        "599": [job(5991, 599, 1, "2026-11-02T09:00:00Z", "2026-11-02T09:01:00Z")],
        "601": [],
        "602": [job(6021, 602, 1, "2026-11-03T10:02:00Z", "2026-11-03T10:12:00Z")],
        "603": [job(6031, 603, 1, "2026-11-04T10:01:00Z", "2026-11-04T10:11:00Z")],
    }
    d["anotaciones"] = {"5011": level("borrador"), "5021": level("listo"), "5022": level("listo"),
                        "6021": level("main"), "6031": level("main")}
    d["eventos"] = {"52": [{"event": "ready_for_review", "created_at": "2026-11-02T09:00:00Z"},
                           {"event": "convert_to_draft", "created_at": "2026-11-02T09:30:00Z"},
                           {"event": "ready_for_review", "created_at": "2026-11-02T10:00:00Z"}]}
    return d


def pr_of(data, n):
    return next((p for p in (data or {}).get("prs") or [] if p.get("number") == n), None)


def scenarios(inf):
    # 3 · the runs, every attempt, the last «ready» and main's run
    p = []
    data, _, seen = H.collect(p, github_with_runs())
    p52, p53 = pr_of(data, 52), pr_of(data, 53)
    if data is not None and p52 is None:
        p.append("collect_github.py does not give #52")
    if p52 is not None:
        runs = p52.get("corridas")
        if not isinstance(runs, list):
            p.append(f"#52 has no «corridas» list ({json.dumps(runs)[:120]}; {p52.get('corridas_motivo')})")
        else:
            by = {r.get("id"): r for r in runs if isinstance(r, dict)}
            if set(by) != {501, 502, 503}:
                p.append(f"#52's runs are {sorted(by)}, not 501, 502 and 503 (its branch's, with event pull_request)")
            jobs = (by.get(502) or {}).get("trabajos") or []
            if sorted(j.get("intento") for j in jobs if isinstance(j, dict)) != [1, 2]:
                p.append(f"run 502's jobs are {json.dumps(jobs)[:200]}, not one of each attempt (1 and 2)")
            levels = {k: (by.get(k) or {}).get("nivel") for k in (501, 502, 503)}
            if levels != {501: "borrador", 502: "listo", 503: None}:
                p.append(f"the runs' levels are {levels}, not borrador, listo and none (from the annotation «Nivel»)")
            own = [j for j in (by.get(503) or {}).get("trabajos") or [] if j.get("nombre") == "build"]
            if not own or own[0].get("propio") is not True:
                p.append("the self-hosted job «build» of run 503 is not marked «propio»")
        if p52.get("listo_en") != "2026-11-02T10:00:00Z":
            p.append(f"#52's «listo_en» is {p52.get('listo_en')}, not its last ready_for_review, 2026-11-02T10:00:00Z")
        main = p52.get("main")
        if not isinstance(main, dict) or main.get("sin_corrida") != f"la sustituyó {M53[:7]}":
            p.append(f"#52's «main» is {json.dumps(main, ensure_ascii=False)}, not «sin_corrida: la sustituyó {M53[:7]}»")
    if p53 is not None:
        main = p53.get("main")
        if not isinstance(main, dict) or main.get("id") != 603 or main.get("conclusion") != "success":
            p.append(f"#53's «main» is {json.dumps(main, ensure_ascii=False)}, not run 603 with «success»")
    calls = [" ".join(c) if isinstance(c, list) else str(c) for c in seen]   # P07's fake records each call as a line
    if data is not None and not any("actions/runs/502/jobs" in c and "filter=all" in c for c in calls):
        p.append("collect_github.py did not ask for run 502's jobs with filter=all (every attempt)")
    inf.escenario("3 · The collector reads every run and attempt, the last «ready» and main's run (esencial)", p)

    # 7 · trivial pull requests
    p = []
    prs = [H.pr(60, "Docs · Guía", "2026-11-03T10:00:00Z", ["README.md", "docs/guia.md"]),
           H.pr(61, "Versión 1.2.4", "2026-11-04T10:00:00Z", ["pyproject.toml", "uv.lock"]),
           H.pr(62, "P01 · Más", "2026-11-05T10:00:00Z", ["pyproject.toml", "uv.lock"]),
           H.pr(63, "Escenarios · P01", "2026-11-06T10:00:00Z", ["tests/aceptacion/P01_notas.md"]),
           H.pr(64, "Versión 2.0.1", "2026-11-07T10:00:00Z", ["package.json", "package-lock.json"])]
    version = '@@ -1,4 +1,4 @@\n [project]\n name = "muestra-portal"\n-version = "1.2.3"\n+version = "1.2.4"\n'
    lock = ('@@ -50,7 +50,7 @@\n [[package]]\n name = "muestra-portal"\n-version = "1.2.3"\n+version = "1.2.4"\n'
            ' source = { editable = "." }\n')
    gh = H.github(prs)
    gh["parches"] = {
        "61": {"pyproject.toml": version, "uv.lock": lock},
        "62": {"pyproject.toml": version + '-    "requests==2.31",\n+    "requests==2.32",\n', "uv.lock": lock},
        "64": {"package.json": '@@ -1,4 +1,4 @@\n {\n   "name": "portal",\n-  "version": "2.0.0",\n+  "version": "2.0.1",\n',
               "package-lock.json": '@@ -1,12 +1,12 @@\n {\n   "name": "portal",\n-  "version": "2.0.0",\n+  "version": "2.0.1",\n'
                                    '   "lockfileVersion": 3,\n@@ -7,7 +7,7 @@\n     "": {\n       "name": "portal",\n'
                                    '-      "version": "2.0.0",\n+      "version": "2.0.1",\n'}}
    gh["archivos"] = {CONTROL: "env:\n  ACEPTACION: tests/aceptacion\n  ACTIVAS: .github/piezas-activas.txt\n"}
    data, _, _ = H.collect(p, gh)
    want = {60: True, 61: True, 62: False, 63: False, 64: True}
    for n, w in want.items():
        x = pr_of(data, n)
        if data is not None and x is None:
            p.append(f"collect_github.py does not give #{n}")
        elif x is not None and x.get("trivial") is not w:
            p.append(f"#{n}'s «trivial» is {json.dumps(x.get('trivial'))}, not {json.dumps(w)}")
    inf.escenario("7 · The collector marks the trivial pull requests", p)


def with_measure(data, per_pr):
    """The data with each pull request's «corridas», «listo_en», «main» and «trivial» by hand ({number: {key: value}});
    a pull request not named keeps none of them (as from a collector before 2.4)."""
    d = copy.deepcopy(data)
    for x in d.get("prs") or []:
        for k, v in (per_pr.get(x.get("number")) or {}).items():
            x[k] = copy.deepcopy(v)
    return d


if __name__ == "__main__":   # P134_audit_measure.py imports what they share from here
    flow.principal("P134", scenarios)
