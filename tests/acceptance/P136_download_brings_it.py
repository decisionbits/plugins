#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 4: la descarga la trae con su huella.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

4. **La descarga la trae con su huella.** Dado cualquier script que importa `context_core` bajado al computador con `prepare.py` (`open.py`, `close.py`, `build_view.py`, `drawings.py`), cuando se baja, entonces `context_core/drawing.html` viene con los `.py` del paquete, comprobado por su sha256 como ellos: la regla es todo archivo de `lib/context_core/` salvo `__pycache__`, y cada descarga pesa por eso unos 50 KB más. Si falta o no coincide, el comando falla como hoy con un `.py` (un caso nuevo en `tests/session/test_prepare.py`, con su `curl` falso). `drawings.py` lee la plantilla antes de escribir: sin ella sale con 2, dice cuál falta y no crea carpeta ni ninguna de las dos páginas.

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: - `prepare.py '$HOME/x' <script>` for `skills/development/drawings.py`, `skills/session/open.py`,
  `skills/session/close.py` and `skills/board/build_view.py`: its DOWNLOAD line carries, for every file of
  `lib/context_core/` but `__pycache__` (so `drawing.html` too), `'<its SHA-256>  context_core/<name>'` and a `curl`
  that brings it with `-o context_core/<name>` from `…/plugins/decisionbits-local/lib/context_core/<name>`. The SHA-256
  of `drawing.html` is the file's, or v2.4.1's when the file is not there yet.
- `tests/session/test_prepare.py` names `drawing.html` (its new case) and passes, run as `tests.yml` runs it.
- `drawings.py` copied to a temporary folder with a copy of the package beside it that lacks `drawing.html` (as
  `prepare.py` leaves it when the template did not arrive), over a sample root (`P136_reference_sample.json`): it exits
  with 2, its output names `drawing.html`, and the root is the same as before (no file and no folder created).
Usage, from the repository root: python3 -I tests/acceptance/P136_download_brings_it.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import atexit, json, os, shutil, subprocess, tempfile  # noqa: E402
import P136_one_template as T  # noqa: E402

SCRIPTS = ("skills/development/drawings.py", "skills/session/open.py", "skills/session/close.py", "skills/board/build_view.py")
SAMPLE = pathlib.Path(__file__).resolve().parent / "P136_reference_sample.json"


def env():
    e = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR") or k.startswith("LC_")}
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    return e


def package_files():
    """{name: sha} of every file of lib/context_core but __pycache__, with drawing.html always among them."""
    out = {}
    for f in sorted(T.PACKAGE.rglob("*")):
        if f.is_file() and "__pycache__" not in f.relative_to(T.PACKAGE).parts:
            out[f.relative_to(T.PACKAGE).as_posix()] = T.sha(f)
    out.setdefault("drawing.html", T.SHA_241)
    return out


def check_downloads(problems):
    files = package_files()
    for script in SCRIPTS:
        p = subprocess.run([sys.executable, "-I", str(T.PREPARE), "$HOME/x", script], cwd=str(T.REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=60, env=env())
        line = next((l for l in p.stdout.splitlines() if l.startswith("DOWNLOAD ")), None)
        if p.returncode != 0 or line is None:
            problems.append(f"prepare.py for {script} exited with {p.returncode} without a DOWNLOAD line: «{T.last(p.stdout + p.stderr)}»")
            continue
        lacking = [n for n, h in files.items()
                   if f"'{h}  context_core/{n}'" not in line
                   or f"-o context_core/{n} " not in line
                   or f"/plugins/decisionbits-local/lib/context_core/{n}" not in line]
        if lacking:
            problems.append(f"the DOWNLOAD line of prepare.py for {script} does not bring, checked by its SHA-256, "
                            f"context_core/{', context_core/'.join(lacking)}")


def check_test_prepare(problems):
    f = T.REPO / "tests" / "session" / "test_prepare.py"
    if not f.is_file():
        problems.append("tests/session/test_prepare.py is not there")
        return
    if "drawing.html" not in f.read_text(encoding="utf-8"):
        problems.append("tests/session/test_prepare.py has no case for context_core/drawing.html")
    p = subprocess.run([sys.executable, str(f)], cwd=str(T.REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240, env=env())
    if p.returncode != 0:
        problems.append(f"tests/session/test_prepare.py fails (exit {p.returncode}): «{T.last(p.stdout)}»")


def check_without_template(problems):
    if not T.DRAWINGS.is_file():
        problems.append("skills/development/drawings.py is not there")
        return
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p136-"))
    atexit.register(shutil.rmtree, tmp, True)
    here = tmp / "x"
    here.mkdir()
    shutil.copy2(str(T.DRAWINGS), str(here / "drawings.py"))
    T.copy_package(here, without=("drawing.html",))
    root = tmp / "raiz"
    for path, text in json.loads(SAMPLE.read_text(encoding="utf-8")).items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    before = T.snapshot(root)
    p = subprocess.run([sys.executable, "-I", str(here / "drawings.py"), str(root), "ventas/portal"], cwd=str(here),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace", timeout=120, env=env())
    if p.returncode != 2:
        problems.append(f"drawings.py with a package that lacks drawing.html exits with {p.returncode}, not 2: «{T.last(p.stdout)}»")
    if "drawing.html" not in p.stdout:
        problems.append(f"drawings.py with a package that lacks drawing.html does not name it: «{T.last(p.stdout)}»")
    after = T.snapshot(root)
    if after != before:
        new = sorted(set(after) - set(before)) or sorted(k for k in after if after[k] != before.get(k))
        problems.append(f"drawings.py with a package that lacks drawing.html wrote in the root: {new[:4]}")


def scenarios(rep):
    problems = []
    if not SAMPLE.is_file():
        raise flow.Montaje(f"{SAMPLE.name} is not beside this test")
    check_downloads(problems)
    check_test_prepare(problems)
    check_without_template(problems)
    rep.escenario("4 · La descarga la trae con su huella", problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
