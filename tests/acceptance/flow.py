"""Common harness of P01–P03's acceptance tests (it is not a test: run.py only runs the files that start with a piece
and «_»).

What is tested is the development kit's workflow template, plugins/decisionbits-local/skills/development/templates/
pruebas-aceptacion.yml, as GitHub would run it on a pull request: a temporary git repository is set up with the pull
request's base and head, and the workflow's «run:» steps are run, in order, with its top «env:», each step's «env:» and
what GitHub puts in ${{ … }} (the pull request's base, head and title). With comprobar(env_wf=…) the test changes the
top «env:» as a project that set up the kit leaves it, and the runner changes with its «CORREDOR»;
removing «CORREDOR» with None requires pytest, the same as not declaring it. With
comprobar(ejecutables=…) it leaves repository files executable (a runner of its own, a fake node_modules/.bin/vitest).
Standard library only (Python 3.9+), reading nothing else of the plugin.

Of the workflow a subset is understood: at the top, «name», «on» (with «pull_request» and, since 2.4.0, «push»),
«permissions», «concurrency», «env» and «jobs»; jobs with «name», «runs-on», «timeout-minutes», «needs», «if»,
«permissions» and «steps», of which one is run (the first, or the one named); steps with «name», «id», «uses», «with»,
«env» and «run: |»; an «if:» in a «uses:» step, which is not run, and in a «run:» step only «github.event_name ==
'pull_request'» or «'push'», which is evaluated; one-line values, and the expressions of the event (the pull request's
base, head, title, body, author, number and draft; the event's name, the commit, the repository, the run and the token)
and a step's outputs («steps.<id>.outputs.<name>», read from what it wrote to $GITHUB_OUTPUT), only in «env». Faced with
anything else («shell:», «defaults:», another expression, another condition, a step that writes to $GITHUB_ENV or
$GITHUB_PATH) the test is not set up (exit 2) instead of running something different from what GitHub would run. A fake
`gh` goes first in the PATH: `gh api repos/<repo>/pulls/<n>` answers the pull request as it is now (`comprobar(...,
ahora=...)`), and the issues' calls of the job «aviso» answer from, and are recorded in, what `aviso()` gives it. The steps run with «bash -e», which
is what GitHub uses when the step does not say «shell:» (without pipefail: if it needs it, the step sets it), and the
template asks for bash 4 or later. The steps' environment is built from scratch (PATH, HOME, language and temporary
folder), so that the terminal's colour, PYTHONPATH or the git configuration of whoever runs it do not change the result.

A test that uses this harness exits with 0 if it passes, with 1 if it fails and with 2 if it could not be set up
(without git, without the template, without pytest with the pytest runner, without node or npx with the vitest runner):
that does not mean the piece is missing, and run.py counts it as an error.
"""
import atexit, itertools, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, traceback

RAIZ = pathlib.Path(__file__).resolve().parents[2]
YML = RAIZ / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "acceptance-tests.yml"
WORKFLOW = ".github/workflows/pruebas-aceptacion.yml"


class Montaje(Exception):
    """The test could not be set up: exits with 2."""


# ---------- temporary files: one folder per process, removed on exit ----------
_TMP = None
_counter = itertools.count(1)


def _tmp(nombre, carpeta=False):
    global _TMP
    if _TMP is None:
        _TMP = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-"))
        atexit.register(shutil.rmtree, _TMP, True)
        try:   # so that a SIGTERM also goes through atexit
            signal.signal(signal.SIGTERM, lambda *_: sys.exit(2))
        except (ValueError, OSError):
            pass
    p = _TMP / f"{nombre}-{next(_counter)}"
    if carpeta:
        p.mkdir()
    return p


# ---------- reading the template (without PyYAML) ----------
def _value(v):
    v = v.strip()
    if v[:1] in ("'", '"'):
        q = v[0]
        end = v.find(q, 1)
        if end > 0:
            rest = v[end + 1:].strip()
            if rest and not rest.startswith("#"):
                raise Montaje(f"no se entiende el valor {v!r} de la plantilla (comillas dentro de comillas)")
            return v[1:end]
    if v[:1] in ("|", ">"):
        raise Montaje(f"no se entiende el valor {v!r} de la plantilla (varias líneas)")
    m = re.search(r"\s#", v)
    return (v[:m.start()] if m else v).strip()


def _map(lineas, i, indent):
    """A «key: value» map with one single line per key, from line i, with that indentation."""
    out = {}
    while i < len(lineas):
        l = lineas[i]
        if not l.strip() or l.lstrip().startswith("#"):
            i += 1
            continue
        s = len(l) - len(l.lstrip())
        if s < indent:
            break
        if s == indent:
            m = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", l)
            if m:
                out[m.group(1)] = _value(m.group(2))
        i += 1
    return out


ON = ("pull_request", "push")
CONDICIONES = {"github.event_name == 'pull_request'": "pull_request", "github.event_name == 'push'": "push"}


def plantilla(job=None):
    """(the workflow's env, [steps]) of a job (the first, or the one named): each step is {"nombre", "id", "env", "run",
    "if", "cond"}; the «uses:» ones carry no run, and «cond» is the event a «run:» step's «if:» asks for."""
    if not YML.is_file():
        raise Montaje(f"no está la plantilla {YML.relative_to(RAIZ)}")
    lineas = YML.read_text(encoding="utf-8").split("\n")
    env = {}
    for i, l in enumerate(lineas):
        if l.startswith("env:"):
            env = _map(lineas, i + 1, 2)
            break
    def keys(indent, start=0, stop=None):
        return [(i, m.group(1)) for i, l in enumerate(lineas[start:stop], start)
                for m in [re.match(r"^" + " " * indent + r"([^\s#-][^:]*):", l)] if m]
    top = keys(0)
    for _, c in top:
        if c not in ("name", "on", "permissions", "concurrency", "env", "jobs"):
            raise Montaje(f"la plantilla usa «{c}:» arriba, que este arnés no entiende")
    pos = {c: i for i, c in top}
    if "on" not in pos or "jobs" not in pos:
        raise Montaje("la plantilla no tiene «on:» o «jobs:»")
    end_on = min([i for i, _ in top if i > pos["on"]] or [len(lineas)])
    in_on = [c for _, c in keys(2, pos["on"] + 1, end_on)]
    if "pull_request" not in in_on or any(c not in ON for c in in_on):
        raise Montaje(f"«on:» tiene que ser «pull_request» y, si acaso, «push» (tiene {', '.join(in_on) or 'otra forma'})")
    for _, c in keys(4, pos["on"] + 1, end_on):
        if c not in ("types", "branches"):
            raise Montaje(f"«on:» usa «{c}:», que este arnés no entiende")
    jobs = keys(2, pos["jobs"] + 1)
    if not jobs:
        raise Montaje("la plantilla no tiene jobs")
    names = [c for _, c in jobs]
    if job is not None and job not in names:
        raise Montaje(f"la plantilla no tiene el job «{job}»")
    at = names.index(job) if job is not None else 0
    start = jobs[at][0]
    stop = jobs[at + 1][0] if at + 1 < len(jobs) else len(lineas)
    for _, c in keys(4, start + 1, stop):
        if c not in ("name", "runs-on", "timeout-minutes", "needs", "if", "permissions", "steps"):
            raise Montaje(f"el job usa «{c}:», que este arnés no entiende")
    where = [i for i in range(start + 1, stop) if re.match(r"^\s+steps:\s*$", lineas[i])]
    if not where:
        raise Montaje("el job no tiene «steps:»")
    i = where[0]
    j = i + 1
    while j < len(lineas) and not lineas[j].strip():
        j += 1
    m = re.match(r"^(\s*)- ", lineas[j])
    if not m:
        raise Montaje("no se reconocen los pasos de la plantilla")
    ind = len(m.group(1))
    steps, current = [], None
    k = j
    while k < stop:
        l = lineas[k]
        if l.strip() and (len(l) - len(l.lstrip())) < ind:
            break
        if re.match(r"^" + " " * ind + r"- ", l):
            current = {"nombre": "", "id": "", "env": {}, "run": None, "if": False, "cond": None}
            steps.append(current)
            l = " " * (ind + 2) + l[ind + 2:]
            lineas[k] = l
        c = re.match(r"^" + " " * (ind + 2) + r"([a-z-]+):\s*(.*)$", l)
        if l.strip() and not l.lstrip().startswith("#") and (len(l) - len(l.lstrip())) == ind + 2 and not c:
            raise Montaje(f"no se entiende esta línea de un paso de la plantilla: {l.strip()[:60]}")
        if current is not None and c:
            key, rest = c.group(1), c.group(2)
            if key not in ("name", "id", "uses", "with", "env", "run", "if"):
                raise Montaje(f"el paso «{current['nombre']}» usa «{key}:», que este arnés no entiende")
            if key == "name":
                current["nombre"] = _value(rest)
            elif key == "if":
                current["if"] = True
                current["cond"] = _value(rest)
            elif key == "id":
                current["id"] = _value(rest)
            elif key == "env":
                if rest.strip():
                    raise Montaje(f"el paso «{current['nombre']}» trae su «env:» en una línea, que este arnés no entiende")
                current["env"] = _map(lineas, k + 1, ind + 4)
            elif key == "run":
                if rest.strip().startswith("|"):
                    cuerpo, n = [], k + 1
                    while n < len(lineas) and (not lineas[n].strip() or (len(lineas[n]) - len(lineas[n].lstrip())) > ind + 2):
                        cuerpo.append(lineas[n])
                        n += 1
                    while cuerpo and not cuerpo[-1].strip():
                        cuerpo.pop()
                    common = min((len(x) - len(x.lstrip()) for x in cuerpo if x.strip()), default=0)
                    current["run"] = "\n".join(x[common:] for x in cuerpo) + "\n"
                    k = n
                    continue
                if rest.strip().startswith(">"):
                    raise Montaje("un «run: >» de la plantilla no se entiende")
                current["run"] = rest + "\n"
        k += 1
    if not any(p["run"] for p in steps):
        raise Montaje("la plantilla no tiene pasos «run:»")
    for p in steps:
        if p["if"] and p["run"] is not None:
            if p["cond"] not in CONDICIONES:
                raise Montaje(f"el paso «{p['nombre']}» lleva «if: {p['cond']}», una condición que este arnés no evalúa")
            p["cond"] = CONDICIONES[p["cond"]]
        else:
            p["cond"] = None
        if p["run"] and "${{" in p["run"]:
            raise Montaje(f"el paso «{p['nombre']}» usa una expresión de GitHub dentro de «run:», que este arnés no sustituye")
        if p["run"] and re.search(r"GITHUB_(ENV|PATH)\b", p["run"]):
            raise Montaje(f"el paso «{p['nombre']}» escribe en $GITHUB_ENV o $GITHUB_PATH, que este arnés no aplica")
    return env, steps


# ---------- the pull request's repository ----------
def _clean_env():
    """An environment built from scratch: only where the programs are, the home folder, the language and the temporary
    folder. Nothing of git, of GitHub, of pytest or of the Python of whoever runs it, and git without outside configuration."""
    env = {k: v for k, v in os.environ.items()
           if k in ("PATH", "HOME", "LANG", "TMPDIR", "SYSTEMROOT") or k.startswith("LC_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=str(_tmp("xdg", carpeta=True)))
    return env


def _git(d, *a):
    r = subprocess.run(["git", "-c", "user.name=Prueba", "-c", "user.email=p@e.test", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", "-c", "core.excludesFile=/dev/null", "-c", "core.attributesFile=/dev/null",
                        "-C", str(d), *a], capture_output=True, text=True, errors="replace", env=_clean_env())
    if r.returncode != 0:
        raise Montaje(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


def _write(d, files, ejecutables=()):
    """Writes the files (None deletes). Those in «ejecutables» are left with execute permission (0755), which
    git stores in the commit as 100755."""
    for path, texto in files.items():
        p = d / path
        if texto is None:
            if p.exists():
                _git(d, "rm", "-rq", path)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        if path in ejecutables:
            p.chmod(0o755)
            if not os.access(p, os.X_OK):
                raise Montaje(f"{path} no queda ejecutable: la carpeta temporal está en un sistema de archivos noexec")


def repositorio(base, cabeza, despues=None, ejecutables=(), push=False):
    """A repository with the base (main's files) and a branch with the pull request's changes (None deletes). It carries
    the template's workflow in its place, like a repository that already set up the kit. With «despues», main receives
    those changes after the branch is cut, and what is left in the folder is the merge of both, like GitHub's checkout on
    a pull request. The paths in «ejecutables» (a list or tuple, written the same as in the base, the head or «despues»)
    are left executable in the folder and in the commits. With push=True the head is a push to main: the folder is left
    on it, as actions/checkout leaves it on a push, and origin/main points to it. Returns (folder, base sha, head sha)."""
    if not shutil.which("git"):
        raise Montaje("no hay git")
    if not isinstance(ejecutables, (list, tuple)):
        raise Montaje("ejecutables: tiene que ser una lista o tupla de rutas, no " + type(ejecutables).__name__)
    loose = [r for r in ejecutables if r not in {**base, **cabeza, **(despues or {})}]
    if loose:
        raise Montaje("ejecutables: no están en la base, la cabeza ni «despues»: " + ", ".join(map(str, loose)))
    ejecutables = frozenset(ejecutables)
    d = _tmp("repo", carpeta=True)
    _git(d, "init", "-q", "-b", "main")
    _git(d, "config", "core.fileMode", "true")
    everything = {WORKFLOW: YML.read_text(encoding="utf-8"), "app/main.py": "x = 1\n"}
    everything.update(base)
    _write(d, everything, ejecutables)
    _git(d, "add", "-A")
    _git(d, "commit", "-qm", "base")
    sha_base = _git(d, "rev-parse", "HEAD")
    _git(d, "checkout", "-qb", "pull-request")
    _write(d, cabeza, ejecutables)
    _git(d, "add", "-A")
    _git(d, "commit", "-qm", "cambio", "--allow-empty")
    sha_head = _git(d, "rev-parse", "HEAD")
    if despues:
        _git(d, "checkout", "-q", "main")
        _write(d, despues, ejecutables)
        _git(d, "add", "-A")
        _git(d, "commit", "-qm", "main sigue")
        sha_base = _git(d, "rev-parse", "HEAD")
        _git(d, "checkout", "-q", "--detach", sha_head)
        _git(d, "merge", "-q", "--no-edit", "main")
    # as actions/checkout leaves the repository on a pull request: HEAD detached and no local branches
    _git(d, "checkout", "-q", "--detach")
    _git(d, "update-ref", "refs/remotes/origin/main", sha_head if push else sha_base)
    _git(d, "branch", "-qD", "main", "pull-request")
    return d, sha_base, sha_head


_comprobado = set()


def _requirements(env, corredor=None):
    """What the steps need from the environment, with the same PATH they run with: if it is missing, it is not set up (2).
    It depends on the «CORREDOR» of the top «env:»: without it or with «pytest», pytest in the PATH's python3; with
    «vitest», node and npx; with any other value (a runner of its own, empty, another word) neither of the two, since what
    is missing is said by the control."""
    kind = "pytest" if corredor is None or corredor == "pytest" else "vitest" if corredor == "vitest" else "otro"
    if kind in _comprobado:
        return
    if not shutil.which("bash", path=env.get("PATH")):
        raise Montaje("no hay bash")
    r = subprocess.run(["bash", "-c", "echo ${BASH_VERSINFO[0]}"], capture_output=True, text=True, env=env)
    if not r.stdout.strip().isdigit() or int(r.stdout.strip()) < 4:
        raise Montaje("el bash del PATH es anterior al 4 (macOS trae el 3.2): los pasos del workflow no corren con él")
    if kind == "pytest":
        if subprocess.run(["bash", "-c", "python3 -m pytest --version"], capture_output=True, env=env).returncode != 0:
            raise Montaje("el python3 del PATH no tiene pytest (python3 -m pip install pytest): la plantilla corre las pruebas con él")
    elif kind == "vitest":
        missing = [p for p in ("node", "npx") if not shutil.which(p, path=env.get("PATH"))]
        if missing:
            raise Montaje(f"con «CORREDOR: vitest» los pasos necesitan {' y '.join(missing)} en el PATH, y no está"
                          + ("n" if len(missing) > 1 else ""))
    _comprobado.add(kind)


GH_FALSO = r'''#!/usr/bin/env python3
"""The harness's fake gh: only «gh api», answering from $GH_ESTADO and writing each call to $GH_LLAMADAS."""
import json, os, re, sys
a = sys.argv[1:]
if not a or a[0] != "api":
    sys.stderr.write("gh falso: solo «gh api»\n"); sys.exit(1)
st = json.load(open(os.environ["GH_ESTADO"], encoding="utf-8"))
method, path, fields, jq, i = None, None, {}, None, 1
while i < len(a):
    x = a[i]
    if x in ("-X", "--method"):
        method = a[i + 1]; i += 2; continue
    if x in ("-f", "-F", "--raw-field", "--field"):
        k, _, v = a[i + 1].partition("="); fields[k] = v; i += 2; continue
    if x in ("-q", "--jq"):
        jq = a[i + 1]; i += 2; continue
    if x in ("-H", "--header", "-t", "--template", "--input", "--hostname", "--cache"):
        i += 2; continue
    if x.startswith("-"):
        i += 1; continue
    if path is None:
        path = x
    i += 1
method = (method or ("POST" if fields else "GET")).upper()   # as gh: POST when it carries fields
path = (path or "").split("?")[0]
with open(os.environ["GH_LLAMADAS"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"method": method, "path": path, "fields": fields}) + "\n")


def print(*x, **k):   # gh --jq: the answer goes through jq -r
    import builtins, subprocess
    if jq is None:
        return builtins.print(*x, **k)
    r = subprocess.run(["jq", "-r", jq], input=x[0], capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr); sys.exit(1)
m = re.match(r"repos/[^/]+/[^/]+/pulls/(\d+)$", path)
if m and method == "GET":
    pr = st.get("pr")
    if isinstance(pr, int) or pr is None:
        sys.stderr.write("gh: HTTP %s\n" % (pr or 404)); sys.exit(1)
    print(json.dumps(pr)); sys.exit(0)
if re.match(r"repos/[^/]+/[^/]+/issues$", path) and method == "GET":
    if isinstance(st.get("issues"), int):
        sys.stderr.write("gh: Issues are disabled for this repo (HTTP %s)\n" % st["issues"]); sys.exit(1)
    print(json.dumps([x for x in st.get("issues", []) if x.get("state", "open") == "open"])); sys.exit(0)
if re.match(r"repos/[^/]+/[^/]+/commits/[^/]+$", path) and method == "GET" and "main" in st:
    print(json.dumps({"sha": st["main"]})); sys.exit(0)
if re.match(r"repos/[^/]+/[^/]+/issues$", path) and method == "POST":
    print(json.dumps({"number": 900})); sys.exit(0)
if re.match(r"repos/[^/]+/[^/]+/issues/\d+(/comments)?$", path) and method in ("POST", "PATCH"):
    print(json.dumps({"ok": True})); sys.exit(0)
sys.stderr.write("gh falso: no conoce %s %s\n" % (method, path)); sys.exit(1)
'''


def _gh_falso(estado):
    """A folder with the fake gh, the state it answers from and where it writes its calls: (folder, calls file)."""
    d = _tmp("gh", carpeta=True)
    (d / "gh").write_text(GH_FALSO, encoding="utf-8")
    (d / "gh").chmod(0o755)
    (d / "estado.json").write_text(__import__("json").dumps(estado), encoding="utf-8")
    llamadas = d / "llamadas.jsonl"
    llamadas.write_text("", encoding="utf-8")
    return d, llamadas


def llamadas_de(f):
    """The fake gh's calls, each {"method", "path" (without the query), "fields"}."""
    import json
    return [json.loads(l) for l in pathlib.Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]


def _outputs(f):
    """What a step wrote to $GITHUB_OUTPUT: «k=v» lines and «k<<EOF» blocks."""
    out, lines, i = {}, pathlib.Path(f).read_text(encoding="utf-8").split("\n"), 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)<<(.+)$", l)
        if m:
            body, i = [], i + 1
            while i < len(lines) and lines[i] != m.group(2):
                body.append(lines[i]); i += 1
            out[m.group(1)] = "\n".join(body)
        elif "=" in l:
            k, _, v = l.partition("=")
            out[k] = v
        i += 1
    return out


def _environment(d, extra, corredor=None, gh=None):
    env = _clean_env()
    _requirements(env, corredor)
    if gh is not None:
        env["PATH"] = str(gh[0]) + os.pathsep + env.get("PATH", "")
        env.update(GH_ESTADO=str(gh[0] / "estado.json"), GH_LLAMADAS=str(gh[1]))
    files = {}
    for v in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_STEP_SUMMARY"):
        files[v] = _tmp(v.lower())
        files[v].write_text("", encoding="utf-8")
    env.update({k: str(v) for k, v in files.items()})
    env.update(RUNNER_TEMP=str(_tmp("runner", carpeta=True)),
               GITHUB_WORKFLOW_REF=f"prueba/repo/{WORKFLOW}@refs/pull/1/merge", GITHUB_WORKSPACE=str(d))
    env.update(extra or {})
    return env


def _expressions(v, context):
    def one(m):
        o = re.match(r"^steps\.([A-Za-z0-9_-]+)\.outputs\.([A-Za-z0-9_-]+)$", m.group(1))
        if o and "__steps__" in context:
            return context["__steps__"].get(o.group(1), {}).get(o.group(2), "")
        if m.group(1) not in context:
            raise Montaje(f"la plantilla usa la expresión «{m.group(1)}», que este arnés no conoce")
        return context[m.group(1)]
    return re.sub(r"\$\{\{\s*([^}]*?)\s*\}\}", one, v)


def comprobar(base, cabeza, titulo, extra=None, cuerpo="", autor="persona", despues=None, omitir=("Prepara el entorno",),
              env_wf=None, ejecutables=(), borrador=False, evento="pull_request", ahora=None, job=None, estado_gh=None):
    """Runs one job of the workflow and returns (exit code, output). As on GitHub, it stops at the first step that
    fails. extra: variables for the seeded tests (e.g. where they write their marks); the template's «env:» overrides
    them. despues: what main receives after the branch is cut (see repositorio). omitir: steps that are not run; by
    default the one that installs, so as not to change the environment of whoever runs the tests (the harness already
    checks that what the runner asks for is there). env_wf: changes to the template's top «env:», as a project that set
    up the kit leaves them ({"CORREDOR": "vitest", "CONFIG": None}: a value sets it, even "", and None removes the
    key); they go to the steps' environment, which is where the control reads «CORREDOR» and «CONFIG», as on GitHub.
    ejecutables: paths of the temporary repository that are left with execute permission, in the folder and in git (see
    repositorio). borrador: the pull request was a draft when the event fired (github.event.pull_request.draft).
    evento: «pull_request» or «push» (to main: the head is main's new commit); a step whose «if:» names the other event
    is skipped. ahora: what the fake gh answers for the pull request now, {"title": …, "draft": …}, or an HTTP code for
    an error; by default the title and borrador. job: the job to run, by default the first. estado_gh: the rest of what
    the fake gh answers (e.g. {"issues": [...]})."""
    template_env, steps = plantilla(job)
    effective = dict(template_env)
    for k, v in (env_wf or {}).items():
        if v is None:
            effective.pop(k, None)
        else:
            effective[k] = v
    push = evento == "push"
    d, sb, sh = repositorio(base, cabeza, despues, ejecutables, push=push)
    context = {"github.event_name": evento, "github.token": "token-falso", "github.repository": "org/repo",
               "github.server_url": "https://github.com", "github.run_id": "4242",
               "github.sha": sh, "github.ref": "refs/heads/main" if push else "refs/pull/1/merge", "__steps__": {}}
    if not push:
        context.update({"github.event.pull_request.base.sha": sb, "github.event.pull_request.head.sha": sh,
                        "github.event.pull_request.title": titulo, "github.event.pull_request.body": cuerpo,
                        "github.event.pull_request.user.login": autor, "github.event.pull_request.number": "1",
                        "github.event.pull_request.draft": "true" if borrador else "false"})
    else:
        for k in ("github.event.pull_request.base.sha", "github.event.pull_request.head.sha",
                  "github.event.pull_request.title", "github.event.pull_request.body",
                  "github.event.pull_request.user.login", "github.event.pull_request.number",
                  "github.event.pull_request.draft"):
            context[k] = ""
    estado = dict(estado_gh or {})
    estado.setdefault("pr", {"title": titulo, "draft": bool(borrador)} if ahora is None else ahora)
    gh = _gh_falso(estado)
    env = _environment(d, extra, effective.get("CORREDOR"), gh=gh)
    env.update({k: _expressions(v, context) for k, v in effective.items()})
    salida = []
    for step in steps:
        if not step["run"] or step["nombre"] in omitir:
            continue
        if step.get("cond") and step["cond"] != evento:
            continue
        e = dict(env)
        e.update({k: _expressions(v, context) for k, v in step["env"].items()})
        out = _tmp("output")
        out.write_text("", encoding="utf-8")
        e["GITHUB_OUTPUT"] = str(out)
        script = _tmp("paso.sh")
        script.write_text(step["run"], encoding="utf-8")
        r = subprocess.run(["bash", "--noprofile", "--norc", "-e", str(script)], cwd=d, env=e, capture_output=True,
                           text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=600)
        if step.get("id"):
            context["__steps__"][step["id"]] = _outputs(out)
        salida.append(f"--- paso «{step['nombre']}» (salida {r.returncode})\n{r.stdout}{r.stderr}")
        if r.returncode != 0:
            return r.returncode, "\n".join(salida + [_resumen(env)])
    return 0, "\n".join(salida + [_resumen(env)])


def _resumen(env):
    """What the steps wrote to $GITHUB_STEP_SUMMARY, at the end of the output."""
    return "--- resumen\n" + pathlib.Path(env["GITHUB_STEP_SUMMARY"]).read_text(encoding="utf-8")


def resumen(salida):
    """The summary of comprobar()'s output: what the steps wrote to $GITHUB_STEP_SUMMARY."""
    return salida.rsplit("--- resumen\n", 1)[1] if "--- resumen\n" in salida else ""


def aviso(resultado, abiertos=(), job="aviso", ultimo=None, sin_issues=False):
    """Runs the job that opens, comments or closes main's issue, after a run of main whose test job ended in
    «resultado» (success, failure, cancelled…), with «abiertos» the open issues ({"number", "title"}, and «user», by
    default the job's own, github-actions[bot]). «ultimo»: main's last commit, if it is not the run's own; «sin_issues»:
    the repository has Issues turned off (HTTP 410). Returns (exit code, output, the fake gh's calls)."""
    if shutil.which("jq") is None:
        raise Montaje("hace falta jq")
    _, steps = plantilla(job)
    d, _, sh = repositorio({"a.txt": "a\n"}, {"a.txt": "b\n"}, push=True)
    context = {"github.event_name": "push", "github.token": "token-falso", "github.repository": "org/repo",
               "github.server_url": "https://github.com", "github.run_id": "4242", "github.sha": sh,
               "github.ref": "refs/heads/main", "github.ref_name": "main", "needs.aparte.result": resultado,
               "__steps__": {}}
    gh = _gh_falso({"issues": 410 if sin_issues else
                    [dict({"user": {"login": "github-actions[bot]"}}, **x, state="open") for x in abiertos],
                    "main": ultimo or sh})
    env = _environment(d, None, gh=gh)
    salida = []
    for step in steps:
        if not step["run"]:
            continue
        e = dict(env)
        e.update({k: _expressions(v, context) for k, v in step["env"].items()})
        script = _tmp("paso.sh")
        script.write_text(step["run"], encoding="utf-8")
        r = subprocess.run(["bash", "--noprofile", "--norc", "-e", str(script)], cwd=d, env=e, capture_output=True,
                           text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=120)
        salida.append(f"--- paso «{step['nombre']}» (salida {r.returncode})\n{r.stdout}{r.stderr}")
        if r.returncode != 0:
            return r.returncode, "\n".join(salida), llamadas_de(gh[1])
    return 0, "\n".join(salida), llamadas_de(gh[1])


# ---------- the seeded tests and what they leave ----------
def sembrada(nombre, resultado="pasa", funcion=None):
    """The text of a pytest test file with a test that leaves its mark («<nombre> <pid>») in $MARCAS and then passes,
    fails or is skipped. The function does not carry the piece in its name, so that an error that repeats the test's
    name does not seem to name the piece, unless one is asked for with «funcion». otra(texto) leaves only the function,
    to add it to another file."""
    ending = {"pasa": "    assert True\n", "falla": "    assert False, 'falla a propósito'\n",
             "saltada": "    import pytest\n    pytest.skip('saltada a propósito')\n"}[resultado]
    return ("import os\n\n\ndef " + (funcion or "test_caso_" + str(next(_counter))) + "():\n"
            f"    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
            f"        f.write('{nombre} ' + str(os.getpid()) + '\\n')\n" + ending)


def marcas():
    """A new marks file: (variables for comprobar(), function that reads [(nombre, pid)])."""
    f = _tmp("marcas")
    f.write_text("", encoding="utf-8")

    def read():
        return [tuple(l.split()) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    return {"MARCAS": str(f)}, read


def otra(texto):
    """A seeded test's function, without its «import os», to put it in a file that already has another."""
    return texto.split("\n\n\n", 1)[1]


def errores(salida):
    """The workflow's error lines: «::error::…» or «::error title=…::…»."""
    return [l for l in salida.splitlines() if re.search(r"::error( [^:]*)?::", l)]


def nombra(lineas, pieza):
    return any(re.search(r"(?<![A-Za-z0-9])" + re.escape(pieza) + r"(?![0-9])", l) for l in lineas)


def verde(rc, salida, que="el check"):
    """The problems of a case that must stay green: exit 0 and no error."""
    problemas = []
    if rc != 0:
        problemas.append(f"{que} no quedó en verde (salió con {rc})")
    if errores(salida):
        problemas.append(f"{que} dio un error: {errores(salida)[0][:160]}")
    return problemas


def plantilla_activas():
    env_wf, _ = plantilla()
    return env_wf.get("ACEPTACION", "tests/aceptacion").rstrip("/"), env_wf.get("ACTIVAS", ".github/piezas-activas.txt")


# ---------- reporting ----------
class Informe:
    def __init__(self, pieza):
        self.pieza, self.fallos, self.total = pieza, 0, 0

    def escenario(self, titulo, problemas, salida=""):
        """problemas: list of what is not met (empty if the scenario is met)."""
        self.total += 1
        if problemas:
            self.fallos += 1
            print(f"  FALLA {self.pieza} · {titulo}")
            for p in problemas:
                print(f"        porque {p}")
            if salida:
                last = [l for l in salida.splitlines() if l.strip()][-6:]
                print("        lo último que dijo el workflow:")
                for l in last:
                    print("          | " + l[:200])
        else:
            print(f"  bien  {self.pieza} · {titulo}")


def principal(pieza, cuerpo):
    """Runs cuerpo(informe) and exits with 0, 1 or 2. The last line is «RESULTADO: pasa» or «RESULTADO: falla»: run.py
    only counts an exit 0 or 1 that carries it, so that a test that does not start does not pass for one that fails."""
    rep = Informe(pieza)
    try:
        cuerpo(rep)
    except Montaje as e:
        print(f"  ERROR {pieza}: la prueba no se pudo montar: {e}")
        sys.exit(2)
    except Exception:
        print(f"  ERROR {pieza}: la prueba se rompió (es un error de la prueba, no de la pieza):")
        traceback.print_exc(file=sys.stdout)
        sys.exit(2)
    if not rep.total:
        print(f"  ERROR {pieza}: la prueba no comprobó ningún escenario")
        sys.exit(2)
    print("RESULTADO: " + ("falla" if rep.fallos else "pasa"), flush=True)
    sys.exit(1 if rep.fallos else 0)
