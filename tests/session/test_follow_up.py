#!/usr/bin/env python3
"""Tests the short follow-up of 2.0.0 (P52), skills/development/follow_up.py, with a fake GitHub
(a local server; since 2.2.0 the follow-up reads GitHub over HTTPS and never runs `gh`).

Each piece's state by the plan's rule, with and without releases; what someone outside «Acepta» published; what was
merged outside the plan; only the newest entry kept; nothing saved when a repository cannot be read; the old
«Seguimiento:» line's path kept; and the essential scenarios for the verification.

Use: python3 tests/session/test_follow_up.py
"""
import json
import unicodedata, os, pathlib, shutil, subprocess, sys, tempfile, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "development" / "follow_up.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


class FakeGitHub:
    """GitHub's REST API, faked by a local server (127.0.0.1, port 0) that answers from data["routes"]; since 2.2.0
    (P81) follow_up.py reads it over HTTPS at DECISIONBITS_GITHUB_API and never runs `gh`."""

    def __init__(self, data):
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                base, _, q = self.path.lstrip("/").partition("?")
                page = int(dict(urllib.parse.parse_qsl(q)).get("page", "1"))
                if data.get("fail") or base not in data["routes"]:
                    code, body = 404, {"message": "Not Found"}
                else:
                    v = data["routes"][base]
                    code, body = 200, (v if not isinstance(v, list) or page == 1 else [])
                raw = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *a):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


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
{extra}"""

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


def pr(n, title, merged=None, state="closed", user="luis", typ="User"):
    return {"number": n, "title": title, "state": "open" if state == "open" else "closed", "merged_at": merged,
            "user": {"login": user, "type": typ}}


def root(extra=""):
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    (r / "ventas/portal/entregables").mkdir(parents=True)
    (r / "guia.md").write_text("# Muestra\n\nZona horaria: UTC\n", encoding="utf-8")
    (r / "ventas/portal/proyecto.md").write_text(PROJECT.format(extra=extra), encoding="utf-8")
    (r / "ventas/portal/entregables/plan.md").write_text(PLAN, encoding="utf-8")
    (r / "ventas/portal/entregables/diseno.md").write_text("# Diseño\n", encoding="utf-8")
    return r


def run(r, data, *args):
    api = FakeGitHub(data)
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    env.update(DECISIONBITS_GITHUB_API=api.url, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    try:
        p = subprocess.run([sys.executable, str(SCRIPT), str(r), "ventas/portal", *args], capture_output=True, text=True,
                           env=env)
    finally:
        api.close()
    return p.returncode, p.stdout, p.stderr


def github(pulls, releases=(), merged_by=None):
    routes = {"repos/muestra/portal": {"default_branch": "main"}, "repos/muestra/portal/pulls": list(pulls),
              "repos/muestra/portal/releases": list(releases)}
    for n, who in (merged_by or {}).items():
        routes[f"repos/muestra/portal/pulls/{n}"] = {"number": n, "merged_by": {"login": who}}
    return {"routes": routes}


PULLS = [pr(1, "P01 · Lista", "2026-11-18T10:00:00Z"), pr(2, "P02 · Precios", state="open"),
         pr(3, "P03 · Pedido", "2026-11-18T11:00:00Z"), pr(4, 'Revert "P03 · Pedido"', "2026-11-19T09:00:00Z"),
         pr(5, "Arregla la portada", "2026-11-19T10:00:00Z"), pr(6, "Escenarios · P02", "2026-11-19T11:00:00Z"),
         pr(7, "Bump actions/checkout", "2026-11-19T12:00:00Z", user="dependabot[bot]", typ="Bot"),
         pr(8, "P09 · Exportar", "2026-11-19T13:00:00Z"), pr(9, "P04 · Pago", None)]
WHO = {1: "ana", 3: "ana", 4: "ana", 5: "luis", 6: "ana", 7: "ana", 8: "ana"}

print("Each piece's state by the plan's rule, without releases: merging publishes")
r = root()
c, o, e = run(r, github(PULLS, merged_by=WHO), "--json")
j = json.loads(o) if o.strip().startswith("{") else {}
ok(c == 0, f"exits with 0 ({c}: {e.strip()[:200]})")
ok(j.get("piezas") == {"P01": "entregada", "P02": "en curso", "P03": "revertida", "P04": "pendiente"},
   f"P01 entregada, P02 en curso, P03 revertida, P04 pendiente: {j.get('piezas')}")
ok(len(j.get("publicado", [])) == 1 and "#5" in j["publicado"][0] and "@luis" in j["publicado"][0],
   f"only #5, merged by @luis, who does not accept: {j.get('publicado')}")
outside = " ".join(j.get("fuera_del_plan", []))
ok("#5" in outside and "#8" in outside and "P09" in outside and "#6" not in outside and "#7" not in outside and "#4" not in outside,
   f"outside the plan: #5 (no piece) and #8 (P09), not scenarios, the bot or the revert: {j.get('fuera_del_plan')}")
ok(j.get("ruta") == "ventas/portal/entregables/seguimiento.md", f"the fixed path: {j.get('ruta')}")
ok(not (r / "ventas/portal/entregables/seguimiento.md").exists(), "without --save nothing is written")

print("Each piece carries its newest pull request, open or merged, which the board links (fixes of Juanjo's reading of F13)")
ok(j.get("pull_requests") == {"P01": "muestra/portal#1", "P02": "muestra/portal#2", "P03": "muestra/portal#4"},
   f"P01 #1, P02 #2 (open), P03 #4 (its revert, the newest), none for P04 (#9 closed unmerged): {j.get('pull_requests')}")
c2, o2, e2 = run(r, github(PULLS, merged_by=WHO))
ok("| Pieza | Estado | Pull request |" in o2 and "| P01 | entregada | muestra/portal#1 |" in o2
   and "| P04 | pendiente | — |" in o2, f"the entry's table has the «Pull request» column, «—» without one: {o2[:400]}")

print("A revert merged and a new pull request open: back to en curso")
c, o, e = run(r, github(PULLS + [pr(10, "P03 · Pedido, otra vez", state="open")], merged_by=WHO), "--json")
ok(json.loads(o)["piezas"]["P03"] == "en curso", "P03 en curso")

print("With releases: merged is unida until a release published after it")
rels = [{"tag_name": "v1.0.0", "published_at": "2026-11-18T12:00:00Z", "author": {"login": "luis"}},
        {"tag_name": "v1.1.0-rc", "published_at": "2026-11-20T12:00:00Z", "author": {"login": "ana"}, "prerelease": True}]
pulls = [pr(1, "P01 · Lista", "2026-11-18T10:00:00Z"), pr(2, "P02 · Precios", "2026-11-19T10:00:00Z")]
c, o, e = run(root(), github(pulls, rels), "--json")
j = json.loads(o)
ok(j["piezas"]["P01"] == "entregada" and j["piezas"]["P02"] == "unida",
   f"P01 entregada by v1.0.0, P02 unida (the pre-release does not count): {j['piezas']}")
ok(len(j["publicado"]) == 1 and "v1.0.0" in j["publicado"][0] and "@luis" in j["publicado"][0],
   f"v1.0.0 published by @luis, who does not accept: {j['publicado']}")

print("--save keeps only the newest entry, read since the previous one")
r = root()
c, o, e = run(r, github(PULLS, merged_by=WHO), "--save", "--asked-by", "Ana Pérez")
f = r / "ventas/portal/entregables/seguimiento.md"
t = f.read_text(encoding="utf-8") if f.exists() else ""
ok(c == 0 and t.startswith("---\nestado: vigente") and "| Pieza | Estado |" in t and "Pidió: Ana Pérez" in t,
   "saved at the fixed path, vigente, with the table")
f.write_text(t.replace("## " + t.split("## ")[1][:10], "## 2026-11-19", 1), encoding="utf-8")
c, o, e = run(r, github(PULLS, merged_by=WHO), "--save", "--json")
j = json.loads(o)
t2 = f.read_text(encoding="utf-8")
ok(j["desde"] == "2026-11-19" and t2.count("\n## 20") == 1 and "## 2026-11-19" not in t2,
   f"read since 2026-11-19, and the file keeps one entry: desde={j['desde']}")
ok(not any("#1 " in x for x in j["publicado"]), "what was merged before the previous entry is not said again")

print("A follow-up file from before 2.0.0 is moved whole to a workshop note, never deleted (F11's review)")
r = root()
f = r / "ventas/portal/entregables/seguimiento.md"
f.write_text("---\nestado: vigente\n---\n\n# Seguimiento\n\n## 2026-11-10\nHISTORIA-1\n\n## 2026-11-01\nHISTORIA-2 nota a mano\n", encoding="utf-8")
c, o, e = run(r, github(PULLS, merged_by=WHO), "--save")
note = r / "ventas/portal/taller/seguimiento-anterior.md"
n = note.read_text(encoding="utf-8") if note.exists() else ""
ok(c == 0 and "HISTORIA-1" in n and "HISTORIA-2 nota a mano" in n and n.startswith("---\nestado: borrador"),
   "the old entries are in taller/seguimiento-anterior.md, as a draft note")
ok("HISTORIA" not in f.read_text(encoding="utf-8") and "seguimiento-anterior.md" in o, "the follow-up keeps one entry, and says where the rest went")

f.write_text("---\nestado: vigente\n---\n\n# Seguimiento\n\n## 2026-11-20\nOTRA-1\n\n## 2026-11-15\nOTRA-2\n", encoding="utf-8")
c, o, e = run(r, github(PULLS, merged_by=WHO), "--save")
n = note.read_text(encoding="utf-8")
ok("OTRA-1" in n and "HISTORIA-2 nota a mano" in n, "if the note exists, what is moved later goes on top and nothing is overwritten")

print("A first follow-up asks who merged only the last 30 days of merges")
old = [pr(20 + i, f"Cosa {i}", f"2025-0{1 + i}-10T10:00:00Z") for i in range(3)]
c, o, e = run(root(), github(PULLS + old, merged_by=WHO), "--json")
j = json.loads(o)
ok(c == 0 and not any("#2" + str(i) + " " in x for x in j["publicado"] for i in range(3)), f"old merges are not looked up: {j['publicado']}")

print("100 releases or more are read page by page, not taken as incomplete")
many = [{"tag_name": f"v1.{i}.0", "published_at": "2026-11-18T12:00:00Z", "author": {"login": "ana"}} for i in range(100)]
c, o, e = run(root(), github([pr(1, "P01 · Lista", "2026-11-18T10:00:00Z")], many), "--json")
ok(c == 0 and json.loads(o)["completa"], f"complete with 100 releases: {c}, {o[:200]}")

print("A repository that cannot be read: exit 3, nothing saved")
r = root()
c, o, e = run(r, {"fail": True}, "--save", "--json")
j = json.loads(o)
ok(c == 3 and not j["completa"] and not j["guardada"] and j["sin_leer"], f"exit 3 and sin_leer: {c}, {j.get('sin_leer')}")
ok(not (r / "ventas/portal/entregables/seguimiento.md").exists(), "and no file")

print("An old «Seguimiento:» line keeps its path; old keys are ignored")
r = root("\nSeguimiento: ventas/portal/entregables/seguimiento-viejo.md\n\nPaso a Prod: release de GitHub\n\nModelos: por defecto\n")
c, o, e = run(r, github(PULLS, merged_by=WHO), "--json")
ok(json.loads(o)["ruta"] == "ventas/portal/entregables/seguimiento-viejo.md", "the old line's path")

print("The essential scenarios for the verification")
c, o, e = run(root(), {"routes": {}}, "--essentials", "F2")
j = json.loads(o) if o.strip() else {}
ok(c == 0 and [x.get("pieza") for x in j.get("esenciales", [])] == ["P01"], f"F2 gets P01's essential: {o.strip()[:200]}")

print("On a copy, a path no listing covers stops the follow-up (2.1.0, review of P87: the opening lists one level deep)")
d = pathlib.Path(tempfile.mkdtemp(prefix="seguimiento-copia-"))
cp = d / "raiz"
(cp / "ventas/portal").mkdir(parents=True)
lst = d / "portal.json"
lst.write_text(json.dumps({"entries": [{"name": "proyecto.md", "type": "file"}, {"name": "taller", "type": "dir"}]}), encoding="utf-8")
MIRROR_PY = HERE.parents[1] / "plugins" / "decisionbits-local" / "mirror.py"
subprocess.run([sys.executable, "-I", str(MIRROR_PY), "listado", str(cp), "ventas/portal", str(lst)], check=True, capture_output=True)
sys.path.insert(0, str(HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "development"))
import follow_up as fu  # noqa: E402
try:
    fu.check_in_copy(cp, "ventas/portal/taller/seguimiento-anterior.md")
    ok(False, "check_in_copy let through a path no listing covers")
except fu.Failure as ex:
    ok("no listing covers" in str(ex), f"the reason names the listing: {ex}")
shutil.rmtree(d, True)

print("The repositories (2.2.0), and saving only where the account writes")
c, o, e = run(root(), {"routes": {}}, "--repositorios")
ok(c == 0 and o == "muestra/portal\n", f"--repositorios prints one per line: {o!r} {e[-200:]}")
r = root()
(r / "guia.md").write_text("# Muestra\n\nZona horaria: UTC\n\n## Áreas\n| Área | Responsable | Cuenta | Acceso |\n|---|---|---|---|\n"
                          "| ventas/ | Beto Ruiz | beto@muestra.test · colabora: carla@muestra.test | público |\n", encoding="utf-8")
c, o, e = run(r, github(PULLS, merged_by=WHO), "--save", "--cuenta", "dani@muestra.test")
ok(c == 4 and not (r / "ventas/portal/entregables/seguimiento.md").exists() and "no responde por ventas/portal" in e,
   f"an account that does not write saves nothing and exits with 4: {c} {e[-200:]}")
for who in ("beto@muestra.test", "carla@muestra.test"):
    r2 = root()
    (r2 / "guia.md").write_text((r / "guia.md").read_text(encoding="utf-8"), encoding="utf-8")
    c, o, e = run(r2, github(PULLS, merged_by=WHO), "--save", "--cuenta", who)
    ok(c == 0 and (r2 / "ventas/portal/entregables/seguimiento.md").is_file(), f"{who} writes in the area and saves (exit {c}): {e[-200:]}")
r3 = root()
(r3 / "guia.md").write_text((r / "guia.md").read_text(encoding="utf-8").replace("| ventas/ |", "| ventas/ |".replace("ventas", unicodedata.normalize("NFD", "ventás"))), encoding="utf-8")
import follow_up as _fu  # noqa: E402
ok(_fu.writes_in(r3, unicodedata.normalize("NFC", "ventás") + "/portal", "BETO@muestra.test"),
   "an accented area in NFD and an account in capitals still match (2.2.0 review)")

# the line «Design:» with several sections, each «changed» with a note in parentheses (2.4.1; platform#148 and #155,
# which 2.4.0 read as «no se entiende»)
_lines = {
    148: "Design: board section changed (the «Desarrollo» view) and record format changed (`node_details.development`, written by the importer outside the create act), yes of Juanjo Jiménez-Alfaro",
    155: "Design: solution-design.md section 5, block 8 changed (editing, closing, reopening and moving a project leave F4), yes of Juanjo Jiménez-Alfaro",
    157: "Design: Cómo funciona, Reglas and Lo que está abierto changed, yes of Juanjo Jiménez-Alfaro",
    160: "Design: unchanged",
    161: "Design: board changed (a note, yes of Juanjo Jiménez-Alfaro",
    162: "Design: board, yes of Juanjo Jiménez-Alfaro",
}
_d = {"repo": "o/r", "pulls": [{"number": n, "title": f"P{n} · x", "merged_at": "2026-12-16T10:00:00Z",
                               "created_at": "2026-12-16T09:00:00Z", "user": {"login": "juanjo"}, "body": b}
                              for n, b in _lines.items()]}
_out = _fu.design_lines(_d, None, None)
_bad = {n for n in _lines if any(f"o/r#{n} " in x and "no se entiende" in x for x in _out)}
import time as _time  # noqa: E402
_t = _time.monotonic()
_fu.design_lines({"repo": "o/r", "pulls": [dict(_d["pulls"][0], number=170, body="Design: " + "A changed (x) and B changed (y) " * 2000 + "no yes"),
                                           dict(_d["pulls"][0], number=171, body="Design: " + "a, changed " * 5000)]}, None, None)
ok(_time.monotonic() - _t < 2, f"a long «Design:» line without «, yes of» does not hang the follow-up ({_time.monotonic() - _t:.2f}s; 2.4.1 review)")
ok(_bad == {161, 162}, f"«changed (note) and … changed (note), yes of» is understood; an unclosed note or no «changed» is not: {_out}")

print(f"\n{'All good' if not failures else str(failures) + ' failures'}")
sys.exit(1 if failures else 0)
