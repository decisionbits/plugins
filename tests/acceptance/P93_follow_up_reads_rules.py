#!/usr/bin/env python3
"""P93 · The follow-up reads the rules (esencial) (second version of P93, «The repository's protections»: scenarios
10 to 20 of `taller/escenarios-P92-P93.md`, which replace the first version's after Juanjo Jiménez-Alfaro's objection of
2026-12-06; approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

10. (esencial) The follow-up reads the rules. Given a repository of «Repositorios», when `follow_up.py` runs, then it
    reads `CLAUDE.md` and `.github/workflows/pruebas-aceptacion.yml` from its default branch and records one state for
    the repository: «al día» (the kit's table, the rules' sentence on how a version travels, and `ready_for_review` in
    the control), «anteriores» (the control lacks `ready_for_review`, whatever `CLAUDE.md` says), «incompletas» (the
    sentence is missing), «sin reglas» (no `CLAUDE.md`, or one without the kit's table) or «sin control de pruebas» (no
    control). It copies no text from either file.

How it is called: follow_up.py <root> <area/project> --asked-by "<Name>" --save, as P81 runs it (P81_never_gh.py: a
fake `gh` that must not run, no token, the network closed but for 127.0.0.1), over P81's sample root, against a fake
GitHub written here that answers what P81's does (the repository, its pull requests and releases, who merged each) plus
GitHub's contents API: `repos/{repo}/contents/CLAUDE.md` and `repos/{repo}/contents/.github/workflows/
pruebas-aceptacion.yml`, as JSON with the file in base64 in «content» (a line break every 60 characters, as GitHub sends
it), 404 when the file is not there, and the refusals a test asks for (403 with the rate limit spent, 500…).
Seven repositories in «Repositorios», each with the kit's CLAUDE.md template (skills/development/templates/claude-md.md,
its markdown block) and the kit's workflow template, or a variation: both signs (the first with its default branch
«trunk», whose two contents requests ask `ref=trunk` or no `ref`, never another); the sentence without
`ready_for_review`; `ready_for_review` without the sentence; neither; no CLAUDE.md; a CLAUDE.md without the table; no
control. The saved entry's block has one line per repository, `` - `owner/repo` — reglas: <state> `` (the «- » may be
missing), with «al día», «anteriores», «incompletas», «anteriores», «sin reglas», «sin reglas», «sin control de pruebas»;
and no line of the block carries any text of the CLAUDE.md's cells (its «How it is tested», «How it is reviewed»).

This file also keeps what P93's script-side tests share (the fake GitHub with the contents API and its refusals, the
CLAUDE.md and control files, how the block of an entry is read): the other P93_* import it. How each scenario is read is
in SUMMARY.md.
Usage, from the repository root: python3 -I tests/acceptance/P93_follow_up_reads_rules.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the sample root, how follow_up.py is run, P81's routes)
import atexit, base64, json, re, threading, urllib.parse  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402

REPO = G.REPO
TEMPLATES = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "templates"
CLAUDE_TEMPLATE = TEMPLATES / "claude-md.md"
CONTROL_TEMPLATE = TEMPLATES / "acceptance-tests.yml"
CLAUDE = "CLAUDE.md"
CONTROL = ".github/workflows/pruebas-aceptacion.yml"
BLOCK = "**Las reglas de cada repositorio:**"
STATES = ("al día", "anteriores", "incompletas", "sin reglas", "sin control de pruebas")

# what the repositories' CLAUDE.md say in «How it is tested» (one sentence each)
TESTED = "`python3 -m pytest --ignore=tests/aceptacion` with Python 3.9 and the current one"
TESTED_ES = "`npm test` con Node 22, sin la carpeta de aceptación"
# the Spanish kit: its review cell's first sentence is short and carries a «;»
REVIEWED_ES = ("Con la skill `review`, a la medida del riesgo: un revisor para una pieza; tres para una versión. "
               "El resultado va en la línea «Review:», sin archivo de informe.")
LIGHT_ES = ("El camino ligero: una pieza o una versión viaja por un pull request, un revisor y una verificación, y el sí "
            "es unir, o publicar la release.")


# ---------- the files of a repository ----------
def _template_block():
    if not CLAUDE_TEMPLATE.is_file():
        raise flow.Montaje(f"the CLAUDE.md template is not at {CLAUDE_TEMPLATE}")
    t = CLAUDE_TEMPLATE.read_text(encoding="utf-8")
    m = re.search(r"```markdown\n(.*?)\n```", t, re.S)
    if not m:
        raise flow.Montaje("the CLAUDE.md template has no ```markdown block")
    return m.group(1) + "\n"


def _set_cell(text, name, value):
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if l.startswith(f"| {name} |"):
            lines[i] = f"| {name} | {value} |"
            return "\n".join(lines)
    raise flow.Montaje(f"the CLAUDE.md template has no row «{name}»")


def template_cell(name):
    """The cell «name» of the template's kit table, as it is."""
    for l in _template_block().split("\n"):
        if l.startswith(f"| {name} |"):
            return l.split("|", 2)[2].rsplit("|", 1)[0].strip()
    raise flow.Montaje(f"the CLAUDE.md template has no row «{name}»")


def light_line(text):
    ls = [l for l in text.split("\n") if l.startswith("The light path")]
    if len(ls) != 1:
        raise flow.Montaje("the CLAUDE.md template does not have one line that starts with «The light path»")
    return ls[0]


def claude_md(tested=TESTED, light=True, spanish=False, reviewed=None):
    """A repository's CLAUDE.md from the kit's template: «How it is tested» filled in, «How it is reviewed» as the template
    says (or `reviewed`), the light path's sentence in its rules or not; spanish: the three names in Spanish («Cómo se
    revisa», «Cómo se prueba», «## Reglas» and «El camino ligero: …») and the review cell REVIEWED_ES."""
    t = _template_block()
    t = _set_cell(t, "How it is tested", tested)
    if reviewed is not None:
        t = _set_cell(t, "How it is reviewed", reviewed)
    line = light_line(t)
    if spanish:
        t = _set_cell(t, "How it is reviewed", reviewed if reviewed is not None else REVIEWED_ES)
        t = t.replace("| How it is reviewed |", "| Cómo se revisa |").replace("| How it is tested |", "| Cómo se prueba |")
        t = t.replace("## Rules\n", "## Reglas\n").replace(line, LIGHT_ES)
        line = LIGHT_ES
    if not light:
        t = t.replace(line + "\n", "")
    return t


WITHOUT_TABLE = "# CLAUDE.md\n\nEste repositorio usa black y pytest. Las ramas se llaman feature/<algo>.\n"


def control(ready=True):
    """The acceptance control: the kit's workflow template; without `ready_for_review`, its triggers as they were before
    the light path."""
    if not CONTROL_TEMPLATE.is_file():
        raise flow.Montaje(f"the workflow template is not at {CONTROL_TEMPLATE}")
    t = CONTROL_TEMPLATE.read_text(encoding="utf-8")
    if t.count("ready_for_review") != 1:
        raise flow.Montaje("the workflow template does not name ready_for_review exactly once")
    if not ready:
        t, n = re.subn(r"(?m)^(\s+types:\s*)\[.*ready_for_review.*\]\s*$", r"\1[opened, synchronize, reopened, edited]", t)
        if n != 1 or "ready_for_review" in t:
            raise flow.Montaje("ready_for_review could not be taken out of the workflow template's triggers")
    return t


# ---------- the fake GitHub, with the contents API and refusals ----------
class Refusal:
    """What GitHub answers instead of a file: a status code, a message and headers."""

    def __init__(self, code, message, headers=None):
        self.code, self.message, self.headers = code, message, dict(headers or {})


RATE_LIMIT = Refusal(403, "API rate limit exceeded for 127.0.0.1.", {"X-RateLimit-Remaining": "0", "X-RateLimit-Limit": "60"})
NOT_ACCESSIBLE = Refusal(403, "Resource not accessible by integration")
SERVER_ERROR = Refusal(500, "Server Error")
# what GitHub answers for a file over 1 MB: no content, «encoding: none»
TOO_BIG = {"type": "file", "encoding": "none", "name": "CLAUDE.md", "path": "CLAUDE.md", "size": 1500000, "content": ""}


def contents(path, text):
    b = base64.b64encode(text.encode("utf-8")).decode("ascii")
    return {"type": "file", "encoding": "base64", "name": path.rsplit("/", 1)[-1], "path": path, "size": len(text.encode("utf-8")),
            "content": "\n".join(b[i:i + 60] for i in range(0, len(b), 60)) + "\n"}


def repository(repo, claude=None, control_=None, branch="main", pulls=None, merged_by=None):
    """The routes of one repository: P81's (its pull requests and who merged them; none if pulls is []), its default
    branch, and its CLAUDE.md and control (text, a Refusal, or None: not there, 404)."""
    if pulls is None:
        r = G.routes(repository=repo)
    else:
        r = G.routes(repository=repo, pulls=pulls, merged_by=merged_by or {})
    r[f"repos/{repo}"]["default_branch"] = branch
    for path, v in ((CLAUDE, claude), (CONTROL, control_)):
        if isinstance(v, Refusal):
            r[f"repos/{repo}/contents/{path}"] = v
        elif isinstance(v, dict):   # an answer as it is (TOO_BIG)
            r[f"repos/{repo}/contents/{path}"] = v
        elif v is not None:
            r[f"repos/{repo}/contents/{path}"] = contents(path, v)
    return r


class KitGitHub:
    """GitHub's REST API on 127.0.0.1, port 0, in a thread, as P81's FakeGitHub (routes: {path: JSON}; a list answers its
    rows on page 1 and [] after; anything else 404 as GitHub), plus: a route whose value is a Refusal answers it; the
    path is read unquoted («%2F» is «/»). Each request is kept in .requests as (path with query, Authorization)."""

    def __init__(self, routes_):
        self.routes, self.requests = routes_, []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                fake.requests.append((self.path, self.headers.get("Authorization")))
                url = urllib.parse.urlsplit(self.path)
                path = urllib.parse.unquote(url.path).strip("/")
                query = dict(urllib.parse.parse_qsl(url.query))
                if path not in fake.routes:
                    return self._send(404, {"message": "Not Found", "documentation_url": "https://docs.github.com/rest"})
                v = fake.routes[path]
                if isinstance(v, Refusal):
                    return self._send(v.code, {"message": v.message, "documentation_url": "https://docs.github.com/rest"}, v.headers)
                if isinstance(v, list) and query.get("page", "1") != "1":
                    v = []
                self._send(200, v)

            def _send(self, code, body, headers=None):
                b = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                for k, x in (headers or {}).items():
                    self.send_header(k, x)
                self.end_headers()
                self.wfile.write(b)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        atexit.register(self.server.shutdown)

    def asked(self, repo, path):
        """The queries ({name: value}) of each request for that file of that repository."""
        out = []
        for p, _ in self.requests:
            u = urllib.parse.urlsplit(p)
            if urllib.parse.unquote(u.path).strip("/") == f"repos/{repo}/contents/{path}":
                out.append(dict(urllib.parse.parse_qsl(u.query)))
        return out


# ---------- the sample root with several repositories, and the run ----------
def project_with(repos):
    """P81's proyecto.md with these repositories in «Repositorios» (separated by « · », as the section reads them)."""
    if "Repositorios: muestra/portal\n" not in G.PROJECT:
        raise flow.Montaje("P81's proyecto.md does not say «Repositorios: muestra/portal»")
    return G.PROJECT.replace("Repositorios: muestra/portal\n", "Repositorios: " + " · ".join(repos) + "\n")


def run(repos, previous=None):
    """follow_up.py --save over P81's sample root with these repositories ({repo: its routes}, in order) against
    KitGitHub. Returns (code, stdout + stderr, root, the saved text or None, the fake GitHub)."""
    routes_ = {}
    for r in repos.values():
        routes_.update(r)
    gh = KitGitHub(routes_)
    root = G.follow_up_root(previous, extra={"ventas/portal/proyecto.md": project_with(list(repos))})
    rc, out, err, ran, asked = G.follow_up(root, api=gh.url)
    if ran:
        out += f"\n(a `gh` process was started: «{asked[:120]}»)"
    f = root / G.FOLLOW_UP_PATH
    return rc, out + err, root, (f.read_text(encoding="utf-8") if f.is_file() else None), gh


# ---------- the kit's block of an entry ----------
LINE = re.compile(r"^(?:-\s+)?`([^`]+)`\s+—\s+(.*?)\s*$")
RULES = re.compile(r"^reglas: (.*?)\.?$")


def block(text):
    """(where the block starts, its lines up to the next «**…**» heading, «## » or the end), or (-1, [])."""
    i = (text or "").find(BLOCK)
    if i < 0:
        return -1, []
    out = []
    for l in text[i + len(BLOCK):].split("\n")[1:]:
        if l.startswith("**") or l.startswith("## "):
            break
        if l.strip():
            out.append(l.rstrip())
    return i, out


def repo_lines(text):
    """{repo: what its line says after «— »} in the kit's block."""
    _, ls = block(text)
    out = {}
    for l in ls:
        m = LINE.match(l)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def state(rest):
    """The state of a line «reglas: <state>», or None."""
    m = RULES.match(rest or "")
    return m.group(1).strip() if m else None


def saved_problems(what, rc, out, text, problems):
    if rc != 0:
        problems.append(f"{what}: follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if text is None or BLOCK not in text:
        problems.append(f"{what}: the saved entry has no block «{BLOCK}»"
                        + (f": {G.short(text, 200)}" if text else " (nothing was saved)"))
        return False
    return True


def ref_problems(gh, repo, branch, problems):
    for path in (CLAUDE, CONTROL):
        qs = gh.asked(repo, path)
        if not qs:
            problems.append(f"follow_up.py did not ask GitHub for {path} of {repo}")
        for q in qs:
            if "ref" in q and q["ref"] != branch:
                problems.append(f"follow_up.py asked for {path} of {repo} at ref={q['ref']}, not its default branch «{branch}»")


# the seven repositories of scenario 10: (name, CLAUDE.md, control, the state it must record)
def cases():
    return [("muestra/portal", claude_md(), control(), "al día"),
            ("muestra/frase", claude_md(), control(ready=False), "anteriores"),
            ("muestra/control", claude_md(light=False), control(), "incompletas"),
            ("muestra/nada", claude_md(light=False), control(ready=False), "anteriores"),
            ("muestra/sin-claude", None, control(), "sin reglas"),
            ("muestra/prosa", WITHOUT_TABLE, control(), "sin reglas"),
            ("muestra/sin-control", claude_md(), None, "sin control de pruebas")]


def scenarios(inf):
    problems = []
    cs = cases()
    repos = {}
    for n, (repo, claude, ctrl, _) in enumerate(cs):
        repos[repo] = repository(repo, claude, ctrl, branch="trunk" if n == 0 else "main", pulls=None if n == 0 else [])
    rc, out, root, text, gh = run(repos)
    ref_problems(gh, "muestra/portal", "trunk", problems)
    if saved_problems("seven repositories", rc, out, text, problems):
        lines = repo_lines(text)
        for repo, _, _, want in cs:
            rest = lines.get(repo)
            if rest is None:
                problems.append(f"the block has no line for `{repo}`: {block(text)[1]}")
            elif state(rest) != want:
                problems.append(f"the line of `{repo}` is «{rest[:160]}», not «reglas: {want}»")
        _, ls = block(text)
        for cell in (TESTED, template_cell("How it is reviewed")[:40], "pytest", "review"):
            if any(cell in l for l in ls):
                problems.append(f"the block copies text of a CLAUDE.md («{cell}»): {ls}")
    inf.escenario("The follow-up reads the rules (esencial)", problems)


if __name__ == "__main__":   # the other P93_* import what they share from here
    flow.principal("P93", scenarios)
