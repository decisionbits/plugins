#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 6: el método se pone al día a la primera.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

6. El método se pone al día a la primera. Dada una raíz con el `metodo.md` atrasado, entonces la RESPONSE de `open.py`
   da, con el listado de la raíz, la fecha del archivo para `expectedMtimeMs`, y la escritura pasa al primer intento. Si
   aun así se rechaza, se trae el archivo y se repite una vez, sin decirlo, como hoy.

How: P87's sample root (its metodo.md says «versión 2.0.0», behind the plugin's) copied as the session copies it
(P87's copy_flow: the project and entregables/ listed and noted, the rounds of `rutas`), then the root's listing noted
with `mirror.py listado <copia> . <archivo>`, where metodo.md carries mtimeMs 1796843694783. open.py runs on the copy as
the full opening does (`--cuenta ana@muestra.mx --plugin "<the plugin's method line>" --sin-fechas --listado <the
project's listing>`), with MEMORIA_SALIDAS pointing to a temporary folder (the output folder the tests use). Its
RESPONSE step that updates the method names device_commit_files with «expectedMtimeMs» and 1796843694783, and says that
if it is rejected the file is staged and the write repeated once. Without the root's listing noted, the step carries no
expectedMtimeMs (the date is not known) and still says to stage and repeat once if it is rejected.

Usage, from the repository root: python3 -I tests/acceptance/P115_method_at_first_try.py (0 passes, 1 fails, 2 not set up).
"""
import json, os, pathlib, re, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P87_opening_reads_less as O  # noqa: E402
import P102_direct_opening as D  # noqa: E402

OPEN = O.PLUGIN / "skills" / "session" / "open.py"
MTIME = 1796843694783


def root_listing(root):
    entries = []
    for p_ in sorted(root.iterdir()):
        e = {"name": p_.name, "type": "dir" if p_.is_dir() else "file"}
        if p_.is_file():
            e.update(size=p_.stat().st_size, mtimeMs=MTIME if p_.name == "metodo.md" else int(p_.stat().st_mtime * 1000))
        entries.append(e)
    f = O.tmp("aceptacion-p115-l-") / "raiz.json"
    f.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return f


def opening(copy, project_listing):
    out_dir = O.tmp("aceptacion-p115-salidas-")
    env = dict(os.environ, MEMORIA_SALIDAS=str(out_dir))
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(copy), "ventas/portal", "--cuenta", O.ANA,
                        "--plugin", D.plugin_line(), "--sin-fechas", "--listado", str(project_listing)],
                       cwd=str(O.REPO), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace", timeout=180)
    return r.returncode, r.stdout


def method_step(resp):
    return next((l for l in resp.splitlines() if "device_commit_files" in l and "metodo" in l), "")


def scenarios(rep):
    if not OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {OPEN}")
    p = []
    for with_root in (True, False):
        what = "with the root's listing noted" if with_root else "without the root's listing"
        root = O.write_root()
        copy, rounds, asked, q, project_listing = O.copy_flow(root)
        if q:
            raise flow.Montaje(f"{what}: the copy's rounds failed: {q}")
        if with_root:
            rc, out = O.run(O.MIRROR, "listado", copy, ".", root_listing(root))
            if rc != 0:
                raise flow.Montaje(f"mirror.py listado . exited with {rc}: {out.strip()[:200]}")
        rc, out = opening(copy, project_listing)
        if rc != 0:
            p.append(f"{what}: open.py exited with {rc}: {out.strip()[-200:]}")
            continue
        step = method_step(O.response(out))
        if not step:
            p.append(f"{what}: RESPONSE has no step that updates metodo.md with device_commit_files: {O.response(out)[:300]}")
            continue
        has = re.search(r"expectedMtimeMs\D{0,20}" + str(MTIME), step)
        if with_root and not has:
            p.append(f"{what}: the step does not give expectedMtimeMs {MTIME}: «{step[:400]}»")
        if not with_root and "expectedMtimeMs" in step:
            p.append(f"{what}: the step gives an expectedMtimeMs it cannot know: «{step[:400]}»")
        if not D.near(step, r"reject", r"device_stage_files", r"once"):
            p.append(f"{what}: the step does not say that, if rejected, the file is staged and the write repeated once")
    rep.escenario("El método se pone al día a la primera", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
