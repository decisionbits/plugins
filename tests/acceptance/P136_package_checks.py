#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 6 (esencial): las comprobaciones del paquete siguen.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

6. **Las comprobaciones del paquete siguen.** Dado `packages/context-core/`, cuando corren sus pruebas e `inline.py --check` en la matriz 3.9 y 3.10 de `tests.yml`, entonces pasan, una prueba nueva del paquete lee la plantilla con `drawing_template()`, e `inline.py --check` no señala archivos nuevos.

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: as `tests.yml` runs them, with this Python: `python3 -m unittest discover -s packages/context-core/tests` and
`python3 packages/context-core/inline.py --check` exit with 0; and a test of the package (a `.py` of
`packages/context-core/tests/`) calls `drawing_template()`. The matrix 3.9 and 3.10 is `tests.yml`'s, seen on GitHub.
Usage, from the repository root: python3 -I tests/acceptance/P136_package_checks.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import os, subprocess  # noqa: E402
import P136_one_template as T  # noqa: E402

def scenarios(rep):
    problems = []
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR") or k.startswith("LC_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for args, what in ((["-m", "unittest", "discover", "-s", "packages/context-core/tests"], "the package's tests"),
                       (["packages/context-core/inline.py", "--check"], "inline.py --check")):
        p = subprocess.run([sys.executable, *args], cwd=str(T.REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240, env=env)
        if p.returncode != 0:
            problems.append(f"{what} fail (exit {p.returncode}): «{T.last(p.stdout)}»")
    tests = T.REPO / "packages" / "context-core" / "tests"
    if not any("drawing_template(" in f.read_text(encoding="utf-8") for f in tests.glob("*.py")):
        problems.append("no test of packages/context-core/tests/ calls drawing_template()")
    rep.escenario("6 · Las comprobaciones del paquete siguen (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
