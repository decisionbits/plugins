#!/usr/bin/env python3
"""The short follow-up of a development project (2.0.0, P52): computed on request from GitHub's pull requests.

It reads the project's «Desarrollo» section and its plan from the root with the plugin's readers (`context_core`, the
plugin's `lib/context_core`, found by the lines `packages/context-core/inline.py` writes), and from each repository of «Repositorios», by GitHub's REST API
over HTTPS with the standard library (`context_core.github`; never `gh`, which signs in with the computer's saved login:
2.2.0, P81), its pull requests to the default branch and its
releases, the kit's `CLAUDE.md` and acceptance control (2.2.4, P93), and the acceptance tests' summary (2.2.5, P97). With them it
writes one entry with five things:

1. each piece of the plan with its state, by the plan's rule («Cómo se sabe en qué estado está cada pieza»): `pendiente`
   (nothing open or merged), `en curso` (one open), `unida` (merged, waiting for a release, only in a repository that
   publishes releases), `entregada` (published: merged to the default branch, or in a release published after the merge
   if the repository uses releases) and `revertida` (a revert merged after it; back to `en curso` with its next pull
   request), with the version it went out in (the «Versión» column, 2.2.4, P92: the last « · » segment of the title of
   its newest merged pull request, only for `unida` and `entregada`);
2. the state of each repository's rules («Las reglas de cada repositorio», P93): «al día», «anteriores», «incompletas»,
   «sin reglas» or «sin control de pruebas», read from its `CLAUDE.md` and its acceptance control, with no text copied
   from them; a file GitHub refuses other than with 404 stops the save, like the pull requests;
2b. the approved scenarios of each repository («Escenarios aprobados», 2.2.5, P97), counted in the summary of the folder
   its control names (`SUMMARY.md`, else `RESUMEN.md`), and each piece's count in the column «Escenarios»; a summary
   with no row in the kit's form says «resumen sin la forma del kit, sin contar» and is still saved; a summary GitHub
   refuses other than with 404 stops the save;
3. what was published, since the previous entry, by someone who is not in «Acepta»: merges to the default branch, or
   releases if the repository uses them;
4. the work merged since the previous entry outside the plan: a pull request whose title names no piece, or a piece the
   plan does not have. «Escenarios · », «Kit · », reverts of planned pieces and bots' pull requests are not outside.
5. (2.3.0, P109) each piece's verification, the last column «Verificación», from the last line «Verificación:» of its newest
   merged pull request (only that line is kept, cut at 200 characters): «verificada», «verificada en otro commit»,
   «no pasa · …», «no se pudo verificar · …», «sin verificación», «en su informe · <file>» (2.3.7, P126: a report the
   line named before #196), «no se entiende», or «—» without a merged pull request
   or for a technical piece; and the block «Huecos aceptados» of the project's configuration, each gap with how many
   merged pull requests cited it, what expired, and last the merged «no se pudo verificar» no gap covers.

6. (2.3.1, P113) when step 5 of the project's configuration declares «Evals:», a block «**Evals:**» after «Escenarios
   aprobados»: each repository's evals, counted in the summary (`SUMMARY.md`, else `RESUMEN.md`) of the folder the value
   names between backticks, a row of a table whose first cell is a number; «resumen sin la forma del kit, sin contar»
   when there is a summary without one, «sin resumen de evals» when there is none, never «0».
7. (2.3.2, P114) a block «**Bots y alertas:**» after «Evals» (or «Escenarios aprobados»), one line per repository: its
   bots' pull requests open to the default branch, from the list already read («2 pull requests de bots abiertos, el
   más antiguo #21 de hace 9 días», «ninguno abierto»), then « · alertas: …», its open Dependabot alerts («1 abierta, la
   más grave alta», «ninguna abierta», or «sin comprobar (<motivo>)», which does not stop the save); under it, each bot's
   pull request merged since the previous entry, or named in the line «Incluye: #N» of a pull request merged since then
   («#21 entró con #30 (2.3.2)», «#22 unido directo, sin pasar por una versión»).

Only the newest entry is kept: `--save` replaces the follow-up file (the project's `entregables/seguimiento.md`, or the
path of its old «Seguimiento:» line) with the new entry, and only when everything was read. Nothing is read from GitHub
unless someone asks, and nothing is written to GitHub. Python 3.9, no dependencies.

Use:  follow_up.py <root> <area/project> [--asked-by "Name Surname"] [--save] [--json] [--pages N]
      follow_up.py <root> <area/project> --essentials <phase>
      follow_up.py <root> <area/project> --hueco H2

  --json        instead of the text: {"fecha", "desde", "piezas": {id: state}, "publicado": [...], "fuera_del_plan":
                [...], "sin_leer": [...], "completa", "guardada", "ruta", "pull_requests",
                "pr_estado": {id: "abierto" or "unido", of the pull request "pull_requests" gives} (2.3.5, P119),
                "versiones": {id: version}, "kit": {repo: the state of its rules}, "escenarios": {repo: its counts or None},
                "evals": {repo: its count or None} or None without «Evals:» in step 5,
                "bots": {repo: [its line, then its sub-lines]} (2.3.2, P114),
                "verificaciones": {id: its cell}, "huecos": [the block's lines]}
  --essentials  the scenarios of a phase and, apart, the essential ones of the earlier phases, as JSON, for the
                verification's brief (P36)
  --repositorios  only the repositories of «Repositorios:», one «owner/name» per line (the session attaches those it lacks
                before reading; 2.2.0)
  --hueco       (P108) one line from the configuration alone, without reading GitHub: «vale hasta AAAA-MM-DD» («Vence»
                includes that day), «vencido el AAAA-MM-DD» or «no está en la configuración»; exits with 0 only with
                «vale hasta»
  --cuenta      with --save, the account that saves: if it neither answers for the project nor collaborates in it, nothing
                is read or saved and it exits with 4

Exits with 0 when the entry is complete, 3 when something could not be read (then it is not saved), 4 when --cuenta does
not write in the project, and 2 when the root, the project or the arguments are not usable. `audit.py` imports the reading helpers from here.
"""
import argparse, datetime, json, pathlib, re, sys, unicodedata, urllib.parse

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
from context_core.development import (development_section, PLATFORM, REPOSITORY_CONFIG, PLAN, FOLLOW_UP,  # noqa: E402,F401
                                      TO_BUILD, DESIGN, ARCHITECTURE)
from context_core.dev_view import read_plan, read_follow_up, scenarios_to_verify, phase_notes, step_five_evals  # noqa: E402
from context_core import github  # noqa: E402
from context_core.compat import registro_personas, fila_cuentas, escriben_en  # noqa: E402

ID = r"[A-Za-z]+\d+[A-Za-z]?"
CHECK = "pruebas de aceptación"   # the acceptance check's name (audit.py)
PER_PAGE = 100
FIRST_WINDOW = 30   # days a first follow-up looks back
HEADER = ('---\nestado: vigente\nactualizado: {date}\naportacion: "El seguimiento del desarrollo: cada pieza con su estado '
          'desde GitHub, lo que publicó quien no acepta y lo unido fuera del plan."\nbasado_en: []\n---\n\n# Seguimiento\n\n')


class Failure(Exception):
    """The root, the project or the plan cannot be read: exit 2."""


# ---------- reading the memory (audit.py uses these too) ----------
def nfc(t):
    return unicodedata.normalize("NFC", t or "")


def fold(t):
    t = unicodedata.normalize("NFKD", t or "")
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip().lower()


def read(p):
    try:
        return nfc(p.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n"))
    except OSError:
        return None


def in_root(root, rel):
    """A path the section names, without leaving the root: one with «..» that leaves it raises Failure."""
    base = root.resolve()
    p = (root / rel).resolve()
    if p != base and base not in p.parents:
        raise Failure(f"«{rel}» leaves the root: nothing is read or written outside it")
    return root / rel


def _mirror():
    """The plugin's mirror.py (two folders above the skill's); None if it is not there, as when the script was downloaded alone."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        import mirror
        return mirror
    except Exception:
        return None
    finally:
        sys.path.pop(0)


def check_in_copy(root, rel):
    """On a copy made by mirror.py (2.0.0, P55), whether a path exists is said by the computer (what was registered, what
    is new, what was returned and the listing of its folder), never by what was copied. What exists there and is not in
    the copy stops the follow-up: reading it as absent would give another «desde» or write over what is there. Outside a
    copy, nothing."""
    mir = _mirror()
    if mir is None or not mir.es_copia(root):
        return
    known = mir.existe(root, rel)
    if known is None:   # no noted listing covers it: not knowing is not «absent» (2.1.0, review of P87)
        raise Failure(f"no listing covers «{rel}»: list its folder (mirror.py carpetas), note it with mirror.py listado and repeat")
    if known and not (root / rel).is_file():
        raise Failure(f"«{rel}» exists in the folder but is not in the copy: bring it with device_stage_files and repeat")


def org_tz(root):
    """The organisation's time zone («Zona horaria:» of guia.md; Mexico City if there is none)."""
    g = read(root / "guia.md") or ""
    m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})", g, re.M | re.I)
    tz = None
    try:
        from zoneinfo import ZoneInfo
        for name in ([m.group(1)] if m else []) + ["America/Mexico_City"]:
            try:
                tz = ZoneInfo(name)
                break
            except Exception:
                continue
    except ImportError:
        pass
    return tz or datetime.timezone(datetime.timedelta(hours=-6))   # Mexico City has no summer time since 2022


def today(root):
    """Today in the organisation's time zone."""
    return datetime.datetime.now(org_tz(root)).date().isoformat()


def local_day(stamp, tz):
    """The day of a GitHub time (UTC, «…Z») in the organisation's time zone; its first ten characters if unreadable."""
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(tz).date().isoformat()
    except (ValueError, AttributeError, TypeError):
        return (stamp or "")[:10]


def section(root, project):
    """The project's «Desarrollo» section, with its fixed paths (context_core.development_section)."""
    source = read(root / project / "proyecto.md")
    if source is None:
        raise Failure(f"cannot read {project}/proyecto.md in {root}")
    sec = development_section(source, project)
    if not sec.found:
        raise Failure(f"{project}/proyecto.md has no «## Desarrollo» section: it is not a development project")
    return sec


def writes_in(root, project, account):
    """Whether the account writes in the project: its area's row of guia.md (Responsable, Colabora or the old Cuenta cell)
    or the «Responsable:» and «Colabora:» lines of its «Quién participa», the rule close.py uses (P57): the follow-up is
    saved only where the account writes (2.2.0)."""
    account = (account or "").strip().lower()
    guide = read(root / "guia.md") or ""
    reg = registro_personas(guide)
    key = lambda t: unicodedata.normalize("NFC", t).casefold()   # as parse.py compares names: an accented area may come in NFD
    area = key(project.split("/", 1)[0])
    m = re.search(r"^##\s+Áreas\s*$(.*?)(?=^##\s|\Z)", guide, re.M | re.S)
    head, owners = None, set()
    for l in (m.group(1) if m else "").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if head is None:
            head = c
            continue
        if key(c[0].strip("`").rstrip("/")) == area:
            a_, co_, _ = fila_cuentas(head, c, reg)
            owners = set(a_) | set(co_)
            break
    tp = read(root / project / "proyecto.md") or ""
    who = re.search(r"^## Qui[eé]n participa\s*$(.*?)(?=^## |\Z)", tp, re.M | re.S)
    writers = escriben_en(who.group(1) if who else "", reg if reg.get("hay") else None)
    return account in {x.lower() for x in owners | set(writers)}


def section_path(sec, k):
    """The path of a key of the section (PLAN, FOLLOW_UP…), or None."""
    v = (sec.paths.get(k) or "").strip()
    return None if not v or v == TO_BUILD else v


def load_plan(root, sec):
    """The plan with context_core.read_plan, and each phase with its «Estado» (context_core.phase_notes)."""
    rel = section_path(sec, PLAN)
    if rel:
        check_in_copy(root, rel)
    source = read(in_root(root, rel)) if rel else None
    if source is None:
        raise Failure(f"cannot read the plan ({rel or 'the section does not name it'})")
    plan, _ = read_plan(source)
    notes = phase_notes(source)
    phases = [dict(f, estado=fold((notes.get(f["id"]) or {}).get("estado", ""))) for f in plan["fases"]]
    return plan, phases


# ---------- GitHub, by REST ----------
class GitHub(Exception):
    pass


def gh(path, **q):
    """GET of GitHub's REST API over HTTPS (context_core.github, 2.2.0, P81): never `gh`, which signs in with the
    computer's saved login."""
    try:
        return github.get(path, **q)
    except github.GitHubError as e:
        raise GitHub(e.message)


def pages(path, limit, **q):
    """Every item of a paged list, up to `limit` pages. (items, complete)"""
    try:
        return github.pages(path, limit, per_page=PER_PAGE, **q)
    except github.GitHubError as e:
        raise GitHub(e.message)


def login(u):
    return str((u or {}).get("login") or "") if isinstance(u, dict) else str(u or "")


def read_repository(repo, since, limit):
    """What the follow-up needs of one repository. Raises GitHub if it cannot be read."""
    info = gh(f"repos/{repo}")
    branch = info.get("default_branch") or "main"
    pulls, complete = pages(f"repos/{repo}/pulls", limit, state="all", base=branch, sort="created", direction="desc")
    releases, rel_complete = pages(f"repos/{repo}/releases", limit)
    releases = [r for r in releases if not r.get("draft") and not r.get("prerelease") and r.get("published_at")]
    merged_by = {}
    cut = since
    if not cut:   # a first follow-up asks who merged only the last FIRST_WINDOW days of merges, not the whole history
        last = max((p["merged_at"][:10] for p in pulls if p.get("merged_at")), default="")
        cut = (datetime.date.fromisoformat(last) - datetime.timedelta(days=FIRST_WINDOW)).isoformat() if last else ""
    if not releases:   # publishing is merging: who merged what was merged since the previous entry (or that window)
        for p in pulls:
            if p.get("merged_at") and p["merged_at"][:10] >= cut:
                merged_by[p["number"]] = login((gh(f"repos/{repo}/pulls/{p['number']}") or {}).get("merged_by"))
    return {"repo": repo, "branch": branch, "pulls": pulls, "releases": releases, "merged_by": merged_by,
            "complete": complete and rel_complete, "cut": cut}


# ---------- the plan's rule ----------
def pieces_in(title):
    """(ids, kind) of a pull request's title: kind is «pieza», «reversion», «escenarios», «kit» or «otro»."""
    t = (title or "").strip()
    n = 0
    while True:
        m = re.match(r'^Revert\s+"(.*)"\s*$', t)
        if not m:
            break
        t, n = m.group(1), n + 1
    if re.match(r"^\s*Escenarios\s*·", t):
        return [], "escenarios"
    if re.match(r"^\s*Kit\s*·", t):
        return [], "kit"
    m = re.match(rf"^\s*({ID}(?:\s*\+\s*{ID})*)\s*·", t)
    ids = re.findall(ID, m.group(1)) if m else []
    return ids, ("reversion" if n % 2 else "pieza") if ids else "otro"


def norm(pid, known):
    return next((k for k in known if k.lower() == pid.lower()), pid)


def states(plan_ids, repos):
    """{piece: state} by the plan's rule, from every repository's pull requests and releases."""
    events = {p: [] for p in plan_ids}   # (time, kind, publishes_at or None)
    open_ = set()
    for d in repos:
        rel_times = sorted(r["published_at"] for r in d["releases"])
        for p in d["pulls"]:
            ids, kind = pieces_in(p.get("title"))
            for pid in (norm(i, plan_ids) for i in ids):
                if pid not in events:
                    continue
                if p.get("state") == "open":
                    open_.add(pid)
                elif p.get("merged_at"):
                    pub = p["merged_at"] if not rel_times else next((t for t in rel_times if t >= p["merged_at"]), None)
                    events[pid].append((p["merged_at"], kind, pub))
    out = {}
    for pid in plan_ids:
        last = max(events[pid]) if events[pid] else None
        if last is None:
            out[pid] = "en curso" if pid in open_ else "pendiente"
        elif last[1] == "reversion":
            out[pid] = "en curso" if pid in open_ else "revertida"
        else:
            out[pid] = "entregada" if last[2] else "unida"
    return out


def pull_requests(plan_ids, repos):
    """{piece: "organización/repositorio#n"}: the newest open or merged pull request that names each piece, which the
    board's chip links (fixes of Juanjo's reading of F13). One closed without merging is left out."""
    best = {}
    for d in repos:
        for p in d["pulls"]:
            if not (p.get("state") == "open" or p.get("merged_at")):
                continue
            ids, _ = pieces_in(p.get("title"))
            k = (p.get("created_at") or "", p["number"])
            for pid in (norm(i, plan_ids) for i in ids):
                if pid in plan_ids and (pid not in best or k > best[pid][0]):
                    best[pid] = (k, f"{d['repo']}#{p['number']}")
    return {pid: best[pid][1] for pid in plan_ids if pid in best}


def pull_request_states(plan_ids, repos):
    """{piece: "abierto" | "unido"} of the same pull request `pull_requests` gives (2.3.5, P119): the close decides by
    the session's own pull request, not by the piece's state, which an earlier merge keeps «entregada» while a newer
    pull request of the same piece is still open."""
    best = {}
    for d in repos:
        for p in d["pulls"]:
            if not (p.get("state") == "open" or p.get("merged_at")):
                continue
            ids, _ = pieces_in(p.get("title"))
            k = (p.get("created_at") or "", p["number"])
            for pid in (norm(i, plan_ids) for i in ids):
                if pid in plan_ids and (pid not in best or k > best[pid][0]):
                    best[pid] = (k, "unido" if p.get("merged_at") else "abierto")
    return {pid: best[pid][1] for pid in plan_ids if pid in best}


VERSION = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


def version_of(title):
    """The version a pull request's title carries (2.2.4, P92): its last « · » segment when that is a version number,
    kept as written; "" otherwise («P77 · the invitation comes as a box», «Versión 2.0.0 · release.sh»)."""
    last = (title or "").split(" · ")[-1].strip() if " · " in (title or "") else ""
    return last if VERSION.match(last) else ""


def versions(plan_ids, repos, st):
    """{piece: version} of the newest merged pull request that delivered each piece (P92). Only a piece «entregada» or
    «unida» carries one: pending, in progress and reverted give none, whatever an open pull request's title says."""
    best = {}
    for d in repos:
        for p in d["pulls"]:
            if not p.get("merged_at"):
                continue
            ids, kind = pieces_in(p.get("title"))
            if kind != "pieza":
                continue
            for pid in (norm(i, plan_ids) for i in ids):
                if pid in plan_ids and (pid not in best or p["merged_at"] > best[pid][0]):
                    best[pid] = (p["merged_at"], version_of(p.get("title")))
    return {pid: best[pid][1] for pid in plan_ids
            if pid in best and best[pid][1] and st.get(pid) in ("entregada", "unida")}


# ---------- the kit of each repository (2.2.4, P93) ----------
KIT_FILES = ("CLAUDE.md", ".github/workflows/pruebas-aceptacion.yml")
REVIEWED = ("how it is reviewed", "como se revisa")
TESTED = ("how it is tested", "como se prueba")
LIGHT_PATH = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?(?:the light path|el camino ligero)\b", re.I)
BY_LEVEL = re.compile(r"^\s*\*\*(?:tests by level|pruebas por nivel)\b", re.I)   # 2.4.0, P132
LEVEL_NOTICE = "title=Nivel::"                                                     # 2.4.0, P131
MAIN_ISSUE = "Las pruebas de aceptación fallan en main"                             # 2.4.0, P131: the job «aviso»
RULES_HEAD = "**Las reglas de cada repositorio:**"


def content(repo, path, branch):
    """The text of one file of the repository at its default branch, or None if GitHub says it is not there (404).
    Raises GitHub with «sin comprobar: <motivo>» for any other refusal: the follow-up then saves nothing."""
    try:
        d = github.get(f"repos/{repo}/contents/{urllib.parse.quote(path)}", ref=branch)
    except github.GitHubError as e:
        if e.http == 404:
            return None
        raise GitHub(f"sin comprobar: {path}: {e.message}")
    if not isinstance(d, dict) or d.get("type") not in (None, "file"):
        return None
    if d.get("encoding") not in (None, "base64") or (not d.get("content") and (d.get("size") or 0) > 0):
        raise GitHub(f"sin comprobar: {path}: demasiado grande para leerlo por la API")   # GitHub gives no content over 1 MB
    try:
        import base64
        return base64.b64decode(re.sub(r"\s", "", d.get("content") or "")).decode("utf-8", "replace")
    except ValueError:
        raise GitHub(f"sin comprobar: {path}: GitHub no lo dio en base64")


def _row_cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def read_kit(claude, control):
    """The state of one repository's rules (2.2.4, P93, second version), from its CLAUDE.md and its acceptance control:
    «sin reglas» (no CLAUDE.md, or one without the kit's table), «sin control de pruebas», «anteriores» (a control
    without ready_for_review, whatever CLAUDE.md says; since 2.4.0, also a control without the level's annotation or a
    CLAUDE.md without «**Tests by level**», P131 and P132), «incompletas» (without the rules' sentence on how a version
    travels) or «al día». No text of either file is kept: what comes from a repository is data."""
    cells = set()
    for line in (claude or "").splitlines():
        if line.lstrip().startswith("|"):
            c = _row_cells(line)
            if len(c) >= 2:
                cells.add(fold(c[0]).strip("*` "))
    if claude is None or not any(k in cells for k in REVIEWED) or not any(k in cells for k in TESTED):
        return "sin reglas"
    if control is None:
        return "sin control de pruebas"
    if not any("ready_for_review" in l.split("#", 1)[0] for l in control.splitlines()):   # not in a comment
        return "anteriores"
    code = [l.split("#", 1)[0] for l in control.splitlines()]
    if not any(LEVEL_NOTICE in l for l in code) or not any(MAIN_ISSUE in l for l in code) or \
            not any(re.match(r"^\s*push:\s*$", l) for l in code) or \
            not any(BY_LEVEL.match(l) for l in claude.splitlines()):
        return "anteriores"
    if not any(LIGHT_PATH.match(l) for l in claude.splitlines()):
        return "incompletas"
    return "al día"


def kit_of(repo, branch):
    """(the state of the repository's rules, the text of its acceptance control or None, the text of its CLAUDE.md or None)."""
    claude, control = (content(repo, f, branch) for f in KIT_FILES)
    return read_kit(claude, control), control, claude


# ---------- the design kept up to date (2.3.6, P90) ----------
DESIGN_HEAD = "**Diseño:**"
DESIGN_LINE = re.compile(r"^[ \t>*_-]*\**\s*Design\s*:\s*\**\s*(.*?)\s*$", re.M)
UNCHANGED = re.compile(r"^unchanged\.?$", re.I)
# «<section> changed, yes of <Name>»; several sections, each «changed» with a note in parentheses, are one line too
# («A changed (why) and B changed (why), yes of …», platform#148 and #155): the sections are all before «, yes of». The
# regex stays linear (no nested repetition: a long line without «, yes of» must not hang), and changed_sections() checks
# the rest
CHANGED = re.compile(r"^(.+?)\s*,\s*yes of\s+(.+?)\.?$", re.I)
CHANGED_WORD = re.compile(r"\bchanged\b", re.I)
NOTE = re.compile(r"\s*\([^()]*\)")


def changed_sections(text):
    """The sections a «Design: … changed, yes of» line names, without their notes, or None if it is not understood: it
    must say «changed», end in it or in its note, and every note must close, with none inside another."""
    bare = NOTE.sub("", text).strip()
    if "(" in bare or ")" in bare or not CHANGED_WORD.search(bare) or not re.search(r"\bchanged$", bare, re.I):
        return None
    return re.sub(r"\s+", " ", CHANGED_WORD.sub("", bare)).strip(" ,")
UPDATED = re.compile(r"\A---\n(?:(?!---\n).*\n)*?actualizado:\s*['\"]?(\d{4}-\d{2}-\d{2})")


def asks_design(claude):
    """Whether the repository's CLAUDE.md asks for the line «Design:» (rule 6 since decisionbits-product/method#2026-12-07-3)."""
    return bool(claude) and bool(re.search(r"[«`\"']Design:", claude))


def updated_of(text):
    """The «actualizado» of a document's header, or None."""
    m = UPDATED.search((text or "").replace("\r\n", "\n"))
    return m.group(1) if m else None


def design_lines(d, since, design_date, tz=None):
    """The merged pieces' pull requests since the previous entry whose line «Design:» is missing or not understood, and
    those that changed the design after its last update. Reverts, «Escenarios ·», «Kit ·» and bots' do not warn."""
    out = []
    for p in sorted(d["pulls"], key=lambda p: p["number"]):
        if not p.get("merged_at") or (since and p["merged_at"][:10] < since) or is_bot(p):
            continue
        if pieces_in(p.get("title"))[1] != "pieza":
            continue
        ref = f"{d['repo']}#{p['number']} «{p.get('title')}»"
        found = DESIGN_LINE.findall((p.get("body") or "").replace("\r\n", "\n"))
        if not found:
            out.append(f"{ref} sin línea Design:")
            continue
        v = found[-1].strip().strip("*").strip()
        m = CHANGED.match(v)
        if UNCHANGED.match(v):
            continue
        sections = changed_sections(m.group(1)) if m else None
        if not sections:
            out.append(f"{ref}: línea Design: no se entiende ({short(v)})")
        elif design_date and local_day(p.get("created_at") or p["merged_at"], tz or org_tz(pathlib.Path("."))) > design_date:
            out.append(f"{ref} cambió {sections} y el diseño no se ha puesto al día (actualizado {design_date})")
    return out


def design_block(root, sec, project, repos, claudes, since):
    """The lines of the block «Diseño»: the design to create, the pull requests' «Design:» lines, and an architecture older
    than the design. Empty when there is nothing to say. What it cannot read is said in a line, never stops the follow-up."""
    out = []
    tz = org_tz(root)

    def date_of(rel, what):
        try:
            check_in_copy(root, rel)
        except Failure as e:
            out.append(f"no se pudo leer {what} ({rel}): {e}")
            return None
        text = read(in_root(root, rel))
        if text is None:
            out.append(f"{what} no está: {rel}")
            return None
        d = updated_of(text)
        if d is None:
            out.append(f"{what} no dice cuándo se actualizó («actualizado:»): {rel}")
        return d

    rel = (sec.paths.get(DESIGN) or "").strip()
    design_date = None
    if not rel or rel == TO_BUILD:
        out.append("falta el diseño: la sección «Desarrollo» de proyecto.md " + ("dice «Diseño: por crear»" if rel else "no tiene «Diseño:»"))
    else:
        design_date = date_of(rel, "el diseño")
    for d in repos:
        if asks_design(claudes.get(d["repo"])):
            out += design_lines(d, since, design_date, tz)
    arch = section_path(sec, ARCHITECTURE)
    if design_date and arch:
        try:
            check_in_copy(root, arch)
            arch_date = updated_of(read(in_root(root, arch)))
        except Failure as e:
            out.append(f"no se pudo leer la arquitectura ({arch}): {e}")
            arch_date = None
        if arch_date and arch_date < design_date:
            out.append(f"la arquitectura ({arch_date}) es anterior al diseño ({design_date}): pide a Claude "
                       f"«genera la arquitectura de {project}»")
    return out


# ---------- the approved scenarios (2.2.5, P97) ----------
SCENARIOS_HEAD = "**Escenarios aprobados:**"
SUMMARIES = ("SUMMARY.md", "RESUMEN.md")
_ACCEPTANCE = re.compile(r"^\s*ACEPTACION\s*:\s*['\"]?([^'\"#\s]+)", re.M)
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_LEADING_IDS = re.compile(rf"^({ID}(?:\s*(?:\+|,|\by\b|\band\b)\s*{ID})*)\s*(?:·|$)")
_CONTROL_CASE = re.compile(r"^[*(\s]*(added|anadido|no se cuenta)\b")


def acceptance_folder(control):
    """The acceptance tests' folder, from the line «ACEPTACION:» of the control; None without it."""
    m = _ACCEPTANCE.search(control or "")
    if not m:
        return None
    parts = [x for x in m.group(1).split("/") if x]
    while parts and parts[0] == ".":
        parts.pop(0)
    if not parts or any(x in (".", "..") for x in parts):
        raise GitHub(f"sin comprobar: la carpeta de ACEPTACION del control no es una ruta simple ({m.group(1)})")
    return "/".join(parts)


def count_scenarios(text, plan_ids, phases=None):
    """The approved scenarios of an acceptance summary (2.2.5, P97): ({piece: n}, total, essential, rows), rows being
    the rows in the kit's form (in a scenarios table under a heading of pieces, of the plan or not), control cases
    included. A scenario is a
    row of a table whose header starts with «Title» or «Título»; a control case («Added», «Añadido», «(no se cuenta)»)
    does not count; a title ending in «(esencial)» is essential. A row belongs to the nearest heading above it that starts
    with identifiers of the plan; a lower heading without them keeps the piece, one of the same or a higher level ends it,
    and a heading of something the plan does not have («F14B») gives its rows no piece. A row under no piece counts for
    nothing; one under two pieces counts once in the total and once for each. No text of the summary is kept.
    Since 2.3.6 (P124), a heading that starts with a phase of the plan (`phases`, {phase: its pieces}, from the plan's
    «Fases») is a heading of that phase: a row under it whose title starts with identifiers of the plan counts for those
    pieces, and one that names none counts in the total and for no piece."""
    known = {fold(i): i for i in plan_ids}
    stages = {fold(k): k for k in (phases or {})}
    per, total, essential, rows = {}, 0, 0, 0
    cur, level, table, phase = None, 0, False, False
    fence = None
    for line in (text or "").splitlines():
        f = re.match(r"^\s*(```|~~~)", line)   # what is inside a code block is neither a heading nor a table
        if f or fence:
            fence = None if fence and f and f.group(1) == fence else (fence or f.group(1))
            continue
        h = _HEADING.match(line)
        if h:
            table = False
            lv, title = len(h.group(1)), re.sub(r"[*`]", "", h.group(2)).strip()
            m = _LEADING_IDS.match(title)
            if m:
                found = re.findall(ID, m.group(1))
                ids = [known[fold(x)] for x in found if fold(x) in known]
                phase = not ids and any(fold(x) in stages for x in found)
                cur, level = list(dict.fromkeys(ids)), lv
            elif cur is not None and lv <= level:
                cur, phase = None, False
            continue
        s = line.strip()
        if not s.startswith("|"):
            table = False
            continue
        cells = _row_cells(s)
        first = fold(cells[0]).strip("*` ") if cells else ""
        if not table:   # a table's header: «scen» when it is a table of scenarios, «other» for any other
            table = "scen" if first.startswith("title") or first.startswith("titulo") else "other"
            continue
        if table != "scen" or re.fullmatch(r"[-:| ]+", s):
            continue
        if cur is None:
            continue
        rows += 1   # in the kit's form: under a heading of pieces, even one the plan does not have
        if _CONTROL_CASE.match(first):
            continue
        owners = cur
        if phase:   # 2.3.6 (P124): under a phase, the row's own leading identifiers say whose it is
            m = _LEADING_IDS.match(re.sub(r"[*`]", "", cells[0]).strip())
            owners = list(dict.fromkeys(known[fold(x)] for x in re.findall(ID, m.group(1)) if fold(x) in known)) if m else []
        elif not cur:
            continue
        total += 1
        if re.search(r"\(esencial\)$", first.rstrip("*` .")):
            essential += 1
        for pid in owners:
            per[pid] = per.get(pid, 0) + 1
    return per, total, essential, rows


def scenarios_of(repo, branch, control, plan_ids, phases=None):
    """The approved scenarios of one repository, from the summary in its acceptance folder: None when it has no
    control, no summary, or one whose rows in the kit's form are all control cases («sin escenarios aprobados»);
    {ruta, sin_forma: True} when a summary is there but has no row in the kit's form (the board then says it could not
    count them, never that there are none); else {ruta, piezas: {piece: n}, escenarios, esenciales}. SUMMARY.md first;
    RESUMEN.md is read when SUMMARY.md is missing or counts nothing. Raises GitHub with «sin comprobar: …» when GitHub
    refuses a summary other than with a 404."""
    folder = acceptance_folder(control) if control is not None else None
    if not folder:
        return None
    found = None   # (path, rows) of the first summary read that counted nothing
    for name in SUMMARIES:
        path = f"{folder}/{name}"
        text = content(repo, path, branch)
        if text is None:
            continue
        per, total, essential, rows = count_scenarios(text, plan_ids, phases)
        if total:
            return {"ruta": path, "piezas": per, "escenarios": total, "esenciales": essential}
        if found is None or (rows and not found[1]):
            found = (path, rows)
    if found and not found[1]:
        return {"ruta": found[0], "sin_forma": True}
    return None


def scenarios_line(repo, s):
    if not s:
        return f"- `{repo}` — sin escenarios aprobados"
    if s.get("sin_forma"):
        return f"- `{repo}` — resumen sin la forma del kit, sin contar · {s['ruta']}"
    n = len(s["piezas"])
    return (f"- `{repo}` — {s['escenarios']} escenario{'' if s['escenarios'] == 1 else 's'} en {n} pieza{'' if n == 1 else 's'}, "
            f"{s['esenciales']} esencial{'' if s['esenciales'] == 1 else 'es'} · {s['ruta']}")


# ---------- the evals (2.3.1, P113) ----------
EVALS_HEAD = "**Evals:**"


def step_five(root, sec):
    """What step 5 of the project's configuration declares of the evals ({texto, carpeta}), or None."""
    rel = section_path(sec, REPOSITORY_CONFIG) or section_path(sec, PLATFORM)
    if not rel:
        return None
    check_in_copy(root, rel)
    text = read(in_root(root, rel))
    return step_five_evals(text) if text is not None else None


def count_evals(text):
    """The evals of a summary: the rows of its tables whose first cell is a number, outside code blocks."""
    n, fence = 0, None
    for line in (text or "").splitlines():
        f = re.match(r"^\s*(```|~~~)", line)
        if f or fence:
            fence = None if fence and f and f.group(1) == fence else (fence or f.group(1))
            continue
        s = line.strip()
        if s.startswith("|") and re.fullmatch(r"\d+", (_row_cells(s) or [""])[0].strip("*` ")):
            n += 1
    return n


def evals_of(repo, branch, folder):
    """The evals of one repository: None without a summary in the folder; {ruta, sin_forma: True} with a summary and no
    numbered row; else {ruta, evals}. SUMMARY.md first, RESUMEN.md when it is missing or counts nothing. Raises GitHub
    with «sin comprobar: …» when GitHub refuses a summary other than with a 404."""
    if not folder:
        return None
    found = None
    for name in SUMMARIES:
        path = f"{folder}/{name}"
        text = content(repo, path, branch)
        if text is None:
            continue
        n = count_evals(text)
        if n:
            return {"ruta": path, "evals": n}
        found = found or path
    return {"ruta": found, "sin_forma": True} if found else None


def evals_line(repo, e):
    if not e:
        return f"- `{repo}` — sin resumen de evals"
    if e.get("sin_forma"):
        return f"- `{repo}` — resumen sin la forma del kit, sin contar · {e['ruta']}"
    return f"- `{repo}` — {e['evals']} eval{'' if e['evals'] == 1 else 's'} · {e['ruta']}"


# ---------- the bots' pull requests and the security alerts (2.3.2, P114) ----------
BOTS_HEAD = "**Bots y alertas:**"
SEVERITY = {"critical": "crítica", "high": "alta", "medium": "media", "moderate": "media", "low": "baja"}
INCLUDES = re.compile(r"^[ \t>*_-]*\**\s*Incluye\s*:\s*\**\s*(.*?)\s*$", re.M | re.I)


def alerts_of(repo):
    """The open Dependabot alerts of a repository: {"n", "grave"} or {"motivo"} when GitHub does not let them be read
    (no permission, or turned off); never stops the follow-up."""
    try:
        rows = gh(f"repos/{repo}/dependabot/alerts", state="open", per_page=100)
    except GitHub as e:
        why = re.sub(r"\s+", " ", str(e)).replace("|", "/").strip()[:160]
        return {"motivo": "GitHub no las muestra: apagadas o sin permiso para leerlas" if why.lower() == "not found"
                else why or "GitHub no las dio"}
    if not isinstance(rows, list):
        return {"motivo": "GitHub no dio una lista"}
    rows = [a for a in rows if isinstance(a, dict) and a.get("state", "open") == "open"]
    order = list(SEVERITY)
    sev = [str(((a.get("security_advisory") or {}).get("severity")
                or (a.get("security_vulnerability") or {}).get("severity") or "")).lower() for a in rows]
    known = [s for s in sev if s in SEVERITY]
    worst = min(known, key=order.index) if known else ""
    return {"n": len(rows), "grave": SEVERITY.get(worst, ""), "mas": len(rows) >= 100}


def _days(created, date):
    try:
        return (datetime.date.fromisoformat(date) - datetime.date.fromisoformat(str(created)[:10])).days
    except ValueError:
        return None


def bots_line(d, date, alerts):
    """One repository's line of the block, with its sub-lines."""
    open_ = sorted((p for p in d["pulls"] if p.get("state") == "open" and is_bot(p)),
                   key=lambda p: (p.get("created_at") or "9", p["number"]))
    if not open_:
        txt = "ninguno abierto"
    else:
        n, old = len(open_), open_[0]
        days = _days(old.get("created_at"), date) if old.get("created_at") else None
        ago = "" if days is None else (" de hoy" if days <= 0 else f" de hace {days} día{'' if days == 1 else 's'}")
        txt = (f"1 pull request de bot abierto, #{old['number']}{ago}" if n == 1
               else f"{n} pull requests de bots abiertos, el más antiguo #{old['number']}{ago}")
    if "motivo" in alerts:
        txt += f" · alertas: sin comprobar ({alerts['motivo']})"
    elif not alerts["n"]:
        txt += " · alertas: ninguna abierta"
    else:
        n = f"{alerts['n']}{' o más' if alerts.get('mas') else ''}"
        txt += f" · alertas: {n} abierta{'' if alerts['n'] == 1 else 's'}" + (f", la más grave {alerts['grave']}" if alerts["grave"] else "")
    since = d.get("cut") or ""
    recent = [p for p in d["pulls"] if p.get("merged_at") and p["merged_at"][:10] >= since]
    bots = {p["number"]: p for p in d["pulls"] if is_bot(p)}
    subs = {}
    for p in recent:
        if is_bot(p):
            subs.setdefault(p["number"], f"#{p['number']} unido directo, sin pasar por una versión")
            continue
        for line in INCLUDES.findall((p.get("body") or "").replace("\r\n", "\n")):
            for n in map(int, re.findall(r"#(\d+)", line)):
                b = bots.get(n)
                if b and b.get("state") != "open" and not b.get("merged_at"):
                    v = version_of(p.get("title"))
                    subs[n] = f"#{n} entró con #{p['number']}" + (f" ({v})" if v else "")
    return [f"- `{d['repo']}` — {txt}"] + [f"  - {subs[n]}" for n in sorted(subs)]


def kit_line(repo, state):
    return f"- `{repo}` — reglas: {state}"


def is_bot(p):
    u = p.get("user") or {}
    return (isinstance(u, dict) and u.get("type") == "Bot") or login(u).endswith("[bot]")


def published_by_others(repos, since, accepts):
    """What someone not in «Acepta» published since the previous entry."""
    out = []
    for d in repos:
        if d["releases"]:
            for r in d["releases"]:
                who = login(r.get("author"))
                if (not since or r["published_at"][:10] >= since) and who.lower() not in accepts:
                    out.append(f"{d['repo']} · release {r.get('tag_name')}, publicado por @{who or '?'}")
        else:
            for p in d["pulls"]:
                who = d["merged_by"].get(p["number"])
                if who is not None and who.lower() not in accepts:
                    out.append(f"{d['repo']}#{p['number']} «{p.get('title')}», unido por @{who or '?'}")
    return out


def outside_plan(repos, since, plan_ids):
    out = []
    for d in repos:
        for p in d["pulls"]:
            if not p.get("merged_at") or (since and p["merged_at"][:10] < since) or is_bot(p):
                continue
            ids, kind = pieces_in(p.get("title"))
            if kind in ("escenarios", "kit"):
                continue
            strange = [i for i in ids if norm(i, plan_ids) not in plan_ids]
            if not ids or strange:
                why = f"nombra {', '.join(strange)}, que el plan no tiene" if strange else "sin pieza"
                out.append(f"{d['repo']}#{p['number']} «{p.get('title')}» ({why})")
    return out


# ---------- the entry ----------
# ---------- the verification of each piece and the accepted gaps (2.3.0, P109) ----------
VERIFICATION = re.compile(r"^[ \t>*_-]*\**\s*Verificaci[oó]n\s*:\s*\**\s*(.*?)\s*$", re.M)
CELL_MAX = 200
GAPS_HEAD = "**Huecos aceptados:**"
GAP_ID = re.compile(r"^[Hh](\d+)$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NOT_THERE = "no está en la configuración"


def verification_lines(body):
    """The «Verificación:» lines of a pull request's body (also «**Verificación:**»), in their order and with repeats:
    only their text after the label, never the rest of the body. Since 2.3.6 (P123) the last one counts: a pull request
    verified in several rounds carries one line per round."""
    return [v.strip().strip("*").strip() for v in VERIFICATION.findall((body or "").replace("\r\n", "\n"))]


def short(text):
    """A cell from a line of a body: «|» as «/», at most CELL_MAX characters."""
    t = re.sub(r"\s+", " ", (text or "").replace("|", "/")).strip()
    return t if len(t) <= CELL_MAX else t[:CELL_MAX - 1].rstrip() + "…"


def verification_of(pull):
    """(kind, cell) of one merged pull request's line «Verificación:», kind being verificada, otro_commit, no_pasa,
    no_se_pudo, sin, informe (2.3.7, P126) or no_se_entiende. The seven characters of «verificada · <commit>» are compared with its branch's
    last commit."""
    lines = verification_lines(pull.get("body"))
    if not lines:
        return "sin", "sin verificación"
    v = lines[-1]   # 2.3.6 (P123): the last round, by position, whatever the earlier ones said
    m = re.fullmatch(r"verificada\s*·\s*([0-9a-fA-F]{7,40})", v)
    if m:
        head = ((pull.get("head") or {}).get("sha") or "").lower()
        return ("verificada", "verificada") if head.startswith(m.group(1).lower()) else ("otro_commit", "verificada en otro commit")
    for kind, start in (("no_pasa", "no pasa"), ("no_se_pudo", "no se pudo verificar")):
        m = re.fullmatch(re.escape(start) + r"\s*·\s*(\S.*)", v)
        if m:
            return kind, short(f"{start} · {m.group(1)}")
    # 2.3.7 (P126): before 2.3.0 the line named a report in the memory; read as such only in a pull request merged
    # before #196 (P108), so a path in a newer one still reads «no se entiende» and P108's gate is not weakened
    report = report_of(v)
    if report and (pull.get("merged_at") or "") and pull["merged_at"] < REPORT_LINES_UNTIL:
        return "informe", short(f"en su informe · {report}")
    return "no_se_entiende", "no se entiende"


REPORT_LINES_UNTIL = "2026-12-09T15:19:30Z"   # merged_at of decisionbits/plugins#196 (2.3.0, P108)
REPORT = re.compile(r"(?:`([^`\s]+)`|\[[^\]]*\]\(([^)\s]+)\)|([^\s`\[(]+))(?=$|[ (])")


def report_of(line):
    """The file name of a report line (2.3.7, P126): its first token, without spaces, plain, between backticks or as a
    Markdown link's target, contains «/» and ends in «.md», and is followed by the end, a space or «(». None otherwise."""
    m = REPORT.match(line or "")
    path = m and next(g for g in m.groups() if g)
    if not path or "/" not in path or not path.lower().endswith(".md"):
        return None
    return path.rsplit("/", 1)[1]


def verifications(plan_ids, repos, scen):
    """{piece: its «Verificación» cell}: from its newest merged pull request; «—» without one, or for a technical
    piece (one the repositories' summaries, read in the kit's form, give no approved scenario)."""
    counted = [s for _, s in scen if s and not s.get("sin_forma")]
    with_scenarios = {pid for s in counted for pid, n in s.get("piezas", {}).items() if n}
    best = {}
    for d in repos:
        for p in d["pulls"]:
            if not p.get("merged_at"):
                continue
            ids, kind = pieces_in(p.get("title"))
            if kind == "reversion":
                continue
            for pid in (norm(i, plan_ids) for i in ids):
                if pid in plan_ids and (pid not in best or p["merged_at"] > best[pid]["merged_at"]):
                    best[pid] = p
    out = {}
    for pid in plan_ids:
        technical = bool(counted) and pid not in with_scenarios
        out[pid] = "—" if pid not in best or technical else verification_of(best[pid])[1]
    return out


def read_gaps(root, sec):
    """{id: {"hueco", "cubre", "vence", "acepto"}} of «## Huecos aceptados» of the project's configuration (P106's
    template); None when the file or the section is not there. The template's example row, in brackets, is no gap."""
    rel = section_path(sec, REPOSITORY_CONFIG) or section_path(sec, PLATFORM)
    if not rel:
        return None
    check_in_copy(root, rel)
    text = read(in_root(root, rel))
    if text is None:
        return None
    out, inside, found = {}, False, False
    for line in text.split("\n"):
        if line.startswith("## "):
            inside = fold(line[3:]) == "huecos aceptados"
            found = found or inside
            continue
        if not inside or not line.strip().startswith("|"):
            continue
        c = _row_cells(line)
        m = GAP_ID.match(c[0]) if c else None
        if m and len(c) >= 4:
            out["H" + m.group(1)] = {"hueco": c[1], "cubre": c[2], "vence": c[3], "acepto": c[4] if len(c) > 4 else ""}
    return out if found else None


def gap_state(gap, today_):
    """One line for a cited gap: «vale hasta AAAA-MM-DD» («Vence» includes that day), «vencido el AAAA-MM-DD» or «no está
    en la configuración»."""
    if gap is None:
        return NOT_THERE
    v = gap["vence"].strip()
    if not DATE.match(v):
        return f"{NOT_THERE}: su «Vence» no es una fecha ({short(v)[:40]})"
    return f"vale hasta {v}" if v >= today_ else f"vencido el {v}"


def cited_gap(cell):
    """The gap a «no se pudo verificar · <motivo>» cites, when its reason is an identifier (H2), or None."""
    m = re.fullmatch(r"no se pudo verificar · ([Hh]\d+)\b.*", cell or "")
    return "H" + m.group(1)[1:] if m else None


def gaps_block(gaps, repos, today_):
    """The lines of «**Huecos aceptados:**»: each gap with what covers it, its expiry and how many merged pull requests
    cited it; «vencido» at today's date; «citado ya vencido: #n»; a cited one the configuration does not have; whether
    the list was read whole; and last, «sin hueco que lo cubra: #n», the merged «no se pudo verificar» not covered.
    [] when there is no section and nothing cites a gap."""
    several = len(repos) > 1
    cites, uncovered, partial = {}, [], False
    for d in repos:
        partial = partial or not d.get("complete", True)
        for p in sorted(d["pulls"], key=lambda x: x.get("number") or 0):
            if not p.get("merged_at"):
                continue
            kind, cell = verification_of(p)
            if kind != "no_se_pudo":
                continue
            ref = f"{d['repo']}#{p['number']}" if several else f"#{p['number']}"
            g = cited_gap(cell)
            gap = (gaps or {}).get(g) if g else None
            if g:
                cites.setdefault(g, []).append((ref, p["merged_at"][:10]))
            if gap is None or not DATE.match(gap["vence"].strip()) or p["merged_at"][:10] > gap["vence"].strip():
                uncovered.append(ref)
    if not gaps and not cites:
        return []
    L = [GAPS_HEAD]
    for gid in sorted(set(gaps or {}) | set(cites), key=lambda x: int(x[1:])):
        gap, cs = (gaps or {}).get(gid), cites.get(gid, [])
        if gap is None:
            L.append(f"- {gid} · {NOT_THERE} · lo cita: {', '.join(r for r, _ in cs)}")
            continue
        v = gap["vence"].strip()
        n = len(cs)
        line = (f"- {gid} · lo cubre: {short(gap['cubre'])} · vence {v} · {n} pull request{'s' if n != 1 else ''} "
                f"unido{'s' if n != 1 else ''} lo cita{'n' if n != 1 else ''}")
        if not DATE.match(v):
            line += " · su «Vence» no es una fecha"
        elif v < today_:
            line += " · vencido"
        late = [r for r, when in cs if DATE.match(v) and when > v]
        if late:
            line += f" · citado ya vencido: {', '.join(late)}"
        L.append(line)
    if partial:
        L.append("- la lista de pull requests no se leyó entera: puede faltar alguna cita")
    L.append(f"- sin hueco que lo cubra: {', '.join(uncovered) or 'ninguno'}")
    return L


def gap_answer(root, project, gid):
    """`--hueco Hn`: one line, from the configuration alone (nothing is read from GitHub)."""
    sec = section(root, project)
    m = GAP_ID.match((gid or "").strip())
    gaps = read_gaps(root, sec) or {}
    return gap_state(gaps.get("H" + m.group(1)) if m else None, today(root))


def entry(date, asked_by, since, plan, st, published, outside, unread, accepts_known, prs=None, vers=None, kits=None,
          scen=None, verif=None, gaps=None, evals=None, bots=None, design=None):
    # a «|» in a title would shift the table's cells for every reader: it goes as «/»
    titles = {p["id"]: (p.get("titulo") or "").replace("|", "/") for p in plan["piezas"]}
    prs = prs or {}
    L = [f"## {date}", f"Pidió: {asked_by or 'sin decir'} · desde: {since or 'el principio'}", "",
         "| Pieza | Estado | Pull request | Versión | Escenarios |" + (" Verificación |" if verif is not None else ""),
         "|---|---|---|---|---|" + ("---|" if verif is not None else "")]
    vers, scen = vers or {}, scen or []
    count = {}
    for _, s in scen:   # 2.2.5 (P97): each piece's approved scenarios, added over the repositories
        for pid, n in (s or {}).get("piezas", {}).items():
            count[pid] = count.get(pid, 0) + n
    L += [f"| {pid}{' · ' + titles[pid] if titles.get(pid) else ''} | {s} | {prs.get(pid) or '—'} | {vers.get(pid) or '—'} "
          f"| {count.get(pid) or '—'} |" + (f" {verif.get(pid) or '—'} |" if verif is not None else "")
          for pid, s in st.items()]
    if kits:   # 2.2.4 (P93): the state of each repository's rules
        L += ["", RULES_HEAD] + [kit_line(r, k) for r, k in kits]
    if scen:   # 2.2.5 (P97): the approved scenarios of each repository; never «0»
        L += ["", SCENARIOS_HEAD] + [scenarios_line(r, s) for r, s in scen]
    if evals is not None:   # 2.3.1 (P113): only when step 5 declares «Evals:»
        L += ["", EVALS_HEAD] + [evals_line(r, e) for r, e in evals]
    if bots:   # 2.3.2 (P114): the bots' pull requests and the security alerts of each repository read
        L += ["", BOTS_HEAD] + [x for lines in bots for x in lines]
    if gaps:   # 2.3.0 (P109): the accepted gaps and the merged pull requests that cited them
        L += [""] + gaps
    if design:   # 2.3.6 (P90): only when something is said of the design
        L += ["", DESIGN_HEAD] + [f"- {x}" for x in design]
    L += ["", "**Publicado por quien no acepta:**"]
    L += [f"- {x}" for x in published] or ["- nada" if accepts_known else
                                          "- sin comparar: «Acepta» no tiene usuario de GitHub (@usuario)"]
    L += ["", "**Unido fuera del plan:**"] + ([f"- {x}" for x in outside] or ["- nada"])
    if unread:
        L += ["", "**Sin leer:**"] + [f"- {x}" for x in unread]
    return "\n".join(L) + "\n"


def run(root, project, asked_by="", limit=10):
    sec = section(root, project)
    plan, _ = load_plan(root, sec)
    plan_ids = [p["id"] for p in plan["piezas"]]
    phases = {f["id"]: list(f.get("piezas") or []) for f in plan["fases"]}   # 2.3.6 (P124)
    path = section_path(sec, FOLLOW_UP)
    if path:
        check_in_copy(root, path)
    old = read(in_root(root, path)) if path else None
    since = read_follow_up(old)[0] if old else ""
    accepts = {p.user.lower() for p in sec.roles.get("Acepta") or [] if p.user}
    repos, unread, kits, scen, alerts, claudes = [], [], [], [], {}, {}
    declared = step_five(root, sec)   # 2.3.1 (P113): the evals step 5 declares, if any
    evals = [] if declared else None
    for repo in sec.repositories:
        try:
            d = read_repository(repo, since, limit)
        except GitHub as e:
            unread.append(f"{repo}: {e}")
            continue
        if not d["complete"]:
            unread.append(f"{repo}: la lista de pull requests o de releases pasa de {limit} páginas")
        repos.append(d)
        alerts[repo] = alerts_of(repo)   # 2.3.2 (P114): what it cannot read is said in the line, never stops the save
        try:
            state, control, claudes[repo] = kit_of(repo, d["branch"])
            kits.append((repo, state))
            scen.append((repo, scenarios_of(repo, d["branch"], control, plan_ids, phases)))
            if declared:
                evals.append((repo, evals_of(repo, d["branch"], declared["carpeta"])))
        except GitHub as e:
            unread.append(f"{repo}: {e}")
    if not sec.repositories:
        unread.append("la sección no tiene «Repositorios»")
    st = states(plan_ids, repos)
    published = published_by_others(repos, since, accepts) if accepts else []
    outside = outside_plan(repos, since, plan_ids)
    date = today(root)
    prs = pull_requests(plan_ids, repos)
    vers = versions(plan_ids, repos, st)
    verif = verifications(plan_ids, repos, scen)
    gaps = gaps_block(read_gaps(root, sec), repos, date)
    bots = [bots_line(d, date, alerts[d["repo"]]) for d in repos]
    design = design_block(root, sec, project, repos, claudes, since)   # 2.3.6 (P90)
    text = entry(date, asked_by, since, plan, st, published, outside, unread, bool(accepts), prs, vers, kits, scen,
                 verif, gaps, evals, bots, design)
    return {"fecha": date, "desde": since, "piezas": st, "pull_requests": prs,
            "pr_estado": pull_request_states(plan_ids, repos), "versiones": vers,
            "verificaciones": verif, "huecos": gaps[1:], "diseno": design,
            "kit": {r: k for r, k in kits}, "escenarios": {r: s for r, s in scen}, "evals": None if evals is None else {r: e for r, e in evals},
            "bots": {b[0].split("`")[1]: [x.split(" — ", 1)[-1].lstrip(" -") for x in b] for b in bots}, "publicado": published, "fuera_del_plan": outside,
            "sin_leer": unread, "completa": not unread, "guardada": False, "ruta": path, "texto": text}


def save(root, r, project=""):
    """Only the last entry is kept (tecnologia/metodologia-desarrollo#2026-12-01-2). A file written before 2.0.0 holds
    several entries, some with notes written by hand: the first time, it is moved whole to a workshop note of the
    project, never deleted (F11's review, 1 December 2026)."""
    p = in_root(root, r["ruta"])
    p.parent.mkdir(parents=True, exist_ok=True)
    old = read(p)
    if old and len(re.findall(r"^## ", old, re.M)) > 1 and project:
        check_in_copy(root, f"{project}/taller/seguimiento-anterior.md")
        note = in_root(root, f"{project}/taller/seguimiento-anterior.md")
        body = re.sub(r"\A---\n.*?\n---\n", "", old, count=1, flags=re.S)
        if note.exists():   # never overwritten: what comes later goes on top of what was kept
            prev = read(note) or ""
            head, sep, rest = prev.partition("\n---\n\n")
            note.write_text(f"{head}{sep}{body.strip()}\n\n{rest}" if sep else body.strip() + "\n\n" + prev, encoding="utf-8")
            r["archivado"] = f"{project}/taller/seguimiento-anterior.md"
        else:
            note.parent.mkdir(parents=True, exist_ok=True)
            note.write_text(f'---\nestado: borrador\nactualizado: {r["fecha"]}\naportacion: "The follow-up entries written '
                            f'before 2.0.0, kept whole when the follow-up started keeping only its last entry."\n'
                            f'basado_en:\n  - {r["ruta"]}\n---\n\n{body.lstrip()}', encoding="utf-8")
            r["archivado"] = f"{project}/taller/seguimiento-anterior.md"
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(HEADER.format(date=r["fecha"]) + r["texto"], encoding="utf-8")
    tmp.replace(p)
    r["guardada"] = True


def essentials_of_summary(text, active, salvo):
    """The essential scenarios a verification checks besides the named pieces (2.5.0, P135), read from a repository's
    acceptance summary alone, for a project served by the Decisionbits connector, with no root: {piece: [titles]} for
    each active piece (`active`) that `salvo` does not name, with the titles of its rows ending in «(esencial)». A row
    belongs to the nearest heading that starts with identifiers, as in count_scenarios; a heading of several pieces
    («P53 + P57») gives its rows to each of them that is active and not named; control cases («Añadido:») never count.
    Raises ValueError("resumen sin la forma del kit") when no row is in the kit's form."""
    act = {fold(x) for x in active}
    named = {fold(x) for x in salvo}
    out, rows = {}, 0
    cur, level, table, fence = None, 0, False, None
    for line in (text or "").splitlines():
        f = re.match(r"^\s*(```|~~~)", line)
        if f or fence:
            fence = None if fence and f and f.group(1) == fence else (fence or f.group(1))
            continue
        h = _HEADING.match(line)
        if h:
            table = False
            lv, title = len(h.group(1)), re.sub(r"[*`]", "", h.group(2)).strip()
            m = _LEADING_IDS.match(title)
            if m:
                cur, level = list(dict.fromkeys(re.findall(ID, m.group(1)))), lv
            elif cur is not None and lv <= level:
                cur = None
            continue
        s = line.strip()
        if not s.startswith("|"):
            table = False
            continue
        cells = _row_cells(s)
        first = fold(cells[0]).strip("*` ") if cells else ""
        if not table:
            table = "scen" if first.startswith("title") or first.startswith("titulo") else "other"
            continue
        if table != "scen" or re.fullmatch(r"[-:| ]+", s) or cur is None:
            continue
        rows += 1
        if _CONTROL_CASE.match(first) or not re.search(r"\(esencial\)$", first.rstrip("*` .")):
            continue
        title = re.sub(r"[*`]", "", cells[0]).strip()
        m = _LEADING_IDS.match(title)   # a row that starts with its pieces («P01 · …», under a phase) is theirs
        for pid in (list(dict.fromkeys(re.findall(ID, m.group(1)))) if m else cur):
            if fold(pid) in act and fold(pid) not in named:
                out.setdefault(pid, []).append(title)
    if not rows:
        raise ValueError("resumen sin la forma del kit")
    return out


def active_pieces(text):
    """The identifiers of a list of active pieces: one per line, «#» lines and blanks left out."""
    return [l.split("#")[0].strip() for l in (text or "").splitlines() if l.split("#")[0].strip()]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if any(x == "--resumen" or x.startswith("--resumen=") for x in argv):   # 2.5.0 (P135): a served project's essentials, from the repository's summary alone
        return summary_main(argv)
    ap = argparse.ArgumentParser(description="The short follow-up of a development project, from GitHub.")
    ap.add_argument("raiz")
    ap.add_argument("proyecto")
    ap.add_argument("--asked-by", default="")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pages", type=int, default=10)
    ap.add_argument("--essentials", metavar="PHASE")
    ap.add_argument("--repositorios", action="store_true")
    ap.add_argument("--cuenta", default="")
    ap.add_argument("--hueco", metavar="Hn")
    ap.add_argument("--resumen", metavar="SUMMARY.md",
                    help="with --activas and --esenciales-salvo, the essentials to verify of a served project, with no root")
    a = ap.parse_args(argv)
    root, project = pathlib.Path(a.raiz), a.proyecto.strip("/")
    try:
        if a.repositorios:
            sys.stdout.write("".join(f"{r}\n" for r in section(root, project).repositories))
            return 0
        if a.hueco is not None:   # 2.3.0 (P108): whether a cited gap covers a «no se pudo verificar» today
            line = gap_answer(root, project, a.hueco)
            sys.stdout.write(line + "\n")
            return 0 if line.startswith("vale hasta") else 1
        if a.essentials:
            plan, _ = load_plan(root, section(root, project))
            sys.stdout.write(json.dumps(scenarios_to_verify(plan, a.essentials), ensure_ascii=False) + "\n")
            return 0
        if a.save and a.cuenta and not writes_in(root, project, a.cuenta):
            sys.stderr.write(f"follow_up.py: {a.cuenta} no responde por {project} ni colabora en él: el seguimiento lo "
                             "guarda una conversación de quien lo lleva. No se leyó GitHub ni se escribió nada.\n")
            return 4
        r = run(root, project, a.asked_by, max(1, a.pages))
        if a.save and r["completa"]:
            save(root, r, project)
    except Failure as e:
        sys.stderr.write(f"follow_up.py: {e}\n")
        return 2
    if a.json:
        sys.stdout.write(json.dumps({k: v for k, v in r.items() if k != "texto"}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(r["texto"])
        if a.save:
            sys.stdout.write(f"\nSaved in {r['ruta']}.\n" if r["guardada"] else "\nNot saved: something is left to read.\n")
            if r.get("archivado"):
                sys.stdout.write(f"The earlier entries went whole to {r['archivado']}.\n")
            if r["guardada"]:   # 2.2.2 (P81): the board shows it once it is synced
                sys.stdout.write("Si tienes tablero, sincronízalo para verlo.\n")
    return 0 if r["completa"] else 3


def summary_main(argv):
    """`--resumen <SUMMARY.md> --activas <file> --esenciales-salvo <P..>` (2.5.0, P135): reads neither a root nor GitHub."""
    ap = argparse.ArgumentParser(description="The essentials to verify of a served project, from its acceptance summary.")
    ap.add_argument("--resumen", required=True, metavar="SUMMARY.md")
    ap.add_argument("--activas", required=True, metavar="FILE")
    ap.add_argument("--esenciales-salvo", default="", metavar="P..",
                    help="the pieces the verification names, separated by spaces, commas or «+»")
    a = ap.parse_args(argv)
    texts = []
    for p in (a.resumen, a.activas):
        try:
            with open(p, encoding="utf-8-sig") as f:
                texts.append(f.read())
        except OSError as e:
            sys.stderr.write(f"follow_up.py: no se pudo leer {p}: {e.strerror or e}\n")
            return 2
    try:
        r = essentials_of_summary(texts[0], active_pieces(texts[1]), re.findall(ID, a.esenciales_salvo))
    except ValueError as e:
        sys.stderr.write(f"follow_up.py: {a.resumen}: {e}\n")
        return 3
    sys.stdout.write(json.dumps(r, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
