#!/usr/bin/env python3
"""Reads from GitHub what the audit needs of a repository, and writes it to stdout as JSON.

Since 2.0.0 (P52) only the audit uses it, on request (`--auditoria`): the short follow-up reads GitHub on its own
(`follow_up.py`). The options of the old follow-up (--unidas, --historial, --nombran, --sin-releases) and the reading of
releases left in P58.

It writes nothing to GitHub or to the folder. It reads GitHub's REST API over HTTPS with the standard library (`context_core.github`,
GET only, each page with `page=`), never with `gh`, which signs in with the computer's saved login (2.2.0, P81). Python 3.9, no dependencies.

Use:  collect_github.py <owner/repo> --desde AAAA-MM-DD [--auditoria] [--paginas N]
      collect_github.py <owner/repo> --verificacion N

  --auditoria     what the monthly audit asks for, without releases
  --verificacion  (2.3.0, P108) what the verifier reads of pull request N before walking the candidate, without
                  --desde: {"commit" (its branch's last commit), "borrador", "base", "checks" ([{"name", "exigido",
                  "conclusion"}]: those the base's rule requires, with the conclusion of their newest run on that commit,
                  and the other runs), "piezas" ([{"pieza", "con_pruebas", "activa"}] of its title, in that commit),
                  "cambia_lo_que_juzga" (paths of the kit, the harness, the runner's configuration, other pieces'
                  tests or the list of active pieces beyond its pieces), "saltado" ([{"check", "paso"}]), "respalda",
                  "falta", "sin_leer"}. «respalda» is true only if the pull request is ready, the rule requires
                  «pruebas de aceptación», every required check is «success» with no step skipped, every piece with
                  tests is active, and everything was read; «sin_leer» always says that what is skipped inside the
                  suite is not seen from the API.

It reads the default branch and its last commit; the acceptance tests' control; the pull requests merged to that branch
since --desde, with their files and the «Aprobó:» lines of their description (never
the whole description), who merged only those
that touch the acceptance folder, the control, the list of active pieces or the kit, or carry «Aprobó:», and who approved
only those that touch the tests; the open ones, apart and with no date cut; the rule of the
default branch (rulesets and classic protection); and the list of active pieces and the pieces with tests of the default
branch. With --auditoria, also who can bypass the rule, how merging works in the repository, «Cómo se prueba» of the
CLAUDE.md and, if it belongs to an organization, its two-step verification, its plan and its owners.

Shape: {"repo", "rama", "ultimo_commit", "desde", "acceso", "motivo", "control": {...} | null,
"prs": [{"number", "title", "state", "merged_at", "merge_commit_sha", "user", "aprobo", "files", "merged_by",
"revisiones", "quien_motivo", "activas_quitadas", "activas_puestas"}], "abiertos": [{"number", "title", "user"}],
"completo": {"prs", "abiertos"}, "completo_motivo": {...}, "reglas": [...] | null, "reglas_motivo", "clasica", "clasica_motivo",
"activas": [...] | null, "con_pruebas": [...] | null, "activas_motivo"}; with --auditoria, also "ajustes", "bypass",
"bypass_motivo", "como_se_prueba", "como_se_prueba_motivo", "organizacion" and "organizacion_motivo"; and (P107) in each
pull request "head_sha", "checks" ([{"name", "app", "suite", "started_at", "completed_at"}] of its head commit, for the ten
newest by merge date) or null with "checks_motivo", and "politicas" ([{"path", "texto"}] of Claude Approvals' policy
files of the branch, or null), "politicas_completo" and "politicas_motivo"; and (2.4.0, P134) in each pull request
"head_ref" and "trivial" (true when its files are only Markdown outside the acceptance folder, or only the project's own
version in its manifest and its lock file), and, for the ten newest by merge date, "corridas" ([{"id", "workflow",
"evento", "head_sha", "intentos", "conclusion", "creada", "actualizada", "nivel", "trabajos": [{"nombre", "intento",
"started_at", "completed_at", "conclusion", "propio"}]}]: its head branch's GitHub Actions runs with event pull_request,
the jobs of every attempt, and the level the control left in its annotation «Nivel», or null) or null with
"corridas_motivo", "corridas_completo", "listo_en" (its last «ready_for_review», or its creation if it never was a
draft) or null with "listo_motivo", and "main" ({"id", "conclusion"} of the control's push run of its merge commit, or
{"sin_corrida": "la sustituyó <commit>"}) or null with "main_motivo". A list that was not
read whole gives its «completo» false and in «completo_motivo» why: something may be missing. «quien_motivo» says why who
merged or who approved a pull
request could not be read. «clasica» is "leida", "no hay", "solo checks" or "sin leer": classic protection requires being
an administrator, and without being one GitHub answers the same whether there is none or it does not let you see it; then
`branches/<rama>` gives its required checks.

Exits with 0 if it wrote the JSON (even if it says there was no access) and with 2 if the arguments are not valid.
"""
import argparse, base64, json, re, sys

# --- context_core: generated by packages/context-core/inline.py; finds the plugin's lib/context_core; do not edit by hand ---
# beside this script when prepare.py downloaded it, or the plugin's lib/ when it runs from the plugin; a context_core
# already loaded in this process (another of the plugin's scripts run in it) is the same copy, and is kept
import os as _cc_os, sys as _cc_sys
if "context_core" not in _cc_sys.modules:
    _cc_here = _cc_os.path.dirname(_cc_os.path.abspath(__file__))
    for _cc_dir in (_cc_here, _cc_os.path.join(_cc_here, "lib"), _cc_os.path.join(_cc_here, "..", "..", "lib")):
        if _cc_os.path.isfile(_cc_os.path.join(_cc_dir, "context_core", "__init__.py")):
            _cc_sys.path.insert(0, _cc_os.path.normpath(_cc_dir))
            break
    else:
        raise ImportError("context_core is neither beside " + _cc_here + " nor in the plugin's lib/: download it with prepare.py")
    del _cc_here, _cc_dir
del _cc_os, _cc_sys
# --- end of context_core ---
from context_core import github  # noqa: E402

PER_PAGE = 100
ID = r"[A-Za-z]+\d+[A-Za-z]?"
CONTROL = ".github/workflows/pruebas-aceptacion.yml"
DEFAULTS = {"ACEPTACION": "tests/aceptacion", "ACTIVAS": ".github/piezas-activas.txt", "CORREDOR": "pytest"}
APPROVED_LINE = re.compile(r"^.*\bAprob[oó]\s*:.*$", re.M)
YES = re.compile(r"Aprob[oó]\s*:\s*\**\s*([^,\n*]+?)\s*,\s*(\d{4}-\d{2}-\d{2})(\s*,\s*en el plan)?")


class GHError(Exception):
    def __init__(self, http, message):
        super().__init__(message)
        self.http, self.message = http, message

    def reason(self):
        # the read connection's refusal (P69) and a repository GitHub does not show without credentials come with what
        # to do, from context_core.github
        return f"HTTP {self.http}: {self.message}" if self.http else self.message


def gh(path, **q):
    """GET of GitHub's REST API over HTTPS (context_core.github, 2.2.0, P81): never `gh`, which signs in with the
    computer's saved login. A GitHub error gives GHError with its HTTP code."""
    try:
        return github.get(path, **q)
    except github.GitHubError as e:
        raise GHError(e.http, e.message.replace("(solo se lee)", "(la auditoría solo lee)"))


def pages(path, limit, go_on=lambda _batch: True, **q):
    """The pages of a list, while `go_on(batch)` is true. Returns (items, reason): reason is "" if it was read whole, or
    why something may be missing (the page limit)."""
    out = []
    for n in range(1, limit + 1):
        batch = gh(path, per_page=PER_PAGE, page=n, **q)
        batch = batch if isinstance(batch, list) else []
        out.extend(batch)
        if len(batch) < PER_PAGE or not go_on(batch):
            return out, ""
    return out, f"llegó al límite de {limit} páginas de {PER_PAGE}"


def login(u):
    return (u or {}).get("login") if isinstance(u, dict) else u


def day(iso):
    return (iso or "")[:10]


def piece(raw):
    """«p02A» → «P02a», as the control and the board read it."""
    m = re.match(r"^([A-Za-z]+)(\d+)([A-Za-z]?)$", raw or "")
    return m.group(1).upper() + m.group(2) + m.group(3).lower() if m else raw


def pieces_in_title(title):
    """The identifiers a title starts with («P01 + P02 · …»), or []."""
    m = re.match(r"^\s*(" + ID + r"(?:\s*\+\s*" + ID + r")*)\s*·", title or "")
    return [piece(x.strip()) for x in m.group(1).split("+")] if m else []


def reverted(title):
    """(how many times «Revert "…"», the title inside): a «Revert "Revert …"» brings the piece back."""
    n, t = 0, title or ""
    while True:
        r = re.match(r'^\s*Revert\s+"(.*)"\s*$', t)
        if not r:
            return n, t
        n, t = n + 1, r.group(1)


def approval_lines(text):
    """The «Aprobó: …» lines of a description: the only thing kept from it."""
    return [l.strip() for l in APPROVED_LINE.findall((text or "").replace("\r\n", "\n"))]


def yes_of(lines):
    """The yes of a pull request or a release: (name, date) of its first line «Aprobó: Nombre Apellido, AAAA-MM-DD», or
    None; the one that cites the plan («…, en el plan») is not a yes."""
    for l in lines or []:
        m = YES.search(l)
        if m and not m.group(3):
            return m.group(1).strip(), m.group(2)
    return None


# ---------- a repository's kit and acceptance tests (follow_up.py and audit.py use them too) ----------
def control(read):
    """The control's keys, with the template's where they are missing; «_leido» says whether the repository's could be read."""
    c = dict(DEFAULTS)
    c.update({k: v for k, v in (read or {}).items() if v})
    c["_leido"] = bool(read)
    return c


def own_runner(c):
    v = (c.get("CORREDOR") or "").strip()
    return v[2:] if v.startswith("./") else (v if "/" in v else None)


def is_kit(file, c):
    """The kit: the CLAUDE.md, the workflows, the own runner and the repository's configuration (R6)."""
    a = file or ""
    return (a == "CLAUDE.md" or a.startswith(".github/workflows/") or a in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS")
            or a in (".github/dependabot.yml", ".github/dependabot.yaml") or (own_runner(c) is not None and a == own_runner(c)))


def in_acceptance(file, c):
    folder = (c.get("ACEPTACION") or "").strip("/")
    return bool(folder) and (file == folder or (file or "").startswith(folder + "/"))


def harness(file, c):
    """A file of the acceptance folder that belongs to no piece (does not start with «P01_»): the harness that goes
    with the control in its «Kit · » (in this repository flow.py, test_control.py and the summary; in a repository of the kit, its own)."""
    return in_acceptance(file, c) and not re.match(r"^" + ID + r"_", file.rsplit("/", 1)[-1])


def touches_tests(file, c):
    """What counts in point 5: the acceptance tests, their workflow, their own runner or the list of active pieces."""
    return in_acceptance(file, c) or file in (CONTROL, c.get("ACTIVAS")) or file == own_runner(c)


def ids_in_list(text):
    """The pieces of the list of active pieces: one per line, without the comments."""
    out = []
    for l in (text or "").split("\n"):
        m = re.match(r"^\s*(" + ID + r")\s*(?:#.*)?$", l)
        if m and piece(m.group(1)) not in out:
            out.append(piece(m.group(1)))
    return out


def list_changes(patch):
    """(removed, added) of the list of active pieces, from the file's patch in the pull request; (None, None) without a patch."""
    if not isinstance(patch, str):
        return None, None
    removed, added = [], []
    for l in patch.split("\n"):
        if l.startswith(("---", "+++")):
            continue
        if l[:1] in ("-", "+"):
            ids = ids_in_list(l[1:])
            (removed if l[0] == "-" else added).extend(ids)
    return [i for i in removed if i not in added], [i for i in added if i not in removed]


# ---------- the readings ----------
def content(repo, path, branch):
    """The text of a file of the branch, or None if it is not there (404); another error comes out as GHError."""
    try:
        c = gh(f"repos/{repo}/contents/{path}", ref=branch) or {}
    except GHError as e:
        if e.http == 404:
            return None
        raise
    if not isinstance(c, dict):
        return None
    return base64.b64decode(c.get("content") or "").decode("utf-8", errors="replace")


ENV_CONTROL = re.compile(r"^\s{2}(ACEPTACION|ACTIVAS|CORREDOR|CONFIG|SUFIJO):\s*(\S*)", re.M)


def read_control(repo, branch):
    """The keys of the acceptance tests' control (`.github/workflows/pruebas-aceptacion.yml`), or None."""
    try:
        text = content(repo, CONTROL, branch)
    except (GHError, ValueError):
        return None
    out = {}
    for k, v in ENV_CONTROL.findall(text or ""):
        out[k] = v.strip("\"'")
    return out or None


def approvals(repo, n):
    """Who approved a pull request: the users whose last review is «APPROVED»."""
    rs, m = pages(f"repos/{repo}/pulls/{n}/reviews", 3)
    if m:
        raise GHError(None, f"la lista de revisiones {m}")
    last = {}
    for r in rs:
        if isinstance(r, dict) and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED") and login(r.get("user")):
            last[login(r.get("user"))] = r.get("state")
    return sorted(u for u, s in last.items() if s == "APPROVED")


def read_pulls(repo, branch, since, limit, c):
    """The pull requests merged to the branch since the date, from the closed ones by update, going back. (list, reason)"""
    def go_on(batch):   # newest first: enough when a whole page is earlier
        return any(day(p.get("updated_at")) >= since for p in batch)
    every, cut = pages(f"repos/{repo}/pulls", limit, go_on, state="closed", base=branch, sort="updated",
                       direction="desc")
    # cut at the limit: what was merged since «since» is whole if the last page already reaches before «since»
    reason = cut if cut and all(day(p.get("updated_at")) >= since for p in every[-PER_PAGE:]) else ""
    out, seen = [], set()
    for p in every:
        n, merged = p.get("number"), p.get("merged_at")
        if n in seen or not merged:
            continue
        seen.add(n)
        if day(merged) < since:
            continue
        o = {"number": n, "title": p.get("title") or "", "state": p.get("state"), "merged_at": merged,
             "merge_commit_sha": p.get("merge_commit_sha"),
             "head_sha": (p.get("head") or {}).get("sha") if isinstance(p.get("head"), dict) else None,
             "head_ref": (p.get("head") or {}).get("ref") if isinstance(p.get("head"), dict) else None,
             "created_at": p.get("created_at"), "user": login(p.get("user")),
             "aprobo": approval_lines(p.get("body")), "files": [], "merged_by": None, "revisiones": None,
             "quien_motivo": "", "activas_quitadas": [], "activas_puestas": [], "updated_at": p.get("updated_at")}
        files, m = pages(f"repos/{repo}/pulls/{n}/files", 30)
        o["files"] = [a.get("filename") for a in files if isinstance(a, dict) and a.get("filename")]
        o["trivial"] = trivial(files, c) if not m else None
        if m:
            reason = reason or f"los archivos de #{n} {m}"
        for a in files:
            if isinstance(a, dict) and a.get("filename") == c.get("ACTIVAS"):
                q, s = list_changes(a.get("patch"))
                o["activas_quitadas"], o["activas_puestas"] = q, s
        tests = any(touches_tests(f, c) for f in o["files"])
        if tests or any(is_kit(f, c) for f in o["files"]) or o["aprobo"]:
            try:
                o["merged_by"] = login((gh(f"repos/{repo}/pulls/{n}") or {}).get("merged_by"))
            except GHError as e:
                o["quien_motivo"] = f"no se pudo leer quién lo unió ({e.reason()})"
        if tests:
            try:
                o["revisiones"] = approvals(repo, n)
            except GHError as e:
                o["quien_motivo"] = f"no se pudo leer quién lo aprobó ({e.reason()})"
        out.append(o)
    return out, reason


SAMPLE = 10   # P107: the merged pull requests whose checks the audit measures, the newest by merge date
POLICY = re.compile(r"(?:^|/)\.claude/approvals\.(yml|yaml)$")


def read_checks(repo, sha):
    """The check runs of a commit (P107): [{"name", "app", "suite", "started_at", "completed_at"}]."""
    out = []
    for n in range(1, 4):
        r = gh(f"repos/{repo}/commits/{sha}/check-runs", per_page=PER_PAGE, page=n) or {}
        batch = r.get("check_runs") if isinstance(r, dict) else None
        batch = batch if isinstance(batch, list) else []
        for c in batch:
            if not isinstance(c, dict):
                continue
            app, suite = c.get("app"), c.get("check_suite")
            out.append({"name": c.get("name") or "", "app": app.get("slug") if isinstance(app, dict) else None,
                        "suite": suite.get("id") if isinstance(suite, dict) else None,
                        "started_at": c.get("started_at"), "completed_at": c.get("completed_at")})
        if len(batch) < PER_PAGE:
            break
    return out


def measure_checks(repo, prs):
    """Puts in each merged pull request its head commit's checks: the ten newest by merge date are read, the rest
    carry «fuera de la muestra» (P107)."""
    newest = sorted(prs, key=lambda p: p.get("merged_at") or "", reverse=True)[:SAMPLE]
    sample = {id(p) for p in newest}
    for p in prs:
        p["checks"], p["checks_motivo"] = None, ""
        if id(p) not in sample:
            p["checks_motivo"] = "fuera de la muestra"
        elif not p.get("head_sha"):
            p["checks_motivo"] = "GitHub no dio el último commit de su rama"
        else:
            try:
                p["checks"] = read_checks(repo, p["head_sha"])
            except GHError as e:
                p["checks_motivo"] = f"no se pudo leer ({e.reason()})"


# ---------- what the tests cost (2.4.0, P134) ----------
LEVELS = ("borrador", "listo", "main")
MANIFESTS = {"pyproject.toml": "toml", "package.json": "json"}
LOCKS = {"uv.lock": ("pyproject.toml", "toml"), "package-lock.json": ("package.json", "json")}
VERSION_LINE = {"toml": re.compile(r'^version\s*=\s*"([^"]+)"\s*$'),
                "json": re.compile(r'^\s*"version"\s*:\s*"([^"]+)"\s*,?\s*$')}


def version_change(patch, kind):
    """(old, new) when every line the patch changes is a version line of that kind, with one old and one new value;
    None otherwise (also with no patch, which GitHub leaves out of a large or binary file)."""
    if not patch:
        return None
    old, new = set(), set()
    for l in patch.split("\n"):
        if not l or l[0] not in "+-" or l.startswith(("+++", "---")):
            continue
        m = VERSION_LINE[kind].match(l[1:])
        if not m:
            return None
        (old if l[0] == "-" else new).add(m.group(1))
    return (old.pop(), new.pop()) if len(old) == 1 and len(new) == 1 else None


def trivial(files, c):
    """A pull request whose files are only Markdown outside the acceptance folder, or whose only change is the project's
    own version in its manifest and, if it is there, in its lock file (the same old and new version): counted apart by
    the audit, never exempt from anything (P134)."""
    named = [f for f in files if isinstance(f, dict) and f.get("filename")]
    names = [f["filename"] for f in named]
    if not names:
        return False
    acc = (c.get("ACEPTACION") or DEFAULTS["ACEPTACION"]).strip("/") + "/"
    if all(n.lower().endswith(".md") and not n.startswith(acc) for n in names):
        return True
    manifests = [f for f in named if f["filename"] in MANIFESTS]
    if len(manifests) != 1 or any(f["filename"] not in MANIFESTS and f["filename"] not in LOCKS for f in named):
        return False
    mine = manifests[0]
    change = version_change(mine.get("patch"), MANIFESTS[mine["filename"]])
    if change is None:
        return False
    for f in named:
        if f["filename"] in LOCKS:
            owner, kind = LOCKS[f["filename"]]
            if owner != mine["filename"] or version_change(f.get("patch"), kind) != change:
                return False
    return True


def listed(path, key, limit, **q):
    """The items of a paged list (key: the object's list, as actions/runs gives «workflow_runs»; None: the answer is
    the list). Returns (items, reason), reason "" when it was read whole."""
    out = []
    for n in range(1, limit + 1):
        r = gh(path, per_page=PER_PAGE, page=n, **q)
        batch = r.get(key) if key and isinstance(r, dict) else r
        batch = [x for x in (batch if isinstance(batch, list) else []) if isinstance(x, dict)]
        out += batch
        if len(batch) < PER_PAGE:
            return out, ""
    return out, f"llegó al límite de {limit} páginas de {PER_PAGE}"


def is_control(run):
    return (run.get("path") or "").split("@", 1)[0] == CONTROL


def jobs_of(repo, run_id):
    """Every attempt's jobs of a run (filter=all): (jobs, reason)."""
    return listed(f"repos/{repo}/actions/runs/{run_id}/jobs", "jobs", 3, filter="all")


def level_of(repo, jobs):
    """The level the control left in an annotation «Nivel» of one of its jobs, or None (a run before kit 2.4)."""
    for j in jobs:
        notes, _ = listed(f"repos/{repo}/check-runs/{j.get('id')}/annotations", None, 1)
        for a in notes:
            if (a.get("title") or "").strip() == "Nivel" and (a.get("message") or "").strip() in LEVELS:
                return a["message"].strip()
    return None


def read_runs(repo, p):
    """(runs, complete, reason) of a pull request's head branch, with event pull_request (P134)."""
    # bounded by the pull request's life, so a branch name reused by another pull request (or a fork's) adds nothing
    life = f"{day(p.get('created_at'))}..{day(p.get('merged_at'))}" if p.get("created_at") and p.get("merged_at") else None
    q = {"created": life} if life else {}
    runs, cut = listed(f"repos/{repo}/actions/runs", "workflow_runs", 5, branch=p["head_ref"], event="pull_request", **q)
    out = []
    for r in runs:
        if r.get("head_branch") != p["head_ref"] or r.get("event") != "pull_request":
            continue
        jobs, jcut = jobs_of(repo, r.get("id"))
        cut = cut or jcut
        out.append({"id": r.get("id"), "workflow": (r.get("path") or "").split("@", 1)[0], "evento": r.get("event"),
                    "head_sha": r.get("head_sha"), "intentos": r.get("run_attempt") or 1,
                    "conclusion": r.get("conclusion"), "creada": r.get("created_at"),
                    "actualizada": r.get("updated_at"),
                    "nivel": level_of(repo, jobs) if is_control(r) else None,
                    "trabajos": [{"nombre": j.get("name") or "", "intento": j.get("run_attempt") or 1,
                                  "started_at": j.get("started_at"), "completed_at": j.get("completed_at"),
                                  "conclusion": j.get("conclusion"),
                                  "propio": "self-hosted" in [str(x).lower() for x in (j.get("labels") or [])]}
                                 for j in jobs]})
    return out, not cut, cut


def ready_at(repo, p):
    """The last time the pull request was marked ready, or its creation if it never was a draft; None if its events
    were not read whole."""
    events, cut = listed(f"repos/{repo}/issues/{p['number']}/events", None, 5)
    if cut:
        return None
    ready = [e.get("created_at") for e in events if e.get("event") == "ready_for_review" and e.get("created_at")]
    if ready:
        return max(ready)
    if any(e.get("event") == "convert_to_draft" for e in events):
        return None
    return p.get("created_at")


def main_run(repo, branch, p):
    """main's run of the merge commit: {"id", "conclusion"}, {"sin_corrida": "la sustituyó <commit>"}, or None."""
    sha = p.get("merge_commit_sha")
    if not sha:
        return None
    own, _ = listed(f"repos/{repo}/actions/runs", "workflow_runs", 1, head_sha=sha, event="push")
    own = sorted([r for r in own if is_control(r) and r.get("head_sha") == sha], key=lambda r: r.get("created_at") or "")
    for r in reversed(own):
        jobs, _ = jobs_of(repo, r.get("id"))
        if jobs:
            return {"id": r.get("id"), "conclusion": r.get("conclusion")}
    if not own:   # no run at all (a merge before the control ran on main): nothing replaced it
        return None
    since = own[0].get("created_at")
    later, _ = listed(f"repos/{repo}/actions/runs", "workflow_runs", 3, branch=branch, event="push",
                      created=f">={day(since)}")
    later = sorted([r for r in later if is_control(r) and r.get("head_sha") != sha
                    and (r.get("created_at") or "") > (since or "")], key=lambda r: r.get("created_at") or "")
    for r in later[:3]:
        jobs, _ = jobs_of(repo, r.get("id"))
        if jobs:
            return {"sin_corrida": f"la sustituyó {(r.get('head_sha') or '')[:7]}"}
    return None


def measure_runs(repo, branch, prs):
    """Puts in the ten newest merged pull requests (P107's sample) their runs, the last «ready» and main's run (P134)."""
    newest = sorted(prs, key=lambda p: p.get("merged_at") or "", reverse=True)[:SAMPLE]
    sample = {id(p) for p in newest}
    for p in prs:
        p.update({"corridas": None, "corridas_motivo": "", "corridas_completo": False, "listo_en": None,
                  "listo_motivo": "", "main": None, "main_motivo": ""})
        if id(p) not in sample:
            p["corridas_motivo"] = "fuera de la muestra"
            continue
        if not p.get("head_ref"):
            p["corridas_motivo"] = "GitHub no dio la rama del pull request"
        else:
            try:
                p["corridas"], p["corridas_completo"], cut = read_runs(repo, p)
                p["corridas_motivo"] = cut
            except GHError as e:
                p["corridas_motivo"] = f"no se pudo leer ({e.reason()})"
        try:
            p["listo_en"] = ready_at(repo, p)
            if p["listo_en"] is None:
                p["listo_motivo"] = "sus eventos no dicen cuándo se marcó listo"
        except GHError as e:
            p["listo_motivo"] = f"no se pudieron leer sus eventos ({e.reason()})"
        try:
            p["main"] = main_run(repo, branch, p)
            if p["main"] is None:
                p["main_motivo"] = "sin corrida del control en main para su commit de unión"
        except GHError as e:
            p["main_motivo"] = f"no se pudieron leer las corridas de main ({e.reason()})"


def read_policies(repo, branch):
    """Claude Approvals' policies of the branch (P107): every `.claude/approvals.yml`, and `.claude/approvals.yaml`
    where no `.yml` is beside it, at any depth. (list or None, complete, reason)"""
    try:
        t = gh(f"repos/{repo}/git/trees/{branch}", recursive=1) or {}
    except GHError as e:
        return None, False, f"no se pudo leer la lista de archivos de {branch} ({e.reason()})"
    paths = [x.get("path") or "" for x in (t.get("tree") or []) if isinstance(x, dict) and x.get("type") == "blob"]
    found = [x for x in paths if POLICY.search(x)]
    found = [x for x in found if x.endswith(".yml") or x[:-len("yaml")] + "yml" not in found]
    complete, reasons, out = True, [], []
    if t.get("truncated"):
        complete = False
        reasons.append(f"GitHub dio la lista de archivos de {branch} cortada: puede faltar alguna política")
    for x in sorted(found):
        try:
            text = content(repo, x, branch)
        except GHError as e:
            complete = False
            reasons.append(f"no se pudo leer {x} ({e.reason()})")
            continue
        if text is None:
            complete = False
            reasons.append(f"{x} está en la lista de archivos pero GitHub no lo dio")
            continue
        out.append({"path": x, "texto": text})
    return out, complete, "; ".join(reasons)


def read_open(repo, branch, limit):
    """The pull requests open to the branch, all of them, with no date cut. (list, reason)"""
    every, reason = pages(f"repos/{repo}/pulls", limit, state="open", base=branch)
    return [{"number": p.get("number"), "title": p.get("title") or "", "user": login(p.get("user"))}
            for p in every if isinstance(p, dict) and p.get("state", "open") == "open" and not p.get("merged_at")], reason


def read_protection(repo, branch, admin):
    """The branch's classic protection, in the shape of `rules/branches/<rama>` (a repository may have both: the
    required checks in the classic one and the pull request in a ruleset). ([] if there is none, ""); if it could not
    be read (a 403, or a 404 without being an administrator, `permissions.admin` false, which GitHub gives the same
    whether there is none or it does not let you see it), its required checks from `branches/<rama>`, which whoever
    reads can see, and why not the rest ([...], reason), or (None, reason) if not those either."""
    try:
        p = gh(f"repos/{repo}/branches/{branch}/protection") or {}
    except GHError as e:
        if e.http == 404 and admin is not False:
            return [], ""
        reason = "HTTP 404 sin ser administrador del repositorio: GitHub responde igual si no hay protección que si no " \
                 "deja verla" if e.http == 404 else e.reason()
        try:
            summary = (gh(f"repos/{repo}/branches/{branch}") or {}).get("protection")
        except GHError:
            summary = None
        if not isinstance(summary, dict) or "enabled" not in summary:
            return None, reason
        if not summary["enabled"]:
            return [], ""
        p = {"required_status_checks": summary.get("required_status_checks") or {"contexts": []}}
        return protection_rules(p)[:1], reason
    return protection_rules(p), ""


def protection_rules(p):
    """The rules of a classic protection that was read: the checks first."""
    source = {"ruleset_source_type": "Protección clásica"}
    out = []
    rsc = p.get("required_status_checks")
    if isinstance(rsc, dict):
        cs = [c.get("context") for c in rsc.get("checks") or [] if isinstance(c, dict)] or list(rsc.get("contexts") or [])
        out.append(dict(source, type="required_status_checks",
                        parameters={"required_status_checks": [{"context": c} for c in cs if c]}))
    if isinstance(p.get("required_pull_request_reviews"), dict):
        out.append(dict(source, type="pull_request", parameters={}))
    if not (p.get("allow_deletions") or {}).get("enabled"):
        out.append(dict(source, type="deletion"))
    if not (p.get("allow_force_pushes") or {}).get("enabled"):
        out.append(dict(source, type="non_fast_forward"))
    if not (p.get("enforce_admins") or {}).get("enabled"):   # without «Do not allow bypassing», administrators bypass it
        out.append(dict(source, type="bypass_administradores"))
    return out


def how_it_is_tested(text):
    """The «Cómo se prueba» cell of the CLAUDE.md's table, or None."""
    for l in (text or "").split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if len(c) >= 2 and re.sub(r"\W+", " ", c[0]).strip().lower() in ("como se prueba", "cómo se prueba"):
            return c[1]
    return None


def collect(repo, since, audit, limit):
    d = {"repo": repo, "rama": None, "ultimo_commit": None, "desde": since, "acceso": False, "motivo": "",
         "control": None, "prs": [], "abiertos": [],
         "completo": {"prs": False, "abiertos": False}, "completo_motivo": {"prs": "sin leer", "abiertos": "sin leer"},
         "reglas": None, "reglas_motivo": "sin leer", "clasica": "sin leer", "clasica_motivo": "sin leer",
         "activas": None, "con_pruebas": None, "activas_motivo": "sin leer"}
    if audit:
        d.update({"ajustes": None, "bypass": None, "bypass_motivo": "sin leer", "como_se_prueba": None,
                  "como_se_prueba_motivo": "sin leer", "organizacion": None, "organizacion_motivo": "sin leer"})
    try:
        info = gh(f"repos/{repo}") or {}
    except GHError as e:
        d["motivo"] = f"no se pudo leer el repositorio ({e.reason()})"
        return d
    d["acceso"] = True
    branch = d["rama"] = info.get("default_branch") or "main"
    admin = (info.get("permissions") or {}).get("admin") if isinstance(info.get("permissions"), dict) else None
    try:
        d["ultimo_commit"] = (gh(f"repos/{repo}/commits/{branch}") or {}).get("sha")
    except GHError:
        pass
    d["control"] = read_control(repo, branch)
    c = control(d["control"])
    def listing(k, f, *args):
        try:
            v, m = f(*args)
        except GHError as e:
            v, m = [], f"no se pudo leer ({e.reason()})"
            d["motivo"] = (d["motivo"] + "; " if d["motivo"] else "") + f"{k}: {m}"
        d["completo"][k], d["completo_motivo"][k] = not m, m
        return v
    d["prs"] = listing("prs", read_pulls, repo, branch, since, limit, c)
    d["abiertos"] = listing("abiertos", read_open, repo, branch, limit)
    try:
        rules = gh(f"repos/{repo}/rules/branches/{branch}")
        d["reglas"], d["reglas_motivo"] = (rules if isinstance(rules, list) else []), ""
        classic, m = read_protection(repo, branch, admin)
        if classic is None or m:
            d["clasica"] = "sin leer" if classic is None else "solo checks"
            d["clasica_motivo"] = f"la protección clásica de {branch} no se pudo leer ({m})" + \
                ("" if classic is None else "; sus checks obligatorios sí, en branches/" + branch)
        else:
            d["clasica"], d["clasica_motivo"] = ("leida" if classic else "no hay"), ""
        d["reglas"] += classic or []
    except GHError as e:
        d["reglas_motivo"] = f"no se pudo leer la regla de {branch} ({e.reason()})"
        d["clasica_motivo"] = d["reglas_motivo"]
    if not audit:
        try:
            text = content(repo, c["ACTIVAS"], branch)
            d["activas"] = ids_in_list(text) if text is not None else []
            try:
                folder = gh(f"repos/{repo}/contents/{c['ACEPTACION'].strip('/')}", ref=branch)
            except GHError as e:
                if e.http != 404:
                    raise
                folder = []
            names = [x.get("name") or "" for x in (folder if isinstance(folder, list) else []) if isinstance(x, dict)
                     and x.get("type", "file") == "file"]
            d["con_pruebas"] = sorted({piece(m.group(1)) for m in (re.match(r"^(" + ID + r")_", n) for n in names) if m})
            d["activas_motivo"] = ""
        except GHError as e:
            d["activas"], d["con_pruebas"] = None, None
            d["activas_motivo"] = f"no se pudo leer la lista de piezas activas ni la carpeta de aceptación de {branch} ({e.reason()})"
        return d
    measure_checks(repo, d["prs"])
    d["politicas"], d["politicas_completo"], d["politicas_motivo"] = read_policies(repo, branch)
    d["ajustes"] = {k: info.get(k) for k in ("allow_squash_merge", "allow_merge_commit", "allow_rebase_merge")}
    try:
        t = content(repo, "CLAUDE.md", branch)
        d["como_se_prueba"] = how_it_is_tested(t)
        d["como_se_prueba_motivo"] = "" if t is not None else "el repositorio no tiene CLAUDE.md"
    except GHError as e:
        d["como_se_prueba_motivo"] = f"no se pudo leer el CLAUDE.md ({e.reason()})"
    if d["reglas"] is not None:
        bypass, reason = [], ""
        for rid in sorted({r.get("ruleset_id") for r in d["reglas"] if isinstance(r, dict) and r.get("ruleset_id")}):
            try:
                rs = gh(f"repos/{repo}/rulesets/{rid}") or {}
                if "bypass_actors" not in rs:   # GitHub gives it only to whoever can edit the ruleset
                    reason = f"el ruleset {rid} no dice quién se lo puede saltar: GitHub solo lo enseña a quien puede editarlo"
                bypass.extend(rs.get("bypass_actors") or [])
            except GHError as e:
                reason = f"no se pudo leer el ruleset {rid} ({e.reason()})"
        if any(r.get("type") == "bypass_administradores" for r in d["reglas"] if isinstance(r, dict)):
            bypass.append({"actor_type": "RepositoryRole", "actor_id": "admin", "bypass_mode": "protección clásica sin «enforce admins»"})
        d["bypass"], d["bypass_motivo"] = (None, reason) if reason else (bypass, "")
    else:
        d["bypass_motivo"] = d["reglas_motivo"]
    owner = info.get("owner") or {}
    if owner.get("type") != "Organization":
        d["organizacion_motivo"] = f"el repositorio es de una cuenta personal ({owner.get('login')}), no de una organización"
        return d
    try:
        org = gh(f"orgs/{owner.get('login')}") or {}
        admins, m = pages(f"orgs/{owner.get('login')}/members", 10, role="admin")
        d["organizacion"] = {"login": org.get("login"), "dos_pasos": org.get("two_factor_requirement_enabled"),
                             "plan": (org.get("plan") or {}).get("name") if isinstance(org.get("plan"), dict) else None,
                             "propietarios": [login(a) for a in admins], "propietarios_completo": not m}
        d["organizacion_motivo"] = ""
    except GHError as e:
        d["organizacion_motivo"] = f"no se pudo leer la organización {owner.get('login')} ({e.reason()})"
    return d


# ---------- the verification of a pull request (2.3.0, P108) ----------
ACCEPTANCE_CHECK = "pruebas de aceptación"
SUITE_NOTE = ("las pruebas saltadas dentro de la suite de «Cómo se prueba» no se ven desde la API: el informe las lleva a "
              "lo que no probó")
GITHUB_FILES_LIMIT = 3000
# steps of the kit's own control that skip by design (Node only for Vitest with .nvmrc): said in «saltado», not missing
KIT_OPTIONAL_STEPS = ("Prepara Node",)


def runs_at(repo, sha):
    """The check runs of a commit as GitHub gives them (id, name, app, conclusion, started_at)."""
    out = []
    for n in range(1, 11):
        r = gh(f"repos/{repo}/commits/{sha}/check-runs", per_page=PER_PAGE, page=n) or {}
        batch = r.get("check_runs") if isinstance(r, dict) else None
        batch = [c for c in (batch if isinstance(batch, list) else []) if isinstance(c, dict)]
        out += batch
        if len(batch) < PER_PAGE:
            return out, ""
    return out, f"pasa de {10 * PER_PAGE} check runs"


def required_checks(repo, base):
    """(names the rule of the base branch requires, whether all of it was read, why not). Rulesets and the classic
    protection: a repository may use both."""
    unread = []
    try:
        rules = gh(f"repos/{repo}/rules/branches/{base}")
        rules = rules if isinstance(rules, list) else []
    except GHError as e:
        return [], [f"la regla de {base} no se pudo leer ({e.reason()}): no se sabe qué checks exige"]
    try:
        admin = ((gh(f"repos/{repo}") or {}).get("permissions") or {}).get("admin")
    except GHError:
        admin = None
    classic, m = read_protection(repo, base, admin)
    if m:
        unread.append(f"la protección clásica de {base} se leyó solo en parte o no se leyó ({m}): puede exigir checks "
                      "que no se ven")
    names = []
    for r in rules + (classic or []):
        if isinstance(r, dict) and r.get("type") == "required_status_checks":
            for c in (r.get("parameters") or {}).get("required_status_checks") or []:
                if isinstance(c, dict) and c.get("context") and c["context"] not in names:
                    names.append(c["context"])
    return names, unread


def judges(files, c, title_pieces):
    """The pull request's paths that change what judges it: the kit (workflows, CLAUDE.md, the own runner, the
    repository's configuration), the harness the tests share, the runner's configuration, tests of pieces not in its
    title, and the list of active pieces when it adds or removes pieces outside the title."""
    out = []
    for f in files:
        a = f.get("filename") or ""
        if a == c.get("ACTIVAS"):
            removed, added = list_changes(f.get("patch"))
            if removed is None or any(x not in title_pieces for x in removed + added):
                out.append(a)
            continue
        if is_kit(a, c) or harness(a, c) or (c.get("CONFIG") and a == c.get("CONFIG")):
            out.append(a)
            continue
        if in_acceptance(a, c):
            m = re.match(r"^(" + ID + r")_", a.rsplit("/", 1)[-1])
            if m and piece(m.group(1)) not in title_pieces:
                out.append(a)
    return out


def verify(repo, n):
    """What the verifier reads of pull request n before walking the candidate (P108): its head commit, whether it is a
    draft, its base, the checks the base's rule requires with the conclusion of their newest run on that commit, each
    piece of its title with tests and whether it is active in that commit, the paths that change what judges it, what
    was skipped, and whether the CI backs the commit («respalda»), with what is missing («falta») and what could not be
    read («sin_leer»)."""
    d = {"commit": None, "borrador": None, "base": None, "checks": [], "piezas": [], "cambia_lo_que_juzga": [],
         "saltado": [], "respalda": False, "falta": [], "sin_leer": [SUITE_NOTE]}
    try:
        pr = gh(f"repos/{repo}/pulls/{n}") or {}
    except GHError as e:
        d["sin_leer"].insert(0, f"el pull request #{n} no se pudo leer ({e.reason()})")
        d["falta"].append("leer el pull request")
        return d
    sha = (pr.get("head") or {}).get("sha")
    base = (pr.get("base") or {}).get("ref") or "main"
    d.update(commit=sha, borrador=bool(pr.get("draft")), base=base)
    blocked = []   # readings that keep the CI from backing the commit
    if d["borrador"]:
        d["falta"].append("el pull request está en borrador: no está listo para revisión")
    required, unread = required_checks(repo, base)
    if unread:
        d["sin_leer"] += unread
        blocked.append("la regla de la rama")
    if ACCEPTANCE_CHECK not in required and not unread:
        d["falta"].append(f"la regla de {base} no exige «{ACCEPTANCE_CHECK}»")
    elif ACCEPTANCE_CHECK not in required:
        d["falta"].append(f"no se sabe si la regla de {base} exige «{ACCEPTANCE_CHECK}»")
    runs, cut = [], ""
    try:
        runs, cut = runs_at(repo, sha) if sha else ([], "GitHub no dio el último commit de la rama")
    except GHError as e:
        cut = f"no se pudieron leer ({e.reason()})"
    if cut:
        d["sin_leer"].append(f"los check runs del commit {(sha or '')[:7]}: {cut}")
        blocked.append("los checks del commit")
    newest = {}
    for r in runs:   # the newest run of each name by when it started; one listed first is not newer
        k = r.get("name") or ""
        if k not in newest or (r.get("started_at") or "") > (newest[k].get("started_at") or ""):
            newest[k] = r
    for name in required + [x for x in newest if x not in required]:
        r = newest.get(name)
        d["checks"].append({"name": name, "exigido": name in required, "conclusion": r.get("conclusion") if r else None})
    for name in required:
        r = newest.get(name)
        concl = r.get("conclusion") if r else None
        if concl in ("skipped", "neutral"):
            d["saltado"].append({"check": name, "paso": None})
        if concl != "success":
            d["falta"].append(f"el check exigido «{name}» " + (f"terminó en «{concl}»" if concl else "no corrió en ese commit"))
            continue
        if ((r.get("app") or {}).get("slug")) == "github-actions" and r.get("id"):
            try:
                job = gh(f"repos/{repo}/actions/jobs/{r['id']}") or {}
            except GHError as e:
                d["sin_leer"].append(f"los pasos del job de «{name}» ({e.reason()})")
                blocked.append(f"los pasos de «{name}»")
                continue
            for s in job.get("steps") or []:
                if isinstance(s, dict) and s.get("conclusion") == "skipped":
                    d["saltado"].append({"check": name, "paso": s.get("name")})
    skipped = [s for s in d["saltado"] if s["paso"] and s["paso"] not in KIT_OPTIONAL_STEPS]
    if skipped:
        d["falta"].append("un check exigido saltó pasos: " + ", ".join(f"«{s['check']}» · «{s['paso']}»" for s in skipped))
    title_pieces = pieces_in_title(pr.get("title"))
    c = control(read_control(repo, sha) if sha else None)
    if not c["_leido"]:
        d["sin_leer"].append(f"el control de pruebas de aceptación ({CONTROL}) del commit: se usan los valores de la plantilla")
        blocked.append("el control de pruebas de aceptación")
    try:
        text = content(repo, c["ACTIVAS"], sha)
        active = ids_in_list(text) if text is not None else []
        try:
            listing = gh(f"repos/{repo}/contents/{c['ACEPTACION'].strip('/')}", ref=sha)
        except GHError as e:
            if e.http != 404:
                raise
            listing = []
        names = [x.get("name") or "" for x in (listing if isinstance(listing, list) else []) if isinstance(x, dict)]
        with_tests = {piece(m.group(1)) for m in (re.match(r"^(" + ID + r")_", x) for x in names) if m}
        for pid in title_pieces:
            d["piezas"].append({"pieza": pid, "con_pruebas": pid in with_tests, "activa": pid in active})
        off = [p["pieza"] for p in d["piezas"] if p["con_pruebas"] and not p["activa"]]
        if off:
            d["falta"].append("pieza con pruebas que no está en la lista de piezas activas del commit: " + ", ".join(off))
    except GHError as e:
        d["sin_leer"].append(f"la lista de piezas activas ({c['ACTIVAS']}) o la carpeta de aceptación del commit "
                             f"no se pudo leer ({e.reason()})")
        blocked.append("las piezas activas")
    try:
        files, _ = pages(f"repos/{repo}/pulls/{n}/files", 30)
        changed = pr.get("changed_files")
        if isinstance(changed, int) and len(files) < changed:
            d["sin_leer"].append(f"GitHub dio la lista de archivos cortada ({len(files)} de {changed}; da {GITHUB_FILES_LIMIT} "
                                 "como mucho): no se sabe si cambia lo que lo juzga")
            blocked.append("la lista de archivos")
        d["cambia_lo_que_juzga"] = judges(files, c, title_pieces)
    except GHError as e:
        d["sin_leer"].append(f"la lista de archivos del pull request no se pudo leer ({e.reason()})")
        blocked.append("la lista de archivos")
    if blocked:
        d["falta"].append("no se pudo leer: " + ", ".join(blocked))
    d["respalda"] = not d["falta"]
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reads from GitHub what the audit asks for.")
    ap.add_argument("repo")
    ap.add_argument("--desde")
    ap.add_argument("--auditoria", action="store_true")
    ap.add_argument("--verificacion", type=int, metavar="N", help="what the verifier reads of pull request N (P108)")
    ap.add_argument("--paginas", type=int, default=10, help="limit of pages of 100 per list (10)")
    a = ap.parse_args(argv)
    if a.verificacion is not None and re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
        sys.stdout.write(json.dumps(verify(a.repo, a.verificacion), ensure_ascii=False, indent=1) + "\n")
        return 0
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.desde or ""):
        sys.stderr.write("usage: collect_github.py <owner/repo> --desde YYYY-MM-DD [--auditoria] [--paginas N]\n"
                         "       collect_github.py <owner/repo> --verificacion N\n")
        return 2
    d = collect(a.repo, a.desde, a.auditoria, max(1, a.paginas))
    prs = d.get("prs") if isinstance(d.get("prs"), list) else []
    if a.auditoria and d.get("acceso") and prs and all("checks" in p for p in prs):
        # last (P134): its calls are the most, and if they spend the API's limit the rows read before stay read
        measure_runs(a.repo, d.get("rama") or "main", prs)
    sys.stdout.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
