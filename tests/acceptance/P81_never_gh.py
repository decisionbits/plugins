#!/usr/bin/env python3
"""P81 · Never the computer's login (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

6. (esencial) Never the computer's login. Given `gh` is installed and signed in on the computer, when the follow-up runs,
   then no `gh` process is started and the token, if any, appears in no file and no output.

How it is called (decided in the scenarios' brief): plugins/decisionbits-local/skills/development/follow_up.py keeps its
CLI (`<root> <area/project> --asked-by "<Name>" [--save]`) and reads GitHub's REST API over HTTPS with Python's standard
library, at https://api.github.com or at the address in DECISIONBITS_GITHUB_API, with no credential of its own. «The
token, if any» is, since Juanjo's yes of 2026-12-06 («Sin token, privados desde la nube»: the plugin keeps no token), the
computer's: GH_TOKEN and GITHUB_TOKEN set to a recognizable value, as a signed-in `gh` or a shell would have them; it
must be sent in no request and appear in no file and no output.
Here DECISIONBITS_GITHUB_API points at a fake GitHub written in this file (http.server in a thread, 127.0.0.1, port 0)
that answers the paths the old `gh api` calls asked for (the ones tests/session/test_follow_up.py fakes), and a fake
`gh` first in the PATH leaves a mark if anything runs it. The network is closed with a proxy that does not exist, except
for 127.0.0.1. Added beyond the scenario: collect_github.py starts no `gh` either, nor sends or prints the computer's
token; no request carries Authorization.

This file also keeps what P81's script-side tests share (the fake GitHub, the sample root of test_follow_up.py copied as
P69 copies it, and how a script is run against both): the other P81_* import it. How each scenario is read is in
SUMMARY.md.
Usage, from the repository root: python3 -I tests/acceptance/P81_never_gh.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import atexit, json, os, re, shutil, subprocess, tempfile, threading, urllib.parse  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "decisionbits-local"
DEVELOPMENT = PLUGIN / "skills" / "development"
FOLLOW_UP = DEVELOPMENT / "follow_up.py"
COLLECT = DEVELOPMENT / "collect_github.py"
BOARD_TASK = PLUGIN / "skills" / "board-task" / "SKILL.md"
GENERATOR = PLUGIN / "skills" / "board" / "build_view.py"

PORTAL, REPOSITORY = "ventas/portal", "muestra/portal"
FOLLOW_UP_PATH = "ventas/portal/entregables/seguimiento.md"
TOKEN = "ghp_P81pruebaQueNoSeVe7c4e1a9b"   # recognizable: it must appear in no output and no file
MACHINE_ENV = ("GH_TOKEN", "GITHUB_TOKEN")   # the computer's credentials, which the scripts never use
API_ENV = "DECISIONBITS_GITHUB_API"

# ---------- the sample root of tests/session/test_follow_up.py, copied (as P69 copies it) ----------
PROJECT = """---
estado: vigente
actualizado: 2026-11-20
---

# Portal

## Quién participa
Responsable: Ana Pérez

## Desarrollo
Repositorios: muestra/portal

Diseño: ventas/portal/entregables/diseno.md

Prototipos: https://ejemplo.test/prototipo

Acepta: Ana Pérez (ana@muestra.test, @ana)

Construye: Luis Gómez (luis@muestra.test, @luis)
"""

PLAN = """---
estado: vigente
actualizado: 2026-11-20
---

# Plan

## Fases
| Fase | Qué podrá hacer quién | Versión | Listo cuando |
|---|---|---|---|
| F1 · Catálogo | ver productos | 1.0.0 | se ven |
| F2 · Pedidos | pedir | 1.1.0 | se pide |

## Piezas
| Pieza | Fase | Qué entrega |
|---|---|---|
| P01 · Lista | F1 | la lista |
| P02 · Precios | F1 | los precios |
| P03 · Pedido | F2 | el pedido |
| P04 · Pago | F2 | el pago |

## Hecha cuando
### P01 · Lista
Aprobó: Ana Pérez, 2026-11-10
- **Se ve la lista (esencial)**
  Dado x Cuando y Entonces z

### P03 · Pedido
Aprobó: Ana Pérez, 2026-11-10
- **Se pide**
  Dado x Cuando y Entonces z
"""

PREVIOUS = ("---\nestado: vigente\nactualizado: 2026-11-30\n---\n\n# Seguimiento\n\n## 2026-11-30\nPidió: Ana Pérez\n\n"
            "| Pieza | Estado | Pull request |\n|---|---|---|\n| P01 | en curso | muestra/portal#1 |\n")


def pr(n, title, merged=None, state="closed", user="luis", typ="User"):
    return {"number": n, "title": title, "state": "open" if state == "open" else "closed", "merged_at": merged,
            "user": {"login": user, "type": typ}}


# the pull requests of test_follow_up.py: P01 merged, P02 open, P03 merged and reverted, P04 closed without merging
PULLS = [pr(1, "P01 · Lista", "2026-11-18T10:00:00Z"), pr(2, "P02 · Precios", state="open"),
         pr(3, "P03 · Pedido", "2026-11-18T11:00:00Z"), pr(4, 'Revert "P03 · Pedido"', "2026-11-19T09:00:00Z"),
         pr(5, "Arregla la portada", "2026-11-19T10:00:00Z"), pr(6, "Escenarios · P02", "2026-11-19T11:00:00Z"),
         pr(7, "Bump actions/checkout", "2026-11-19T12:00:00Z", user="dependabot[bot]", typ="Bot"),
         pr(8, "P09 · Exportar", "2026-11-19T13:00:00Z"), pr(9, "P04 · Pago", None)]
MERGED_BY = {1: "ana", 3: "ana", 4: "ana", 5: "luis", 6: "ana", 7: "ana", 8: "ana"}
STATES = {"P01": "entregada", "P02": "en curso", "P03": "revertida", "P04": "pendiente"}   # without releases


def routes(repository=REPOSITORY, pulls=PULLS, merged_by=MERGED_BY, releases=()):
    """What GitHub's REST API answers for a repository, keyed by path without the leading «/» (as test_follow_up.py)."""
    r = {f"repos/{repository}": {"full_name": repository, "default_branch": "main", "private": False},
         f"repos/{repository}/pulls": list(pulls), f"repos/{repository}/releases": list(releases)}
    for n, who in merged_by.items():
        r[f"repos/{repository}/pulls/{n}"] = {"number": n, "merged_by": {"login": who}}
    return r


def _tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
    atexit.register(shutil.rmtree, d, True)
    return d


def follow_up_root(previous=None, extra=None):
    """test_follow_up.py's sample root in a temporary folder; previous: the text of an earlier seguimiento.md; extra:
    {path: text} added. Returns the root."""
    r = _tmp("aceptacion-p81-") / "raiz"
    (r / "ventas/portal/entregables").mkdir(parents=True)
    (r / "guia.md").write_text("# Muestra\n\nZona horaria: UTC\n", encoding="utf-8")
    (r / "ventas/portal/proyecto.md").write_text(PROJECT, encoding="utf-8")
    (r / "ventas/portal/entregables/plan.md").write_text(PLAN, encoding="utf-8")
    (r / "ventas/portal/entregables/diseno.md").write_text("# Diseño\n", encoding="utf-8")
    if previous is not None:
        (r / FOLLOW_UP_PATH).write_text(previous, encoding="utf-8")
    for path, text in (extra or {}).items():
        (r / path).parent.mkdir(parents=True, exist_ok=True)
        (r / path).write_text(text, encoding="utf-8")
    return r


def snapshot(r):
    """{relative path: bytes} of every file under r."""
    out = {}
    for d, _, fs in os.walk(r):
        for f in fs:
            p = pathlib.Path(d) / f
            out[str(p.relative_to(r))] = p.read_bytes()
    return out


# ---------- the fake GitHub ----------
class FakeGitHub:
    """GitHub's REST API on 127.0.0.1, port 0, in a thread. routes: {path: JSON}; a list answers its rows on page 1 and
    [] after; private: repositories («owner/repo») that answer 404 unless the request carries «Authorization: Bearer
    <token>»; anything else, 404 as GitHub. Each request is kept in .requests as (path with query, Authorization)."""

    def __init__(self, routes_, private=(), token=TOKEN):
        self.routes, self.private, self.token, self.requests = routes_, set(private), token, []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                auth = self.headers.get("Authorization")
                fake.requests.append((self.path, auth))
                url = urllib.parse.urlsplit(self.path)
                path = url.path.strip("/")
                query = dict(urllib.parse.parse_qsl(url.query))
                m = re.match(r"^repos/([^/]+/[^/]+)", path)
                hidden = m and m.group(1) in fake.private and auth != f"Bearer {fake.token}"
                if hidden or path not in fake.routes:
                    return self._send(404, {"message": "Not Found", "documentation_url": "https://docs.github.com/rest"})
                v = fake.routes[path]
                if isinstance(v, list) and query.get("page", "1") != "1":
                    v = []
                self._send(200, v)

            def _send(self, code, body):
                b = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        atexit.register(self.server.shutdown)


# ---------- run a script of the plugin ----------
def fake_gh():
    """A fake `gh` first in the PATH that, if ever run, writes a mark and refuses. Returns (its folder, the mark)."""
    b = _tmp("gh-marca-")
    mark = b / "gh-se-ejecuto"
    (b / "gh").write_text(f"#!{sys.executable} -I\nimport sys\nopen({str(mark)!r}, 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
                          "sys.stderr.write('gh: no debería ejecutarse\\n')\nsys.exit(1)\n", encoding="utf-8")
    (b / "gh").chmod(0o755)
    return b, mark


def run(args, api=None, token=None, timeout=120):
    """Runs a script of the plugin with python3 -I from the repository root: the fake `gh` first in the PATH, the API at
    «api», the computer's GH_TOKEN and GITHUB_TOKEN set to «token» only if given, nothing else of GH_*/GITHUB_* from
    whoever runs it, and the network closed but for 127.0.0.1. Returns (code, stdout, stderr, whether gh ran, what gh
    was asked)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "GITHUB_"))
           and k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    b, mark = fake_gh()
    env["PATH"] = f"{b}{os.pathsep}{env.get('PATH', '')}"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[k] = "http://127.0.0.1:9"
    env["NO_PROXY"] = env["no_proxy"] = "127.0.0.1,localhost"
    if api:
        env[API_ENV] = api
    if token:
        for k in MACHINE_ENV:
            env[k] = token
    try:
        r = subprocess.run([sys.executable, "-I"] + [str(a) for a in args], cwd=str(REPO), env=env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=timeout)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        rc, out, err = None, "", f"took more than {timeout} seconds"
    ran = mark.exists()
    return rc, out, err, ran, (mark.read_text(encoding="utf-8").strip() if ran else "")


def follow_up(root, project=PORTAL, api=None, token=None, save=True):
    if not FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {FOLLOW_UP.relative_to(REPO)}")
    return run([FOLLOW_UP, root, project, "--asked-by", "Ana Pérez"] + (["--save"] if save else []), api=api, token=token)


def short(text, n=400):
    return json.dumps((text or "").strip()[-n:], ensure_ascii=False)


def gh_problems(what, ran, asked, problems):
    if ran:
        problems.append(f"{what}: a `gh` process was started (it was asked «{asked[:160]}»)")


def scenarios(inf):
    problems = []
    for token in (None, TOKEN):
        what = "follow_up.py --save " + ("with the computer's GH_TOKEN and GITHUB_TOKEN set" if token else "without them")
        gh = FakeGitHub(routes())
        r = follow_up_root(PREVIOUS)
        rc, out, err, ran, asked = follow_up(r, api=gh.url, token=token)
        gh_problems(what, ran, asked, problems)
        if rc != 0:
            problems.append(f"{what} exited with {rc}, not 0, against a public repository: {short(out + err)}")
        elif "| P01 | entregada" not in (r / FOLLOW_UP_PATH).read_text(encoding="utf-8"):
            problems.append(f"{what} exited with 0 but {FOLLOW_UP_PATH} does not carry the new entry («| P01 | entregada»)")
        if not gh.requests:
            problems.append(f"{what} made no request to the API at {API_ENV}")
        if token:
            for where, text in (("stdout", out), ("stderr", err)):
                if TOKEN in text:
                    problems.append(f"{what}: the token appears in its {where}")
            for path, data in snapshot(r).items():
                if TOKEN.encode() in data:
                    problems.append(f"{what}: the token appears in the file {path} of the root")
        # Added: no request carries a credential, with or without the computer's
        bad = [p for p, a in gh.requests if a]
        if bad:
            problems.append(f"(added) {what}: {len(bad)} requests carry an Authorization header (the first: {bad[0]})")
    # Added: collect_github.py starts no `gh` either
    if not COLLECT.is_file():
        problems.append(f"(added) collect_github.py is not at {COLLECT.relative_to(REPO)}")
    else:
        for token in (None, TOKEN):
            gh = FakeGitHub(routes())
            rc, out, err, ran, asked = run([COLLECT, REPOSITORY, "--desde", "2026-12-01"], api=gh.url, token=token)
            what = "(added) collect_github.py " + ("with the computer's GH_TOKEN and GITHUB_TOKEN set" if token else "without them")
            gh_problems(what, ran, asked, problems)
            if token and (TOKEN in out or TOKEN in err):
                problems.append(f"{what}: the token appears in its output")
            if any(a for _, a in gh.requests):
                problems.append(f"{what}: a request carries an Authorization header")
    inf.escenario("Never the computer's login (esencial)", problems)


if __name__ == "__main__":   # the other P81_* import what they share from here
    flow.principal("P81", scenarios)
