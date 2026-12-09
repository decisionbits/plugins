#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 1 (esencial): el presupuesto avisa, nunca bloquea.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»), for version 2.3.0 (F16):

1. El presupuesto avisa, nunca bloquea (esencial). Dados los pull requests unidos desde la fecha de `--desde`, cuando
   corre `audit.py`, entonces por cada uno mira los checks de GitHub Actions del último commit de su rama (no el commit
   de unión) y toma su tanda (check suite) más lenta, del primer check de esa tanda que empezó al último que acabó; si
   pasa de 600 segundos dice un aviso con el número del pull request, los minutos redondeados hacia arriba y el check
   más lento de esa tanda. Diez minutos justos no avisan. Ninguna fila pasa a «no cumple» por eso, el código de salida
   no cambia, y con `--escribir` la configuración queda byte a byte igual que si hubieran tardado menos.

How (the brief's contract, field 3): end to end, `collect_github.py muestra/portal --desde 2026-10-28 --auditoria`
against P07's fake GitHub, extended here with what P107 reads (a pull request's `head.sha`, the check runs of a commit,
the branch's tree and the files' contents), and then `audit.py <raíz> ventas/portal --datos <json>` over P07's sample
root, whose `configuracion.md` is P07's with the section «Cómo se trabaja» of P106's template filled in. Pull request #52's
head commit has a suite of two GitHub Actions checks, «pruebas» 09:00:00–09:06:00 and «pruebas de aceptación»
09:05:00–09:12:30: no check passes ten minutes, but the suite runs 750 s, 13 minutes rounded up, and its slowest check is
«pruebas de aceptación»; its merge commit has only a one-minute check, so reading the merge commit gives no warning.
- collect's JSON carries, for #52, `head_sha` and the check runs of that commit (contract, field 3);
- the text has a line that names 52, 13 and «pruebas de aceptación»;
- with the same data and #52's suite at 300 s (by hand), `--json` gives the same «filas», «sin_api», «sin_tocar» and
  «no_escritas», and the same exit code; `--escribir` leaves the same file byte for byte;
- by hand, with #52 alone: its suite at exactly 600 s says «dentro del presupuesto» (scenario 3's phrase, said only
  when none passes); at 601 s, a line with 52, 11 and the slowest check, and no «dentro del presupuesto».

This file also holds what the other P107_* files share: the extended fake GitHub, the base data, the configuration with
«Cómo se trabaja», the audit's runs and how the text output is read.
Usage, from the repository root: python3 -I tests/acceptance/P107_budget_warns_never_blocks.py (0 passes, 1 fails, 2
could not be set up).
"""
import atexit, copy, itertools, json, pathlib, re, shutil, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P07_audit as A  # noqa: E402  (the sample root, the fake gh and how the scripts are run)
import P106_old_lines_stay as T  # noqa: E402  (the configuration template and how a section is read)

ACTIONS = "github-actions"   # the app of a GitHub Actions check run (app.slug)
SINCE = A.LAST_AUDIT
WORKING = "Cómo se trabaja"
ONLY_COMMENTS = "Revisa: el kit; Approve: solo comenta"
NOT_USED = "Revisa: el kit; Approve: no se usa"
WITHIN = "dentro del presupuesto"

# ---------- the fake GitHub, extended ----------
# P07's fake gh answers from datos.json; these lines go right after it splits the repository's path, and answer only
# what P107 reads: commits/<sha>/check-runs («check_runs»: {sha: [runs] or an HTTP code}), git/trees/<branch>
# («arbol»: {"tree", "truncated"} or an HTTP code) and contents/<path> («archivos»: {path: text or an HTTP code}). A
# path or a sha they do not know goes on to P07's answers (404 in the end), as before.
_ANCHOR = 'rest, branch, sha = m.group(2) or "", D["rama"], D["ultimo_commit"]\n'
_EXTRA = r'''
import base64
MESSAGES = {403: "Resource not accessible by integration", 404: "Not Found", 500: "Server Error"}
m107 = re.match(r"commits/([0-9A-Za-z]+)/check-runs$", rest)
if m107:
    runs = D.get("check_runs", {}).get(m107.group(1), [])
    if isinstance(runs, int):
        error(runs, MESSAGES.get(runs, "Error"))
    reply(0, {"total_count": len(runs), "check_runs": paged(runs)})
m107 = re.match(r"git/trees/([^/]+)$", rest)
if m107 and "arbol" in D:
    t = D["arbol"]
    if isinstance(t, int):
        error(t, MESSAGES.get(t, "Error"))
    if m107.group(1) not in (branch, sha):
        error(404, "Not Found")
    entries = [{"path": p, "mode": "100644", "type": "blob", "sha": "%040x" % (n + 1), "size": 10}
               for n, p in enumerate(t["tree"])]
    folders = sorted({"/".join(p.split("/")[:k]) for p in t["tree"] for k in range(1, p.count("/") + 1)})
    entries += [{"path": f, "mode": "040000", "type": "tree", "sha": "%040x" % (900 + n)} for n, f in enumerate(folders)]
    reply(0, {"sha": sha, "url": "https://api.github.com/repos/" + D["repo"] + "/git/trees/" + sha, "tree": entries,
              "truncated": bool(t.get("truncated"))})
m107 = re.match(r"contents/(.+)$", rest)
if m107 and m107.group(1) in D.get("archivos", {}):
    v = D["archivos"][m107.group(1)]
    if isinstance(v, int):
        error(v, MESSAGES.get(v, "Error"))
    raw = v.encode("utf-8")
    reply(0, {"type": "file", "encoding": "base64", "name": m107.group(1).split("/")[-1], "path": m107.group(1),
              "size": len(raw), "content": base64.b64encode(raw).decode("ascii")})
'''
if A.FAKE_GH.count(_ANCHOR) != 1:
    raise flow.Montaje("P07's fake gh no longer has the line where P107 extends it")
A.FAKE_GH = A.FAKE_GH.replace(_ANCHOR, _ANCHOR + _EXTRA)   # what A.run writes as the fake gh, in this process only

TREE = ["README.md", "CLAUDE.md", "src/catalogo.py", "src/precios.py", ".claude/settings.json",
        ".github/workflows/pruebas-aceptacion.yml"]


def at(day, hms):
    return f"2026-11-{day:02d}T{hms}Z" if hms else None


_IDS = itertools.count(1)


def run_(name, start, end, suite, app=ACTIONS, day=3):
    """A check run as GitHub gives it in commits/<sha>/check-runs (start or end None: it has no time)."""
    return {"id": next(_IDS), "name": name, "head_sha": "",
            "status": "completed" if end else "in_progress", "conclusion": "success" if end else None,
            "started_at": at(day, start), "completed_at": at(day, end),
            "app": {"slug": app, "name": {ACTIONS: "GitHub Actions"}.get(app, app)},
            "check_suite": {"id": suite}}


def head(n):
    return f"{n:04d}" + "a" * 36


def pr(n, title, merged, files=("src/catalogo.py",), author="ana"):
    """P07's pull request, with its branch's last commit (head.sha), which is not its merge commit."""
    p = A.pr(n, title, merged, list(files), author=author)
    p["head"] = {"sha": head(n), "ref": f"rama-{n}"}
    return p


PRS = [pr(52, "P01 · Lista de productos", "2026-11-03T10:00:00Z"),
       pr(53, "Escenarios · P02", "2026-11-04T10:00:00Z", ["tests/acceptance/P02_precios.py"]),
       pr(54, "Kit · El control", "2026-11-06T10:00:00Z", [".github/workflows/pruebas-aceptacion.yml"]),
       pr(55, 'Revert "P01 · Lista de productos"', "2026-11-07T10:00:00Z"),
       pr(56, "Bump requests from 2.31 to 2.32", "2026-11-08T10:00:00Z", ["requirements.txt"], author="dependabot[bot]")]


def fast(n, seconds=240):
    """A head commit's GitHub Actions suite that takes `seconds` (two checks, the second the slowest)."""
    end = f"09:{seconds // 60:02d}:{seconds % 60:02d}"
    return [run_("secretos", "09:00:00", "09:01:00", 1000 + n), run_("pruebas", "09:00:00", end, 1000 + n)]


def github(prs=PRS, check_runs=None, tree=None, files=None, **more):
    """P07's fake GitHub with P107's: each pull request's head commit with a fast suite unless check_runs says otherwise
    ({sha: runs or HTTP code}), each merge commit with a one-minute check, and the branch's tree and files."""
    d = A.github(prs, **more)
    runs = {}
    for p in prs:
        runs[p["merge_commit_sha"]] = [run_("pruebas", "09:00:00", "09:01:00", 9000 + p["number"])]
        runs[p["head"]["sha"]] = fast(p["number"])
    runs.update(check_runs or {})
    d["check_runs"] = runs
    d["arbol"] = tree if tree is not None else {"tree": list(TREE), "truncated": False}
    d["archivos"] = dict(files or {})
    return d


def collect(problems, gh, since=SINCE):
    """collect_github.py --auditoria against the fake: (data, path of its JSON, calls to the fake) or (None, None, [])."""
    if not A.COLLECT.is_file():
        problems.append(f"collect_github.py is not at {A.COLLECT.relative_to(A.REPO)}")
        return None, None, []
    rc, out, err, seen = A.run([A.COLLECT, A.REPOSITORY, "--desde", since, "--auditoria"], gh=gh)
    try:
        data = json.loads(out)
    except ValueError:
        problems.append(f"collect_github.py exited with {rc} without a JSON on stdout: {A.last_lines(err or out)}")
        return None, None, seen
    if not isinstance(data, dict):
        problems.append("collect_github.py's JSON is not an object")
        return None, None, seen
    return data, save(data), seen


def save(data):
    p = pathlib.Path(tempfile.mkdtemp(prefix="datos-p107-")) / "github.json"
    atexit.register(shutil.rmtree, p.parent, True)
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return p


_BASE = []


def base(problems):
    """What collect_github.py --auditoria gives today for the sample's five pull requests (collected once per process):
    the base the hand-made data change. None if it could not be collected."""
    if not _BASE:
        data, _, _ = collect(problems, github())
        if data is None:
            return None
        _BASE.append(data)
    return copy.deepcopy(_BASE[0])


NEW_PR_KEYS = ("head_sha", "checks", "checks_motivo")
NEW_TOP_KEYS = ("politicas", "politicas_completo", "politicas_motivo")


def as_older(data):
    """The data as a collect_github.py before P107 gives them: without its keys."""
    d = copy.deepcopy(data)
    for p in d.get("prs") or []:
        for k in NEW_PR_KEYS:
            p.pop(k, None)
    for k in NEW_TOP_KEYS:
        d.pop(k, None)
    return d


def check(name, start, end, suite, app=ACTIONS, day=3):
    """A check as collect_github.py writes it (contract, field 3)."""
    return {"name": name, "app": app, "suite": suite, "started_at": at(day, start), "completed_at": at(day, end)}


def suite_of(seconds, suite, name="pruebas", day=3):
    """[check] of one GitHub Actions suite that takes exactly `seconds`, its slowest check being `name`."""
    end = f"{9 + (seconds // 3600):02d}:{(seconds % 3600) // 60:02d}:{seconds % 60:02d}"
    return [check("secretos", "09:00:00", "09:00:30", suite, day=day), check(name, "09:00:00", end, suite, day=day)]


def merged_pr(data, n, title=None, merged=None):
    """A merged pull request of the base data renumbered as n (title and merge date changed if given)."""
    p = copy.deepcopy(next(x for x in data["prs"] if x.get("merged_at")))
    p.update({"number": n, "title": title or f"P01 · Cambio {n}", "merge_commit_sha": f"{n:040x}"})
    if merged:
        p["merged_at"] = p["updated_at"] = merged
    return p


def with_checks(data, checks, motives=None, keep=None):
    """The data with each pull request's head_sha and checks ({number: [check] or None}); motives: {number: why};
    keep: only those numbers, in that order."""
    d = copy.deepcopy(data)
    if keep is not None:
        by = {p["number"]: p for p in d.get("prs") or []}
        d["prs"] = [by[n] if n in by else merged_pr(data, n) for n in keep]
    for p in d.get("prs") or []:
        n = p["number"]
        p["head_sha"] = head(n)
        p["checks"] = copy.deepcopy(checks.get(n, suite_of(240, 1000 + n)))
        if p["checks"] is None:
            p["checks_motivo"] = (motives or {}).get(n, "fuera de la muestra")
        else:
            p.pop("checks_motivo", None)
    d.setdefault("politicas", [])
    d.setdefault("politicas_completo", True)
    d.setdefault("politicas_motivo", "")
    return d


def with_policies(data, policies, complete=True, motive=""):
    """The data with «politicas» ([(path, text)], or None: the tree could not be read)."""
    d = copy.deepcopy(data)
    d["politicas"] = None if policies is None else [{"path": p, "texto": t} for p, t in policies]
    d["politicas_completo"] = bool(complete) and policies is not None
    d["politicas_motivo"] = motive
    return d


# ---------- the configuration ----------
def working(step5=ONLY_COMMENTS, state5="declarado · 2026-12-01"):
    """The section «Cómo se trabaja» of P106's template filled in as a project leaves it; step5 None leaves step 5 as
    the template has it, in brackets."""
    sec = T.section(T.read(T.CONFIGURATION), WORKING)
    if sec is None or T.table(sec)[0] is None:
        raise flow.Montaje("the configuration template has no section «Cómo se trabaja» with its table (P106)")
    out = []
    for l in sec:
        c = T.cells(l) if l.strip().startswith("|") else []
        if c and c[0].isdigit() and len(c) == 6 and not (c[0] == "5" and step5 is None):
            c[4] = step5 if c[0] == "5" else "En el `CLAUDE.md` del repositorio y en la configuración"
            c[5] = state5 if c[0] == "5" else "declarado · 2026-12-01"
            l = "| " + " | ".join(c) + " |"
        out.append(l)
    while out and not out[-1].strip():
        out.pop()
    return f"## {WORKING}\n" + "\n".join(out) + "\n"


def configuration(step5=ONLY_COMMENTS, state5="declarado · 2026-12-01", section=True, base_text=None):
    """P07's filled configuracion.md (or base_text) with «Cómo se trabaja» appended (section False: without it)."""
    text = A.CONFIGURATION if base_text is None else base_text
    return text + ("\n" + working(step5, state5) if section else "")


# ---------- the audit's runs ----------
def audit(problems, data, config=None, write=False, as_json=False, changes=(), files=None, script=None):
    """audit.py <raíz> ventas/portal --datos <json> over P07's sample root with that configuracion.md (data: a dict, a
    path or a list of them). Returns (rc, stdout, stderr, JSON or None, the configuration after)."""
    script = script or A.AUDIT
    if not pathlib.Path(script).is_file():
        problems.append(f"audit.py is not at {script}")
        return None, "", "", None, None
    paths = [d if isinstance(d, pathlib.Path) else save(d) for d in (data if isinstance(data, list) else [data])]
    all_files = {A.CONFIG: configuration() if config is None else config}
    all_files.update(files or {})
    r = A.make_root(list(A.WITH_CONFIG) + list(changes), all_files)
    args = [script, r, A.PROJECT]
    for p in paths:
        args += ["--datos", p]
    rc, out, err, _ = A.run(args + (["--json"] if as_json else []) + (["--escribir"] if write else []))
    what = "audit.py" + (" --json" if as_json else "") + (" --escribir" if write else "")
    j = None
    if rc not in (0, 3):
        problems.append(f"{what} exited with {rc}, not 0 (or 3): {A.last_lines(err or out)}")
    elif as_json:
        j = A.json_of(problems, "audit.py", rc, out, err, A.SHAPE)
    after = (r / A.CONFIG).read_text(encoding="utf-8") if (r / A.CONFIG).is_file() else None
    return rc, out or "", err or "", j, after


def text_of(problems, data, **kw):
    """audit.py's text output (stdout and stderr), or "" if it did not run."""
    rc, out, err, _, _ = audit(problems, data, **kw)
    return (out + "\n" + err) if rc in (0, 3) else ""


# ---------- how the text output is read ----------
def number(n):
    return re.compile(rf"(?<![0-9]){n}(?![0-9])")


def lines_with(text, *needles):
    """The lines of the text that carry every needle (a string, case-insensitive, or a compiled regex)."""
    out = []
    for l in text.splitlines():
        if all((n.search(l) if hasattr(n, "search") else n.lower() in l.lower()) for n in needles):
            out.append(l)
    return out


ROW_TOKEN = re.compile(r"(?<![A-Za-z0-9])(?:PL|R)\d+(?![0-9])")


def after_row(text, row):
    """What follows each mention of a row (R5, R10…) on its line, up to the next row's name: [segment]."""
    out = []
    for l in text.splitlines():
        for m in re.finditer(rf"(?<![A-Za-z0-9]){row}(?![0-9])", l):
            nxt = ROW_TOKEN.search(l, m.end())
            out.append(l[m.end():nxt.start() if nxt else len(l)])
    return out


SHIP = re.compile(r"approve|approvals\.ya?ml|pol[ií]tica|paso 5|claude ship", re.I)


def ship_lines(text):
    """The lines about Claude Ship's Approve and step 5."""
    return [l for l in text.splitlines() if SHIP.search(l)]


def verdicts(text):
    """The judgments said in those lines: a subset of {"cumple", "no cumple", "sin comprobar"}."""
    out = set()
    for l in ship_lines(text):
        low = l.lower()
        if "no cumple" in low:
            out.add("no cumple")
        if re.search(r"(?<!no )\bcumple\b", low):
            out.add("cumple")
        if "sin comprobar" in low:
            out.add("sin comprobar")
    return out


def show(text, n=3):
    return A.last_lines(text, n)


# ---------- the scenario ----------
SLOW = [run_("pruebas", "09:00:00", "09:06:00", 701), run_("pruebas de aceptación", "09:05:00", "09:12:30", 701),
        run_("secretos", "09:00:00", "09:02:00", 702)]


def scenarios(rep):
    problems = []
    data, path, _ = collect(problems, github(check_runs={head(52): SLOW}))
    if data is not None:
        p52 = next((p for p in data.get("prs") or [] if p.get("number") == 52), None)
        if p52 is None:
            problems.append("collect_github.py does not give #52 among the merged pull requests")
        else:
            if p52.get("head_sha") != head(52):
                problems.append(f"collect_github.py gives #52 head_sha {json.dumps(p52.get('head_sha'))}, not its "
                                f"branch's last commit {head(52)}")
            names = sorted(c.get("name") for c in (p52.get("checks") or []) if isinstance(c, dict))
            if names != sorted(["pruebas", "pruebas de aceptación", "secretos"]):
                problems.append(f"collect_github.py gives #52 the checks {json.dumps(p52.get('checks'), ensure_ascii=False)[:200]}, "
                                "not the three of its head commit")
        text = text_of(problems, path)
        if text and not lines_with(text, number(52), number(13), "pruebas de aceptación"):
            problems.append("over 600 s (#52's suite, 750 s), no line names 52, 13 minutes and its slowest check "
                            f"«pruebas de aceptación»: {show(text)}")
        quicker = with_checks(data, {52: suite_of(300, 701)})   # the same, #52's suite at 300 s (by hand)
        rc1, _, _, j1, _ = audit(problems, path, as_json=True)
        rc2, _, _, j2, _ = audit(problems, quicker, as_json=True)
        if j1 is not None and j2 is not None:
            for k in ("filas", "sin_api", "sin_tocar", "no_escritas"):
                if json.dumps(j1.get(k), sort_keys=True) != json.dumps(j2.get(k), sort_keys=True):
                    problems.append(f"«{k}» of audit.py --json changes with #52 over the budget: "
                                    f"{json.dumps(j1.get(k), ensure_ascii=False)[:200]} against "
                                    f"{json.dumps(j2.get(k), ensure_ascii=False)[:200]}")
        if rc1 is not None and rc1 != rc2:
            problems.append(f"audit.py exits with {rc1} with #52 over the budget and with {rc2} without it")
        _, _, _, _, w1 = audit(problems, path, write=True)
        _, _, _, _, w2 = audit(problems, quicker, write=True)
        if w1 is not None and w1 != w2:
            problems.append("with --escribir, configuracion.md is not byte for byte the same with #52 over the budget")
    b = base(problems)
    if b is not None:
        text = text_of(problems, with_checks(b, {52: suite_of(600, 801, "pruebas de aceptación")}, keep=[52]))
        if text and WITHIN not in text.lower():
            problems.append(f"with #52 alone at exactly 600 s, the audit does not say «{WITHIN}» (ten minutes do not "
                            f"warn): {show(text)}")
        text = text_of(problems, with_checks(b, {52: suite_of(601, 801, "pruebas de aceptación")}, keep=[52]))
        if text:
            if not lines_with(text, number(52), number(11), "pruebas de aceptación"):
                problems.append("with #52 alone at 601 s, no line names 52, 11 minutes (rounded up) and «pruebas de "
                                f"aceptación»: {show(text)}")
            if WITHIN in text.lower():
                problems.append(f"with #52 alone at 601 s, the audit says «{WITHIN}»")
    rep.escenario("El presupuesto avisa, nunca bloquea (esencial)", problems)


if __name__ == "__main__":   # the other P107_* import what they share from here
    flow.principal("P107", scenarios)
