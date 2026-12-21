#!/usr/bin/env python3
"""P136 · La plantilla de los dibujos, en `context-core` · scenario 1 (esencial): una sola plantilla, dentro del paquete, sin cambiar.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

Contexto: la decisión decisionbits-product/platform#2026-12-20-7 hace de los dos dibujos de la arquitectura una vista del tablero del servidor (P71 de platform), y el servidor instala `context-core` desde `plugins/decisionbits-local/lib` en un tag sin copiar código. Hoy la plantilla `drawing.html` vive en `skills/development/`, fuera del paquete; `drawings_view` ya está en `context_core.dev_view`. Juanjo Jiménez-Alfaro eligió el 20 de diciembre que la plantilla se mueva en esta misma versión. Toca `lib/context_core/`, que es «Delicado»: la revisión lleva la lente de riesgos. El lado del servidor (subir su tag y servir la vista) es de P71 de platform, en su propio pull request.

1. **(esencial) Una sola plantilla, dentro del paquete, sin cambiar.** Dado el plugin 2.5.0, cuando se busca la plantilla de los dibujos, entonces está en `lib/context_core/drawing.html`, con el mismo sha256 que `skills/development/drawing.html` en `v2.4.1`; `skills/development/drawing.html` ya no existe, ninguna otra copia queda en el repositorio y `drawings.py` ya no tiene `TEMPLATE`.

Diseño de P136: sin cambios en `diseno.md`, que no dice dónde vive la plantilla.

Revisión de P136: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas: cómo se construye la rueda sin red ni restos en `lib/`; `package-data` declarado; la función con nombre, firma y error; dos páginas de referencia de `v2.4.1` y la fecha fija; qué escenarios dan el rojo; el mismo contenido por su sha256; la descarga para todo script que importa el paquete, con su prueba en `test_prepare.py` y sin escribir nada si falta; la lista exacta de pruebas que cambian de ruta; la matriz de Python; y estas líneas, separadas de las de P135.

How: file checks: `plugins/decisionbits-local/lib/context_core/drawing.html` exists with the SHA-256 of
`skills/development/drawing.html` in v2.4.1 (computed from that file at 6278e86 and written here, `SHA_241`);
`skills/development/drawing.html` does not exist; no other file named `drawing.html` is in the repository outside `.git`;
and `skills/development/drawings.py` has no `TEMPLATE`.

This file also holds what the other P136_* files share (the paths, the SHA-256, how a folder is copied and snapshotted).
Usage, from the repository root: python3 -I tests/acceptance/P136_one_template.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import hashlib, os, re, shutil  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "decisionbits-local"
LIB = PLUGIN / "lib"
PACKAGE = LIB / "context_core"
NEW = PACKAGE / "drawing.html"
OLD = PLUGIN / "skills" / "development" / "drawing.html"
DRAWINGS = PLUGIN / "skills" / "development" / "drawings.py"
PREPARE = PLUGIN / "prepare.py"
# SHA-256 of skills/development/drawing.html in v2.4.1 (commit 6278e86), computed when these tests were written
SHA_241 = "ac8709ef829782da0ee8b32765082623dfea6b00438f3b257bc6ac76fb85ecb9"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def copy_package(dest, without=()):
    """Copies lib/context_core to dest/context_core, without __pycache__ and without the names in «without»."""
    shutil.copytree(str(PACKAGE), str(dest / "context_core"),
                    ignore=shutil.ignore_patterns("__pycache__", *without))
    return dest / "context_core"


def snapshot(d):
    """{relative path: (kind, bytes or None, mtime_ns)} of every file and folder under d."""
    out = {}
    for base, dirs, files in os.walk(d):
        for x in dirs:
            p = pathlib.Path(base) / x
            out[str(p.relative_to(d)) + "/"] = ("dir", None, None)
        for x in files:
            p = pathlib.Path(base) / x
            out[str(p.relative_to(d))] = ("file", p.read_bytes(), p.stat().st_mtime_ns)
    return out


def last(t, n=3):
    return " | ".join([l for l in (t or "").splitlines() if l.strip()][-n:])


def scenarios(rep):
    problems = []
    if not NEW.is_file():
        problems.append("plugins/decisionbits-local/lib/context_core/drawing.html does not exist")
    elif sha(NEW) != SHA_241:
        problems.append(f"lib/context_core/drawing.html has SHA-256 {sha(NEW)}, not v2.4.1's {SHA_241}")
    if OLD.exists():
        problems.append("plugins/decisionbits-local/skills/development/drawing.html still exists")
    others = []
    for base, dirs, files in os.walk(REPO):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            p = pathlib.Path(base) / f
            if f == "drawing.html" and p != NEW and p != OLD:
                others.append(str(p.relative_to(REPO)))
    if others:
        problems.append(f"other copies of drawing.html are in the repository: {others}")
    if not DRAWINGS.is_file():
        problems.append("skills/development/drawings.py is not there")
    elif re.search(r"\bTEMPLATE\b", DRAWINGS.read_text(encoding="utf-8")):
        problems.append("skills/development/drawings.py still has TEMPLATE")
    rep.escenario("1 · Una sola plantilla, dentro del paquete, sin cambiar (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P136", scenarios)
