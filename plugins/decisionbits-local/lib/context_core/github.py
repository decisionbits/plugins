"""GitHub's REST API, read over HTTPS with Python's standard library (2.2.0, P81). The follow-up and the audit read
GitHub here and never run `gh`: `gh` signs in with whatever login the computer has saved, and the plugin does not use a
credential of the person's machine. The request carries no credential: a public repository is read anonymously; in a
cloud session, the session's own access reaches the repositories attached to it. A repository GitHub does not show
without credentials answers 404, which here means «no access», never «does not exist».

GET only. DECISIONBITS_GITHUB_API changes the address of the API (the tests point it at a local server).
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

__all__ = ["API", "GitHubError", "get", "pages", "repo_of", "NO_ACCESS", "NO_API", "no_access"]

API = "https://api.github.com"
# a cut answer (IncompleteRead): http.client's, which urllib.request already loads
_CUT = urllib.request.http.client.HTTPException
TIMEOUT = 60
# a cloud session's read connection does not reach GitHub's API, and answers with this refusal (P69)
NO_API = "not enabled for this session"
NO_ACCESS = "falta acceso de GitHub a {repo}"


class GitHubError(Exception):
    """A GET that GitHub refused or that did not arrive. `http` is the status code, or None if there was no answer."""

    def __init__(self, http, message, path=""):
        super().__init__(message)
        self.http, self.message, self.path = http, message, path

    def reason(self) -> str:
        return f"HTTP {self.http}: {self.message}" if self.http else self.message


_LOCAL = {"127.0.0.1", "localhost", "::1"}


def _base() -> str:
    """The API's address: GitHub's, or the override, only over HTTPS or to this machine (never a file or another scheme)."""
    b = (os.environ.get("DECISIONBITS_GITHUB_API") or API).rstrip("/")
    u = urllib.parse.urlsplit(b)
    if not (u.scheme == "https" and u.hostname) and not (u.scheme == "http" and u.hostname in _LOCAL):
        raise GitHubError(None, "DECISIONBITS_GITHUB_API tiene que empezar por https:// (o http:// a esta máquina)")
    return b


def repo_of(path: str) -> str:
    """«owner/name» of a path «repos/owner/name/…», or ""."""
    parts = path.lstrip("/").split("?")[0].split("/")
    return "/".join(parts[1:3]) if len(parts) >= 3 and parts[0] == "repos" else ""


def no_access(repo: str) -> str:
    return NO_ACCESS.format(repo=repo)


def get(path: str, **q):
    """GET of `path` («repos/o/r/pulls») with the query `q`; the JSON it answers. GitHubError if it cannot be read."""
    path = path.lstrip("/")
    if q:
        path += ("&" if "?" in path else "?") + "&".join(f"{k}={urllib.parse.quote(str(v), safe='')}" for k, v in q.items())
    req = urllib.request.Request(f"{_base()}/{path}", method="GET", headers={
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "decisionbits-local"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise _refusal(e, path) from None
    except (urllib.error.URLError, OSError, _CUT) as e:
        why = getattr(e, "reason", None) or e
        raise GitHubError(None, f"no se pudo conectar con GitHub ({why})", path) from None
    try:
        return json.loads(body) if body.strip() else None
    except ValueError:
        raise GitHubError(None, f"GitHub no devolvió JSON en {path.split('?')[0]}", path) from None


def _refusal(e, path: str) -> GitHubError:
    try:
        message = (json.loads(e.read().decode("utf-8", "replace")) or {}).get("message") or ""
    except (ValueError, AttributeError, OSError):
        message = ""
    message = message or str(e.reason or "")
    headers = e.headers or {}
    repo = repo_of(path)
    if e.code in (403, 429) and str(headers.get("X-RateLimit-Remaining", "")) == "0":
        message = ("GitHub no responde más por ahora: sin credenciales permite 60 lecturas por hora; vuelve a pedirlo "
                   "en una hora o desde una sesión en la nube")
    elif NO_API in message.lower():
        message = (f"{no_access(repo)}: " if repo else "") + message + (" · el repositorio está conectado solo para leer, y la API de GitHub no responde así: conéctalo con "
                    "escritura (solo se lee) y vuelve a pedirlo")
    elif e.code == 404 and repo and path.split("?")[0].rstrip("/") == f"repos/{repo}":   # the repository itself
        message = (f"{no_access(repo)}: GitHub no lo muestra sin credenciales (si es privado, pídelo desde una sesión "
                   "en la nube con el repositorio adjunto)")
    return GitHubError(e.code, message, path)


def pages(path: str, limit: int, per_page: int = 100, go_on=lambda _batch: True, **q):
    """The pages of a list, up to `limit` and while `go_on(batch)`. (items, complete)."""
    out = []
    for n in range(1, limit + 1):
        batch = get(path, per_page=per_page, page=n, **q)
        if not isinstance(batch, list):
            raise GitHubError(None, f"{path} no es una lista", path)
        out.extend(batch)
        if len(batch) < per_page or not go_on(batch):
            return out, True
    return out, False
