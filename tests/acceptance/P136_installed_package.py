#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 2 (esencial): el paquete instalado la lleva, y se lee al llamarla.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

2. **(esencial) El paquete instalado la lleva, y se lee al llamarla.** Dado `lib/pyproject.toml`, entonces declara `[tool.setuptools.package-data] context_core = ["drawing.html"]`; construida la rueda desde una copia temporal de `lib/` (`pip wheel --no-build-isolation --no-deps`, con `setuptools` fijado en `tests.yml`; sin él la prueba sale `NO_CORRIO`, nunca pasa), la rueda lleva `context_core/drawing.html`, y nada queda escrito dentro de `lib/`. La función `context_core.dev_view.drawing_template() -> str` devuelve su texto leído junto al módulo al llamarla, no al importar `dev_view`, con Python 3.9; si falta, lanza `FileNotFoundError` que nombra el archivo. P71 de platform depende de ese nombre y esa firma.

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: - `lib/pyproject.toml` has a table `[tool.setuptools.package-data]` with `context_core = ["drawing.html"]` (read as
  text, so it runs with Python 3.9, which has no `tomllib`).
- The wheel: `lib/` is copied to a temporary folder (without `__pycache__`, `build` or `*.egg-info`) and
  `python -m pip wheel --no-build-isolation --no-deps --no-index -w <tmp> <copy>` runs with this Python; the wheel holds
  `context_core/drawing.html` with v2.4.1's SHA-256, and the real `lib/` is the same before and after (files, folders and
  modification times). Without `setuptools` importable, or with a `setuptools` that this Python cannot use (Debian's,
  which asks for `install_layout`, under a Python not from Debian), the wheel is not checked: if every other check
  passes the test exits 77 («RESULTADO: saltada», NO_CORRIO for the control), never 0; if another fails, it fails.
- `context_core.dev_view.drawing_template()`, on a temporary copy of the package in a new process: importing
  `dev_view` does not raise; the call returns the text of `drawing.html` beside the module; the text is read at the call,
  not at the import (the copy's file is changed after the import and the call returns the new text); and with the file
  removed the call raises `FileNotFoundError` whose message names `drawing.html`, while importing `dev_view` still does
  not raise.
Usage, from the repository root: python3 -I tests/acceptance/P136_installed_package.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import os, re, shutil, subprocess, tempfile, zipfile, atexit  # noqa: E402
import P136_one_template as T  # noqa: E402

SKIPPED = 77

PROBE = """
import sys, hashlib
sys.path.insert(0, sys.argv[1])
from context_core import dev_view
mode = sys.argv[2]
if mode == "import":
    print("IMPORTED"); sys.exit(0)
if mode == "late":
    open(sys.argv[3], "w", encoding="utf-8").write("cambiado después de importar")
try:
    t = dev_view.drawing_template()
except FileNotFoundError as e:
    print("FILENOTFOUND " + str(e)); sys.exit(0)
print("TYPE " + type(t).__name__)
print("SHA " + hashlib.sha256(t.encode("utf-8")).hexdigest() if isinstance(t, str) else "SHA none")
print("TEXT " + (t[:40] if isinstance(t, str) else ""))
"""


def probe(where, mode, extra=()):
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR") or k.startswith("LC_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    p = subprocess.run([sys.executable, "-I", "-c", PROBE, str(where), mode, *extra], stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=60, env=env,
                       cwd=str(where))
    return p.returncode, p.stdout, p.stderr


def check_pyproject(problems):
    f = T.LIB / "pyproject.toml"
    text = f.read_text(encoding="utf-8") if f.is_file() else ""
    m = re.search(r"^\[tool\.setuptools\.package-data\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    if not m:
        problems.append("lib/pyproject.toml has no table [tool.setuptools.package-data]")
    elif not re.search(r"""^\s*["']?context_core["']?\s*=\s*\[\s*["']drawing\.html["']\s*,?\s*\]""", m.group(1), re.M):
        problems.append('[tool.setuptools.package-data] of lib/pyproject.toml does not say context_core = ["drawing.html"]')


def check_template(problems, tmp):
    where = tmp / "paquete"
    where.mkdir()
    pkg = T.copy_package(where)
    html = pkg / "drawing.html"
    rc, out, err = probe(where, "call")
    if rc != 0:
        problems.append(f"context_core.dev_view.drawing_template() could not be called on a copy of the package: «{T.last(err or out)}»")
    elif "FILENOTFOUND" in out:
        problems.append(f"with drawing.html in the package, drawing_template() raises FileNotFoundError: «{T.last(out)}»")
    elif "TYPE str" not in out:
        problems.append(f"drawing_template() does not return a str: «{T.last(out)}»")
    elif html.is_file() and f"SHA {T.sha(html)}" not in out:
        problems.append("drawing_template() does not return the text of drawing.html beside the module")
    if html.is_file():
        rc, out, err = probe(where, "late", (str(html),))
        if rc != 0 or "TEXT cambiado después de importar" not in out:
            problems.append(f"drawing_template() does not read the file when it is called (changed after the import, the "
                            f"call does not return the new text): «{T.last(out + err)}»")
        html.unlink()
    rc, out, err = probe(where, "import")
    if rc != 0 or "IMPORTED" not in out:
        problems.append(f"with drawing.html missing, importing context_core.dev_view raises: «{T.last(err or out)}»")
    rc, out, err = probe(where, "call")
    if rc != 0 or not re.search(r"FILENOTFOUND .*drawing\.html", out):
        problems.append(f"with drawing.html missing, drawing_template() does not raise a FileNotFoundError naming "
                        f"drawing.html: «{T.last(out + err)}»")


def check_wheel(problems, tmp):
    """Returns None when the wheel was checked, or the reason it could not be."""
    import importlib.util
    if importlib.util.find_spec("setuptools") is None:
        return "setuptools is not importable in this Python"
    copy = tmp / "lib"
    shutil.copytree(str(T.LIB), str(copy), ignore=shutil.ignore_patterns("__pycache__", "build", "*.egg-info"))
    out_dir = tmp / "rueda"
    out_dir.mkdir()
    before = T.snapshot(T.LIB)
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR") or k.startswith("LC_")}
    env.update(PYTHONDONTWRITEBYTECODE="1", PIP_NO_INPUT="1", PIP_DISABLE_PIP_VERSION_CHECK="1")
    try:
        p = subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-build-isolation", "--no-deps", "--no-index",
                            "-w", str(out_dir), str(copy)], cwd=str(tmp), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240, env=env)
    except subprocess.TimeoutExpired:
        problems.append("pip wheel took more than 240 seconds")
        return None
    if T.snapshot(T.LIB) != before:
        problems.append("building the wheel from a copy left something written in, or changed, the real lib/")
    wheels = sorted(out_dir.glob("*.whl"))
    if p.returncode != 0 or not wheels:
        if "install_layout" in p.stdout or "No module named pip" in p.stdout:
            return "this Python cannot build with the setuptools or pip it finds: «" + T.last(p.stdout, 2) + "»"
        problems.append(f"pip wheel of a copy of lib/ failed (exit {p.returncode}): «{T.last(p.stdout)}»")
        return None
    with zipfile.ZipFile(str(wheels[0])) as z:
        names = z.namelist()
        if "context_core/drawing.html" not in names:
            problems.append(f"the wheel {wheels[0].name} does not carry context_core/drawing.html")
        else:
            import hashlib
            if hashlib.sha256(z.read("context_core/drawing.html")).hexdigest() != T.SHA_241:
                problems.append("the wheel's context_core/drawing.html is not v2.4.1's template")
    return None


def scenarios(rep):
    problems = []
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p136-"))
    atexit.register(shutil.rmtree, tmp, True)
    check_pyproject(problems)
    check_template(problems, tmp)
    why = check_wheel(problems, tmp)
    title = "2 · El paquete instalado la lleva, y se lee al llamarla (esencial)"
    if why and not problems:
        print(f"  SALTADA P136 · {title}: the wheel could not be built here ({why}); the other checks pass")
        print("RESULTADO: saltada", flush=True)
        sys.exit(SKIPPED)
    if why:
        problems.append(f"(the wheel was not checked: {why})")
    rep.escenario(title, problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
