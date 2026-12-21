#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 3 (esencial): los dibujos de una carpeta no cambian.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

3. **(esencial) Los dibujos de una carpeta no cambian.** Dado un proyecto de muestra con diseño y arquitectura que lleva «actualizado» en su cabecera, cuando `drawings.py` escribe las dos páginas en 2.5.0, entonces son byte a byte las dos páginas de referencia guardadas en `tests/acceptance/`, generadas con `v2.4.1` en el commit de pruebas (regresión: pasa antes del código; el rojo del borrador lo dan 1, 2, 4 y 6).

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: the sample root kept beside this file, `P136_reference_sample.json` (P05_readers.py's sample root, with P61's
`arquitectura.md` whose header carries «actualizado: 2026-11-16», written out when these tests were made so the reference
does not move if those samples change), is written to a temporary folder; `skills/development/drawings.py <root>
ventas/portal` runs over it and the two pages it writes must be, byte for byte, `P136_reference_modelo-de-datos.html` and
`P136_reference_arquitectura.html`, generated with v2.4.1's `drawings.py` (commit 6278e86) when these tests were written.
Generated twice then, the same bytes: they carry no date of the day they are made. A regression: it passes before the
piece too.
Usage, from the repository root: python3 -I tests/acceptance/P136_folder_drawings_same.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import atexit, json, shutil, subprocess, tempfile  # noqa: E402
import P136_one_template as T  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
SAMPLE = HERE / "P136_reference_sample.json"
PAGES = (("ventas/portal/entregables/modelo-de-datos.html", HERE / "P136_reference_modelo-de-datos.html"),
         ("ventas/portal/entregables/arquitectura.html", HERE / "P136_reference_arquitectura.html"))


def scenarios(rep):
    problems = []
    for f in (SAMPLE,) + tuple(ref for _, ref in PAGES):
        if not f.is_file():
            raise flow.Montaje(f"{f.name} is not beside this test")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p136-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in json.loads(SAMPLE.read_text(encoding="utf-8")).items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    if not T.DRAWINGS.is_file():
        problems.append("skills/development/drawings.py is not there")
    else:
        p = subprocess.run([sys.executable, "-I", str(T.DRAWINGS), str(root), "ventas/portal"], cwd=str(T.REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=120, env={"PATH": __import__("os").environ.get("PATH", ""),
                                                               "PYTHONDONTWRITEBYTECODE": "1"})
        if p.returncode != 0:
            problems.append(f"drawings.py exited with {p.returncode}: «{T.last(p.stdout)}»")
        else:
            for path, ref in PAGES:
                page = root / path
                if not page.is_file():
                    problems.append(f"drawings.py did not write {path}")
                elif page.read_bytes() != ref.read_bytes():
                    problems.append(f"{path} is not, byte for byte, {ref.name} (v2.4.1's page)")
    rep.escenario("3 · Los dibujos de una carpeta no cambian (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
