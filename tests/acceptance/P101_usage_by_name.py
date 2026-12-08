#!/usr/bin/env python3
"""P101 · What the directory refuses whatever the verification (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07,
«Sí, los 6»; version 2.2.6, F15; taller/escenarios-P101.md).

4. (esencial) The usage counter reads each variable by name. `usage.py` never holds the environment whole: it reads
   `CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE`, `PATH`, `CI`, `GITHUB_ACTIONS` and `DECISIONBITS_USO_URL` one by one, by name.
   No earlier test changes. An opening downloads the same two files as in 2.2.5, and «Contador de uso: no» still turns
   it off.

How: plugins/decisionbits-local/lib/context_core/usage.py is read as Python. «environ» appears only as
os.environ.get("<NAME>") (or os.getenv("<NAME>")), with a literal NAME among those five: no os.environ bound to a name,
passed, copied, iterated, tested with «in» or indexed, no «from os import environ», no getattr(os, "environ"). Then the
module's public functions, called with no env argument, run in a child process whose environment the test builds
(not a dict passed to them): surface() is «nube» with CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE, «escritorio» with a PATH
that starts with /opt/cowork/ and «desconocida» otherwise; base_url() is None with DECISIONBITS_USO_URL=no, with CI=1
and with GITHUB_ACTIONS=true, the given address with DECISIONBITS_USO_URL set, and GitHub's otherwise; count() of a
root, with DECISIONBITS_USO_URL pointing to a local server, downloads exactly r-<n>.txt and v-<version>-<surface>.txt,
and nothing with «Contador de uso: no». P62, P77 and P78's tests are not changed and must keep passing.

Usage, from the repository root: python3 -I tests/acceptance/P101_usage_by_name.py (0 passes, 1 fails, 2 not set up).
"""
import ast, hashlib, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
LIB = REPO / "plugins" / "decisionbits-local" / "lib"
USAGE = LIB / "context_core" / "usage.py"
ALLOWED = {"CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "PATH", "CI", "GITHUB_ACTIONS", "DECISIONBITS_USO_URL"}
WHOLE = [r"os\.environ\.(copy|items|keys|values)\b", r"dict\(\s*os\.environ\s*\)", r"=\s*os\.environ\b(?!\.)",
         r"os\.environ\s+if\b", r"\*\*\s*os\.environ\b"]


def _literal(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def static_problems(text):
    p = []
    for rx in WHOLE:
        m = re.search(rx, text)
        if m:
            p.append(f"usage.py holds the environment whole: «{m.group(0)}»")
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return p + [f"usage.py does not parse: {e}"]
    parents = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            parents[c] = n
    for n in ast.walk(tree):
        line = getattr(n, "lineno", "?")
        if isinstance(n, ast.ImportFrom) and n.module == "os" and any(a.name in ("environ", "getenv", "*") for a in n.names):
            p.append(f"line {line}: «from os import …environ/getenv»")
        if isinstance(n, ast.Name) and n.id == "environ":
            p.append(f"line {line}: a bare name «environ»")
        if _literal(n) == "environ":
            p.append(f"line {line}: the string \"environ\" (getattr of the environment)")
        if isinstance(n, ast.Attribute) and n.attr == "environ":
            up = parents.get(n)
            call = parents.get(up) if isinstance(up, ast.Attribute) else None
            if not (isinstance(up, ast.Attribute) and up.attr == "get" and isinstance(call, ast.Call)
                    and call.func is up and call.args and _literal(call.args[0]) in ALLOWED):
                p.append(f"line {line}: os.environ used other than as os.environ.get(\"<NAME>\") with one of "
                         f"{', '.join(sorted(ALLOWED))}")
        if isinstance(n, ast.Attribute) and n.attr == "getenv":
            call = parents.get(n)
            if not (isinstance(call, ast.Call) and call.func is n and call.args and _literal(call.args[0]) in ALLOWED):
                p.append(f"line {line}: os.getenv used other than as os.getenv(\"<NAME>\") with one of the five names")
    return p


CHILD = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from context_core import usage
what = sys.argv[2]
if what == "surface":
    print(json.dumps(usage.surface()))
elif what == "base_url":
    print(json.dumps(usage.base_url()))
elif what == "count":
    usage.count(sys.argv[3], "9.9.9")
    print(json.dumps("ok"))
"""


class Server:
    def __init__(self):
        self.paths = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                me.paths.append(self.path.rsplit("/", 1)[-1])
                self.send_response(200)
                self.send_header("Content-Length", "1")
                self.end_headers()
                self.wfile.write(b"x")

            def log_message(self, *a):
                pass

        self.http = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.http.server_address[1]}/releases/download/uso/"

    def close(self):
        self.http.shutdown()
        self.http.server_close()


def scenarios(rep):
    if not USAGE.is_file():
        raise flow.Montaje(f"{USAGE.relative_to(REPO)} does not exist")
    p = static_problems(USAGE.read_text(encoding="utf-8"))

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p101-"))
    try:
        child = tmp / "hijo.py"
        child.write_text(CHILD, encoding="utf-8")
        plain_path = ":".join(x for x in os.environ.get("PATH", "/usr/bin:/bin").split(":")
                              if x and not x.startswith("/opt/cowork"))

        def call(what, extra, *args):
            env = {"PATH": plain_path, "HOME": str(tmp), "LANG": "C.UTF-8", "TMPDIR": str(tmp)}
            env.update(extra)
            r = subprocess.run([sys.executable, "-I", str(child), str(LIB), what, *map(str, args)], env=env,
                               cwd=str(tmp), capture_output=True, text=True, errors="replace", timeout=60,
                               stdin=subprocess.DEVNULL)
            if r.returncode != 0:
                raise flow.Montaje(f"the child process calling usage.{what}() exits with {r.returncode}: "
                                   f"{r.stderr.strip()[-300:]}")
            return json.loads(r.stdout.strip().splitlines()[-1])

        for extra, want in (({"CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE": "x"}, "nube"),
                            ({"PATH": "/opt/cowork/bin:" + plain_path}, "escritorio"),
                            ({}, "desconocida")):
            got = call("surface", extra)
            if got != want:
                p.append(f"surface() with {extra or 'neither signal'} gives {got!r}, not {want!r}")

        for extra, want, what in (({"DECISIONBITS_USO_URL": "no"}, None, "DECISIONBITS_USO_URL=no"),
                                  ({"CI": "1"}, None, "CI=1"),
                                  ({"GITHUB_ACTIONS": "true"}, None, "GITHUB_ACTIONS=true"),
                                  ({"DECISIONBITS_USO_URL": "http://127.0.0.1:9/u"}, "http://127.0.0.1:9/u/",
                                   "DECISIONBITS_USO_URL set"),
                                  ({}, "https://github.com/decisionbits/plugins/releases/download/uso/",
                                   "nothing set")):
            got = call("base_url", extra)
            if got != want:
                p.append(f"base_url() with {what} gives {got!r}, not {want!r} (the counter "
                         f"{'must be off' if want is None else 'must point there'})")

        title = "Prueba · uso por nombre"
        for no_count in (False, True):
            root = tmp / ("raiz-no" if no_count else "raiz")
            root.mkdir()
            (root / "guia.md").write_text(f"# {title}\n\n" + ("Contador de uso: no\n" if no_count else ""),
                                          encoding="utf-8")
            s = Server()
            try:
                call("count", {"DECISIONBITS_USO_URL": s.url, "CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE": "x"}, root)
            finally:
                s.close()
            n = int(hashlib.sha256(title.encode("utf-8")).hexdigest(), 16) % 512
            want = [] if no_count else sorted([f"r-{n:03d}.txt", "v-9.9.9-nube.txt"])
            if sorted(s.paths) != want:
                p.append(f"count() {'with «Contador de uso: no» ' if no_count else ''}downloads {sorted(s.paths)}, "
                         f"not {want}")
    finally:
        shutil.rmtree(str(tmp), True)
    rep.escenario("The usage counter reads each variable by name (esencial)", p)


if __name__ == "__main__":
    flow.principal("P101", scenarios)
