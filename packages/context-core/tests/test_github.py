"""context_core.github (2.2.0, P81): GitHub's REST API over HTTPS with the standard library, never `gh`."""
import json
import os
import pathlib
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "plugins" / "decisionbits-local" / "lib"))
from context_core import github  # noqa: E402

ROUTES = {
    "repos/o/publico": (200, {"default_branch": "main"}, {}),
    "repos/o/publico/pulls": (200, [{"number": 1}], {}),
    "repos/o/publico/contents/falta.md": (404, {"message": "Not Found"}, {}),
    "repos/o/limite": (403, {"message": "API rate limit exceeded"}, {"X-RateLimit-Remaining": "0"}),
    "repos/o/lectura": (403, {"message": "GitHub access to this repository is not enabled for this session"}, {}),
    "repos/o/roto": (200, None, {}),
    "repos/o/cortado": (200, "CUT", {}),
}


class Handler(BaseHTTPRequestHandler):
    seen = []

    def do_GET(self):
        Handler.seen.append((self.path, self.headers.get("Authorization"), self.headers.get("User-Agent")))
        path = self.path.lstrip("/").split("?")[0]
        code, body, headers = ROUTES.get(path, (404, {"message": "Not Found"}, {}))
        raw = b"<html>" if body is None else b'{"a": 1' if body == "CUT" else json.dumps(body).encode("utf-8")
        self.send_response(code)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(raw) + (100 if body == "CUT" else 0)))   # a cut answer: fewer bytes
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *a):
        pass


class GitHubTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.old = {k: os.environ.get(k) for k in ("DECISIONBITS_GITHUB_API", "NO_PROXY", "no_proxy", "GH_TOKEN", "GITHUB_TOKEN")}
        os.environ.update(DECISIONBITS_GITHUB_API=f"http://127.0.0.1:{cls.server.server_address[1]}",
                          NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", GH_TOKEN="ghp_maquina", GITHUB_TOKEN="ghp_maquina")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        for k, v in cls.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def setUp(self):
        Handler.seen.clear()

    def test_reads_without_credentials(self):
        self.assertEqual(github.get("repos/o/publico"), {"default_branch": "main"})
        self.assertEqual(Handler.seen[0][1], None)   # the computer's GH_TOKEN and GITHUB_TOKEN are never sent
        self.assertEqual(Handler.seen[0][2], "decisionbits-local")

    def test_query_and_pages(self):
        items, complete = github.pages("repos/o/publico/pulls", 3, per_page=100, state="all", q="a b:c")
        self.assertEqual((items, complete), ([{"number": 1}], True))
        self.assertIn("q=a%20b%3Ac", Handler.seen[0][0])

    def test_a_hidden_repository_is_no_access_not_missing(self):
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/privado")
        self.assertEqual(e.exception.http, 404)
        self.assertIn("falta acceso de GitHub a o/privado", e.exception.message)
        self.assertIn("sesión en la nube", e.exception.message)
        self.assertNotIn("no encontrado", e.exception.message.lower())

    def test_a_missing_file_inside_stays_404(self):
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/publico/contents/falta.md")
        self.assertEqual((e.exception.http, e.exception.message), (404, "Not Found"))

    def test_rate_limit_and_read_connection(self):
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/limite")
        self.assertIn("60 lecturas por hora", e.exception.message)
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/lectura")
        self.assertIn("con escritura", e.exception.message)

    def test_not_json_and_no_server(self):
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/roto")
        self.assertIsNone(e.exception.http)
        old = os.environ["DECISIONBITS_GITHUB_API"]
        os.environ["DECISIONBITS_GITHUB_API"] = "http://127.0.0.1:9"
        try:
            with self.assertRaises(github.GitHubError) as e:
                github.get("repos/o/publico")
            self.assertIn("no se pudo conectar con GitHub", e.exception.message)
        finally:
            os.environ["DECISIONBITS_GITHUB_API"] = old

    def test_cut_answer_and_other_schemes(self):
        """Review of 2.2.0: a cut answer is «no se pudo conectar», not a traceback; the override is only HTTPS or local."""
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/cortado")
        self.assertIn("no se pudo conectar con GitHub", e.exception.message)
        old = os.environ["DECISIONBITS_GITHUB_API"]
        for bad in ("file:///etc", "http://ejemplo.test", "ftp://ejemplo.test", "http://127.0.0.1:@ejemplo.test"):
            os.environ["DECISIONBITS_GITHUB_API"] = bad
            try:
                with self.assertRaises(github.GitHubError) as e:
                    github.get("repos/o/publico")
                self.assertIn("https://", e.exception.message)
            finally:
                os.environ["DECISIONBITS_GITHUB_API"] = old

    def test_session_refusal_names_the_repository(self):
        with self.assertRaises(github.GitHubError) as e:
            github.get("repos/o/lectura")
        self.assertTrue(e.exception.message.startswith("falta acceso de GitHub a o/lectura"), e.exception.message)


if __name__ == "__main__":
    unittest.main()
