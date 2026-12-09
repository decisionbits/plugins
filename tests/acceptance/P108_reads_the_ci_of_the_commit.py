#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 1 (esencial): lee la CI del mismo commit.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»), for version 2.3.0 (F16):

1. Lee la CI del mismo commit (esencial). Dado un pull request, cuando corre `collect_github.py <repo> --verificacion
   <número>` (sin `--desde`), entonces da en JSON: el último commit de su rama; si está en borrador; cada check que
   exige la regla de su rama base, con la conclusión de su última corrida en ese commit; y cada pieza del título con
   pruebas en la carpeta de aceptación de ese commit, con si está en la lista de piezas activas de ese commit.
   `respalda` es verdadero solo si el pull request está listo para revisión, la regla exige al menos «pruebas de
   aceptación», todos los exigidos tienen `success` (`skipped`, `neutral` o sin corrida no valen) y cada pieza con
   pruebas está activa. Si no, `falta` dice cuáles de las tres, y el verde no prueba nada. Una pieza técnica, sin
   pruebas, no cuenta.

How (the brief's contract, field 3): `collect_github.py muestra/portal --verificacion 60`, without `--desde`, against
P107's fake GitHub (P07's, extended in P107_budget_warns_never_blocks.py), extended here with what P108 reads: a pull
request's `draft`, `head.sha` and `base.sha` in `pulls/<n>`, its files with their patch in `pulls/<n>/files` and its
`changed_files`, the files and folders of a commit (`contents/<path>?ref=<sha>`, and `git/trees/<sha>`), a check run's
job (`actions/jobs/<id>`), and the classic protection refused when a test asks. Pull request #60, «P01 + P05 · 2.3.0»,
open and ready, from `main`; its head commit has the control with `ACEPTACION: tests/acceptance` and `ACTIVAS:
.github/active-pieces.txt`, tests of P01 and P02 and the list «P02, P01»; `main` has the list «P02» only, so a reading
of `main` instead of the head commit is seen. P05 is technical: no tests. The rule of `main` requires «pruebas»,
«secretos» and «pruebas de aceptación» (P07's). The head commit's check runs: «pruebas» twice, a failure started at
09:00 and a success started at 09:30, listed in that order; «secretos» and «pruebas de aceptación» success; and two
checks of other apps, «Vercel – vista previa» success and «approvals-verdict» neutral.
- the JSON has exactly the contract's keys; `commit` is the head sha, `borrador` false, `base` «main»;
- `checks` has the three required with `exigido` true and `success` («pruebas» by its newest run), and the other two
  with `exigido` false; `piezas` is P01 with tests and active, and P05 without tests and not active; `respalda` true,
  `falta` empty;
- the same pull request as a draft: `borrador` true, `respalda` false, and `falta` says «borrador» or «listo»;
- the rule without «pruebas de aceptación» (P07's without_acceptance): «pruebas de aceptación» has `exigido` false,
  `respalda` false and `falta` names «pruebas de aceptación»;
- «pruebas» with its newest run (09:30) failed and the older (09:00) succeeded, listed newest first: its conclusion is
  «failure», `respalda` false and `falta` names «pruebas»;
- no run of «pruebas de aceptación» on that commit: it is in `checks` with `exigido` true and `conclusion` null,
  `respalda` false;
- the head commit's list «P02» and `main`'s «P02, P01»: P01 is not active, `respalda` false and `falta` names P01.
(`skipped` and `neutral` are scenario 4's.) The three of «cuáles de las tres» are read as the scenario's conditions:
each failing one is named in `falta` by a word of its own.

This file also holds what the other P108_* files share: the extended fake GitHub, the pull request, the commits'
files, the check runs and how `--verificacion` is run and read.
Usage, from the repository root: python3 -I tests/acceptance/P108_reads_the_ci_of_the_commit.py (0 passes, 1 fails, 2
could not be set up).
"""
import copy, itertools, json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P07_audit as A  # noqa: E402  (the fake gh, its data and how the scripts are run)
import P107_budget_warns_never_blocks as H  # noqa: E402  (P107's extension of the fake: a commit's check runs)

# ---------- the fake GitHub, extended once more ----------
# Inserted right after the line where P07's fake splits the repository's path, so before P107's lines: a commit's files
# and folders («en_commit»: {ref: {path: text or HTTP code}}, also through git/trees/<ref>), a check run's job
# («jobs»: {id: job or HTTP code}), the classic protection refused («proteccion»: HTTP code), and a pull request with
# «base_sha» (its base's sha in pulls/<n>) and «archivos_pr» (its files with patch in pulls/<n>/files). What they do not
# know goes on to P107's and P07's answers, as before.
_EXTRA = r'''
M108 = {403: "Resource not accessible by integration", 404: "Not Found", 500: "Server Error"}
AT108 = D.get("en_commit") or {}
rest = urllib.parse.unquote(rest)
m108 = re.match(r"contents/?(.*)$", rest)
if m108 and q.get("ref") in AT108:
    files108, p108 = AT108[q["ref"]], m108.group(1).strip("/")
    v108 = files108.get(p108)
    if isinstance(v108, int):
        error(v108, M108.get(v108, "Error"))
    if isinstance(v108, str):
        import base64
        raw108 = v108.encode("utf-8")
        reply(0, {"type": "file", "encoding": "base64", "name": p108.split("/")[-1], "path": p108, "size": len(raw108),
                  "sha": "%040x" % len(raw108), "content": base64.b64encode(raw108).decode("ascii")})
    pre108 = p108 + "/" if p108 else ""
    kids108 = {}
    for f108 in files108:
        if f108.startswith(pre108):
            k108, _, more108 = f108[len(pre108):].partition("/")
            kids108[k108] = "dir" if more108 else "file"
    if kids108:
        reply(0, [{"name": k, "path": pre108 + k, "type": t, "sha": "%040x" % n, "size": 0 if t == "dir" else 10}
                  for n, (k, t) in enumerate(sorted(kids108.items()))])
    error(404, "Not Found")
m108 = re.match(r"git/trees/([^/]+)$", rest)
if m108 and m108.group(1) in AT108:
    blobs108 = [f for f, v in AT108[m108.group(1)].items()]
    dirs108 = sorted({"/".join(f.split("/")[:k]) for f in blobs108 for k in range(1, f.count("/") + 1)})
    reply(0, {"sha": m108.group(1), "truncated": False,
              "tree": [{"path": f, "mode": "100644", "type": "blob", "sha": "%040x" % (n + 1), "size": 10}
                       for n, f in enumerate(blobs108)]
                      + [{"path": f, "mode": "040000", "type": "tree", "sha": "%040x" % (500 + n)} for n, f in enumerate(dirs108)]})
m108 = re.match(r"actions/jobs/(\d+)$", rest)
if m108:
    j108 = (D.get("jobs") or {}).get(m108.group(1))
    if j108 is None:
        error(404, "Not Found")
    if isinstance(j108, int):
        error(j108, M108.get(j108, "Error"))
    reply(0, j108)
if rest == f"branches/{branch}/protection" and isinstance(D.get("proteccion"), int):
    error(D["proteccion"], M108.get(D["proteccion"], "Error"))
m108 = re.match(r"pulls/(\d+)(/files)?$", rest)
if m108:
    p108 = next((p for p in D["pulls"] if p["number"] == int(m108.group(1)) and "base_sha" in p), None)
    if p108 is not None and m108.group(2):
        reply(0, paged(p108["archivos_pr"]))
    if p108 is not None:
        o108 = full(p108)
        o108.pop("archivos_pr", None)
        o108["base"] = {"ref": p108["base"], "sha": o108.pop("base_sha")}
        reply(0, o108)
'''
if A.FAKE_GH.count(H._ANCHOR) != 1:
    raise flow.Montaje("P07's fake gh no longer has the line where P107 and P108 extend it")
A.FAKE_GH = A.FAKE_GH.replace(H._ANCHOR, H._ANCHOR + _EXTRA)   # what A.run writes as the fake gh, in this process only

# ---------- the pull request and its commits ----------
NUMBER, TITLE = 60, "P01 + P05 · 2.3.0"
HEAD = "5108" + "b" * 36   # the last commit of the pull request's branch
BASE_SHA = "c0ffee" * 6 + "abcd"   # main's last commit in P07's fake
CONTROL = ".github/workflows/pruebas-aceptacion.yml"
ACTIVE = ".github/active-pieces.txt"
FOLDER = "tests/acceptance"
RUNNER = "scripts/run_acceptance.py"
CONTROL_TEXT = ("name: pruebas de aceptación\non:\n  pull_request:\n    types: [opened, synchronize, reopened, edited, "
                "ready_for_review]\nenv:\n  ACEPTACION: tests/acceptance   # la carpeta\n  ACTIVAS: .github/active-pieces.txt\n"
                f"  CORREDOR: ./{RUNNER}\n  CONFIG: \"\"\n  SUFIJO: \".py\"\njobs:\n  aceptacion:\n"
                "    name: pruebas de aceptación\n    runs-on: ubuntu-latest\n    steps:\n      - run: ./scripts/run_acceptance.py\n")
REQUIRED = ("pruebas", "secretos", "pruebas de aceptación")   # P07's GOOD_RULES
KEYS = {"commit", "borrador", "base", "checks", "piezas", "cambia_lo_que_juzga", "saltado", "respalda", "falta", "sin_leer"}
STEP = "Corre las pruebas"


def files_at(active="P02\nP01\n", **more):
    """The files of a commit ({path: text or HTTP code}): the control, the CLAUDE.md, the list of active pieces, the
    tests of P01 and P02 with their harness and summary, the own runner and the code; more changes or adds some
    (None removes)."""
    f = {CONTROL: CONTROL_TEXT, "CLAUDE.md": "# CLAUDE.md\n", ACTIVE: active, "README.md": "# Portal\n",
         f"{FOLDER}/P01_lista.py": "print('RESULTADO: falla')\n", f"{FOLDER}/P02_precios.py": "print('RESULTADO: pasa')\n",
         f"{FOLDER}/flow.py": "# el arnés\n", f"{FOLDER}/SUMMARY.md": "# Resumen\n", RUNNER: "# corredor\n",
         "src/catalogo.py": "x = 1\n"}
    for k, v in more.items():
        k = k.replace("__", "/")
        if v is None:
            f.pop(k, None)
        else:
            f[k] = v
    return f


_IDS = itertools.count(8001)


def run_(name, conclusion="success", start="09:00:00", end="09:05:00", app=H.ACTIONS, suite=801):
    """A check run of the head commit as GitHub gives it in commits/<sha>/check-runs."""
    r = H.run_(name, start, end, suite, app=app, day=20)
    r.update(id=next(_IDS), head_sha=HEAD, conclusion=conclusion, status="completed")
    if conclusion == "skipped":
        r["started_at"] = r["completed_at"]
    return r


def good_runs():
    """«pruebas» failed at 09:00 and passed at 09:30 (in that order), the other two required passed, and two of other apps."""
    return [run_("pruebas", "failure", "09:00:00", "09:04:00"), run_("pruebas", "success", "09:30:00", "09:34:00"),
            run_("secretos"), run_("pruebas de aceptación", start="09:00:00", end="09:06:00"),
            run_("Vercel – vista previa", app="vercel", suite=802), run_("approvals-verdict", "neutral", app="claude", suite=803)]


def job(r, skipped=None):
    """The job of a GitHub Actions check run (its id is the check run's): two steps, the second skipped if asked."""
    return {"id": r["id"], "run_id": 9001, "name": r["name"], "head_sha": HEAD, "status": "completed",
            "conclusion": r["conclusion"], "started_at": r["started_at"], "completed_at": r["completed_at"],
            "steps": [{"name": "Set up job", "status": "completed", "conclusion": "success", "number": 1},
                      {"name": STEP, "status": "completed", "conclusion": "skipped" if skipped else r["conclusion"] or "success",
                       "number": 2}]}


def patch(added=(), removed=()):
    return "@@ -1,1 +1,2 @@\n" + "".join(f"-{x}\n" for x in removed) + " P02\n" + "".join(f"+{x}\n" for x in added)


def github(title=TITLE, draft=False, runs=None, head=None, base=None, files=None, changed=None, skipped_step=(),
           jobs=None, **more):
    """P07's fake GitHub with pull request #60 open to main: its head commit's files (head) and main's (base), its
    files ([path] or [(path, patch)]) and changed_files, its check runs ([run] or an HTTP code) and their jobs (the step
    STEP skipped in the checks named in skipped_step; jobs: {id: HTTP code} overrides). more: P07's (reglas, …) and
    P108's (proteccion)."""
    files = files if files is not None else ["src/catalogo.py", f"{FOLDER}/P01_lista.py", (ACTIVE, patch(["P01"]))]
    p = A.pr(NUMBER, title, None, [])
    p.update(state="open", merged_at=None, closed_at=None, merge_commit_sha=None, draft=draft,
             created_at="2026-11-20T08:00:00Z", updated_at="2026-11-20T09:40:00Z",
             head={"sha": HEAD, "ref": "version-2-3-0"}, base_sha=BASE_SHA)
    p["archivos_pr"] = [{"filename": f, "status": "modified", "additions": 1, "deletions": 0, "changes": 1}
                        if isinstance(f, str) else
                        {"filename": f[0], "status": "modified", "additions": 1, "deletions": 0, "changes": 1, "patch": f[1]}
                        for f in files]
    p["changed_files"] = len(files) if changed is None else changed
    d = A.github([p], **more)
    runs = good_runs() if runs is None else runs
    d["check_runs"] = {HEAD: runs}
    d["jobs"] = {}
    for r in (runs if isinstance(runs, list) else []):
        if r["app"]["slug"] == H.ACTIONS:
            d["jobs"][str(r["id"])] = job(r, r["name"] in skipped_step)
    d["jobs"].update({str(k): v for k, v in (jobs or {}).items()})
    d["en_commit"] = {HEAD: files_at() if head is None else head}
    main_files = files_at(active="P02\n") if base is None else base
    d["en_commit"]["main"] = d["en_commit"][BASE_SHA] = main_files
    return d


# ---------- the run and how it is read ----------
def verify(problems, gh, what, n=NUMBER):
    """collect_github.py muestra/portal --verificacion <n> against the fake: its JSON object, or None (said in problems)."""
    if not A.COLLECT.is_file():
        problems.append(f"collect_github.py is not at {A.COLLECT.relative_to(A.REPO)}")
        return None
    rc, out, err, seen = A.run([A.COLLECT, A.REPOSITORY, "--verificacion", str(n)], gh=gh)
    try:
        data = json.loads(out)
    except ValueError:
        problems.append(f"{what}: collect_github.py --verificacion {n} exited with {rc} without a JSON on stdout: "
                        f"{A.last_lines(err or out)}")
        return None
    if not isinstance(data, dict):
        problems.append(f"{what}: the JSON of --verificacion is not an object")
        return None
    return data


def check(data, name):
    """The entries of `checks` with that name."""
    return [c for c in data.get("checks") or [] if isinstance(c, dict) and c.get("name") == name]


def strings(x):
    """Every string inside a JSON value."""
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in strings(v)]
    return []


def says(data, key, *words):
    """Whether one string of data[key] carries every word (case-insensitive)."""
    return any(all(w.lower() in s.lower() for w in words) for s in strings(data.get(key)))


def not_backed(problems, what, data, *falta_words):
    """That «respalda» is false and, if words are given, that one string of «falta» carries one of them."""
    if data.get("respalda") is not False:
        problems.append(f"{what}: «respalda» is {json.dumps(data.get('respalda'))}, not false")
    if falta_words and not any(says(data, "falta", w) for w in falta_words):
        problems.append(f"{what}: «falta» does not say {' or '.join('«' + w + '»' for w in falta_words)}: "
                        f"{json.dumps(data.get('falta'), ensure_ascii=False)[:240]}")


def show(data):
    return json.dumps(data, ensure_ascii=False)[:300]


# ---------- the scenario ----------
def scenarios(rep):
    problems = []
    d = verify(problems, github(), "a ready pull request with everything green")
    if d is not None:
        if set(d) != KEYS:
            problems.append(f"the JSON's keys are {sorted(d)}, not exactly {sorted(KEYS)}")
        for k, want in (("commit", HEAD), ("borrador", False), ("base", "main")):
            if d.get(k) != want:
                problems.append(f"«{k}» is {json.dumps(d.get(k), ensure_ascii=False)}, not {json.dumps(want)}")
        for name in REQUIRED:
            got = check(d, name)
            if len(got) != 1 or got[0].get("exigido") is not True or got[0].get("conclusion") != "success":
                problems.append(f"the required check «{name}» is {json.dumps(got, ensure_ascii=False)}, not once with "
                                "exigido true and conclusion «success» (its newest run)")
        for name, concl in (("Vercel – vista previa", "success"), ("approvals-verdict", "neutral")):
            got = check(d, name)
            if len(got) != 1 or got[0].get("exigido") is not False or got[0].get("conclusion") != concl:
                problems.append(f"the check of another app «{name}» is {json.dumps(got, ensure_ascii=False)}, not once "
                                f"with exigido false and «{concl}»")
        want = [{"pieza": "P01", "con_pruebas": True, "activa": True}, {"pieza": "P05", "con_pruebas": False, "activa": False}]
        if d.get("piezas") != want:
            problems.append(f"«piezas» is {json.dumps(d.get('piezas'), ensure_ascii=False)}, not {json.dumps(want)} (the "
                            "head commit's tests and list, not main's)")
        if d.get("respalda") is not True or d.get("falta") != []:
            problems.append(f"with everything met, «respalda» is {json.dumps(d.get('respalda'))} and «falta» "
                            f"{json.dumps(d.get('falta'), ensure_ascii=False)[:200]}, not true and []")
    d = verify(problems, github(draft=True), "the pull request as a draft")
    if d is not None:
        if d.get("borrador") is not True:
            problems.append(f"as a draft, «borrador» is {json.dumps(d.get('borrador'))}, not true")
        not_backed(problems, "as a draft", d, "borrador", "listo")
    d = verify(problems, github(reglas=A.without_acceptance()), "the rule without «pruebas de aceptación»")
    if d is not None:
        got = check(d, "pruebas de aceptación")
        if got and any(c.get("exigido") is not False for c in got):
            problems.append(f"with the rule not requiring it, «pruebas de aceptación» is {json.dumps(got, ensure_ascii=False)}")
        not_backed(problems, "with the rule not requiring «pruebas de aceptación»", d, "pruebas de aceptación")
    runs = [r for r in good_runs() if r["name"] != "pruebas"]
    runs = [run_("pruebas", "failure", "09:30:00", "09:34:00"), run_("pruebas", "success", "09:00:00", "09:04:00")] + runs
    d = verify(problems, github(runs=runs), "«pruebas»'s newest run failed")
    if d is not None:
        got = check(d, "pruebas")
        if len(got) != 1 or got[0].get("conclusion") != "failure":
            problems.append(f"with «pruebas» failed at 09:30 and passed at 09:00, it is {json.dumps(got, ensure_ascii=False)}, "
                            "not once with «failure» (the run that started last)")
        not_backed(problems, "with «pruebas»'s newest run failed", d, "pruebas")
    d = verify(problems, github(runs=[r for r in good_runs() if r["name"] != "pruebas de aceptación"]),
               "no run of «pruebas de aceptación»")
    if d is not None:
        got = check(d, "pruebas de aceptación")
        if len(got) != 1 or got[0].get("exigido") is not True or got[0].get("conclusion", "absent") is not None:
            problems.append(f"without a run, the required «pruebas de aceptación» is {json.dumps(got, ensure_ascii=False)}, "
                            "not once with exigido true and conclusion null")
        not_backed(problems, "without a run of «pruebas de aceptación»", d)
    d = verify(problems, github(head=files_at(active="P02\n"), base=files_at(active="P02\nP01\n")),
               "P01 not in the head commit's list")
    if d is not None:
        p01 = [p for p in d.get("piezas") or [] if isinstance(p, dict) and p.get("pieza") == "P01"]
        if p01 != [{"pieza": "P01", "con_pruebas": True, "activa": False}]:
            problems.append(f"with P01 only in main's list, «piezas» gives P01 {json.dumps(p01)}, not with tests and not "
                            "active (the head commit's list)")
        not_backed(problems, "with P01 not active in the head commit", d, "P01")
    rep.escenario("Lee la CI del mismo commit (esencial)", problems)


if __name__ == "__main__":   # the other P108_* import what they share from here
    flow.principal("P108", scenarios)
