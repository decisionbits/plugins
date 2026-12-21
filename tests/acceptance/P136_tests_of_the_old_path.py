#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 5: las pruebas que leían la ruta vieja.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

5. **Las pruebas que leían la ruta vieja.** Dadas las pruebas activas que leen `skills/development/drawing.html`, cuando cambia la ruta, entonces cambian solo dos constantes (`P15_window_and_icon.py` y `P21_lines_that_follow.py`) y las dos líneas de `SUMMARY.md` que la nombran; P19, P20, P27 y P28, que la heredan de P21, siguen pasando sin tocarse. Es un cambio de ruta, no se quita ninguna comprobación; se enseña a quien acepta el antes y el después de esas líneas.

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: - `P15_window_and_icon.py`'s `DRAWING` and `P21_lines_that_follow.py`'s `DIBUJO` point to
  `lib/context_core/drawing.html` (the line that defines each, read as text), and each file is v2.4.1's but for that one
  line: with it put back as v2.4.1 had it, the file's SHA-256 is v2.4.1's (written here). P19, P20, P27 and P28's test
  files are v2.4.1's, by their SHA-256: they are not touched.
- The two bullets of `SUMMARY.md` that named the old path (the layout's, «- The layout (P19 to P21…», and the detail
  window's, «- The detail window (P15…», in the paragraph «Changed in 2.0.0 by P61») name
  `lib/context_core/drawing.html` and no longer `skills/development/drawing.html`.
- The tests of P15, P19, P20, P21, P27 and P28 pass, run with `run.py`.
Usage, from the repository root: python3 -I tests/acceptance/P136_tests_of_the_old_path.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import hashlib, re  # noqa: E402
import P136_one_template as T  # noqa: E402
import P135_folder_or_server as R  # noqa: E402  (how other pieces' tests are run)

HERE = pathlib.Path(__file__).resolve().parent
# (file, constant, its v2.4.1 line, the SHA-256 of the file in v2.4.1)
CONSTANTS = (
    ("P15_window_and_icon.py", "DRAWING",
     'DRAWING = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawing.html"',
     "4713c9b1414fd75c526594cc0c91e7ab16eaf497bfa847679d7ef07d2c7f0e08"),
    ("P21_lines_that_follow.py", "DIBUJO",
     'DIBUJO = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawing.html"',
     "dad9e77eba68efdd09816927665125318564addd943094a7f8fb388189a5589b"),
)
UNTOUCHED = {
    "P19_boxes_that_speak.py": "05f6eafd3c0db9466486cc27ad2f228035074650609a64a8e6086ffae5a5b8b3",
    "P20_base_without_lines.py": "ee994c542a1470ee2df85aaa4b736b94758d2548b035729c02e6eccb59e53512",
    "P27_data_by_groups.py": "63100d74cf77c0fb05f7e731213e2d9ff4e2146f8af77e965e824ca0b968b6b3",
    "P28_the_system.py": "36f5615ce06040a1d56444e4f3fafcd3f82e83c6880e4491f02a4bfe595f5bab",
}


def constant_line(text, name):
    m = re.search(rf"^{name}\s*=.*$", text, re.M)
    return m.group(0) if m else None


def scenarios(rep):
    problems = []
    for name, const, old, digest in CONSTANTS:
        f = HERE / name
        text = f.read_text(encoding="utf-8") if f.is_file() else ""
        line = constant_line(text, const)
        if line is None:
            problems.append(f"{name} has no line «{const} = …»")
            continue
        if not re.search(r"lib.{0,8}context_core.{0,8}drawing\.html", line) or "skills" in line:
            problems.append(f"{const} in {name} does not point to lib/context_core/drawing.html: «{line.strip()}»")
        put_back = text.replace(line, old, 1)
        if hashlib.sha256(put_back.encode("utf-8")).hexdigest() != digest:
            problems.append(f"{name} changes more than its constant {const}: with it put back, it is not v2.4.1's")
    for name, digest in UNTOUCHED.items():
        f = HERE / name
        if not f.is_file() or T.sha(f) != digest:
            problems.append(f"{name} was touched (it is not v2.4.1's)")
    summary = (HERE / "SUMMARY.md").read_text(encoding="utf-8")
    for start in ("- The layout (P19 to P21", "- The detail window (P15"):
        bullet = next((l for l in summary.splitlines() if l.startswith(start)), None)
        if bullet is None:
            problems.append(f"SUMMARY.md has no bullet «{start}…»")
        elif "skills/development/drawing.html" in bullet or not re.search(r"lib/context_core/drawing\.html", bullet):
            problems.append(f"the bullet «{start}…» of SUMMARY.md does not name lib/context_core/drawing.html instead of the old path")
    R.regression(problems, "P15", "P19", "P20", "P21", "P27", "P28")
    rep.escenario("5 · Las pruebas que leían la ruta vieja", problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
