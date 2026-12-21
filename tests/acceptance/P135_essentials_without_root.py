#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 9: las esenciales sin raíz.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

9. **Las esenciales sin raíz.** Dado el `SUMMARY.md` (o `RESUMEN.md`) de un repositorio y su lista de piezas activas, cuando la sesión corre `python3 follow_up.py --resumen <SUMMARY.md> --activas <.github/active-pieces.txt> --esenciales-salvo <piezas>`, entonces imprime como JSON, por pieza, los títulos terminados en «(esencial)» de cada pieza activa que no es de las nombradas, sin leer raíz ni GitHub; las filas «Añadido:» no cuentan; una fila de una sección compartida («P53 + P57») sale si alguna de sus piezas es activa y no nombrada. Con `--resumen`, `raiz` y `proyecto` dejan de ser obligatorios; sin él, todo sigue como hoy. Un resumen con la forma del kit y sin esenciales da `{}` y sale con 0; uno sin la forma, «resumen sin la forma del kit» y nunca cero; un archivo que no existe, error con su ruta y salida 2.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How: `follow_up.py --resumen <SUMMARY.md> --activas <active-pieces.txt> --esenciales-salvo <P..,P..>`, run from a
temporary folder with `raiz` and `proyecto` not given, a fake `gh` first in the PATH that records any call and fails, and
the proxy pointed nowhere, over sample files written here with the kit's form (`## <ID> · <name>` sections, a table whose
first column is «Título», rows ending «(esencial)», a row «Añadido:», a shared section «## P53 + P57 · …», a phase
section without a table, and prose after a table that says «(esencial)»). The JSON on stdout is read as {piece: [titles]};
a title is compared without a trailing «(esencial)», since the scenario does not fix whether the script keeps it, and a
shared row may come under P53, P57 or the section's own key. Then: a summary with the form and no essentials gives `{}`
and 0; one without the form says «resumen sin la forma del kit» and does not exit 0; a `--resumen` or `--activas` that
does not exist gives exit 2 naming its path; and without `--resumen`, `raiz` and `proyecto` are still required (argparse,
exit 2), as today (that part passes before the piece too).
Usage, from the repository root: python3 -I tests/acceptance/P135_essentials_without_root.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P135_folder_or_server as T  # noqa: E402  (what P135's tests share)
import atexit, json, os, re, shutil, subprocess, tempfile  # noqa: E402

SUMMARY = """# Resumen de las pruebas de aceptación

Texto de arriba, sin pieza.

## F01 · Una fase (P01 a P04)

Un párrafo de fase, sin tabla.

## P01 · Lista

| Título | Situación | Qué pasa |
|---|---|---|
| 1 · Ver la lista (esencial) | a | b |
| 2 · Ordenar la lista | a | b |
| Añadido: la lista vacía (esencial) | a | b |

Prosa después de la tabla, que dice (esencial) sin ser una fila.

## P02 · Precios

| Título | Qué pasa |
|---|---|
| 1 · Ver el precio (esencial) | b |

## P03 · Pedido

| Título | Qué pasa |
|---|---|
| 1 · Pedir (esencial) | b |

## P53 + P57 · Compartida

| Título | Qué pasa |
|---|---|
| 1 · Lo compartido (esencial) | b |

## P04 · Sin esenciales

| Título | Qué pasa |
|---|---|
| 1 · Nada esencial | b |
"""

NO_ESSENTIALS = """# Resumen

## P01 · Lista

| Título | Qué pasa |
|---|---|
| 1 · Ver la lista | b |
| Añadido: algo (esencial) | b |
"""

WITHOUT_FORM = """# Resumen

## P01 · Lista

- Ver la lista (esencial): se ve la lista.
- Ordenar: se ordena.
"""

ACTIVE = "# Piezas activas\nP01\nP02\nP04\nP57\n"


def essential_titles(out):
    """{key: [titles without a trailing «(esencial)»]} from the JSON the script printed, or None with the reason."""
    try:
        j = json.loads(out)
    except ValueError:
        return None, f"it does not print a JSON: «{out.strip()[:160]}»"
    if not isinstance(j, dict) or not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in j.values()):
        return None, f"its JSON is not {{piece: [titles]}}: «{out.strip()[:160]}»"
    return {k: [re.sub(r"\s*\(esencial\)\s*$", "", x).strip() for x in v] for k, v in j.items()}, None


def where(titles, title):
    return [k for k, v in titles.items() if title in v]


def run(args, cwd):
    """Runs follow_up.py with a fake gh first in the PATH that records any call. Returns (code, stdout, stderr, gh calls)."""
    gh = cwd / "bin"
    gh.mkdir(exist_ok=True)
    calls = cwd / "gh-calls"
    (gh / "gh").write_text(f"#!/bin/sh\necho \"$@\" >> '{calls}'\nexit 1\n", encoding="utf-8")
    (gh / "gh").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k in ("HOME", "LANG", "TMPDIR") or k.startswith("LC_")}
    env.update(PATH=f"{gh}{os.pathsep}{os.environ.get('PATH', '')}", PYTHONDONTWRITEBYTECODE="1",
               HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9", GH_TOKEN="", GITHUB_TOKEN="")
    try:
        p = subprocess.run([sys.executable, "-I", str(T.FOLLOW_UP), *args], cwd=str(cwd), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=60, env=env)
    except subprocess.TimeoutExpired:
        return None, "", "took more than 60 seconds", ""
    return p.returncode, p.stdout, p.stderr, calls.read_text(encoding="utf-8") if calls.is_file() else ""


def scenarios(rep):
    problems = []
    if not T.FOLLOW_UP.is_file():
        problems.append("skills/development/follow_up.py is not there")
        rep.escenario("9 · Las esenciales sin raíz", problems)
        return
    d = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p135-"))
    atexit.register(shutil.rmtree, d, True)
    (d / "SUMMARY.md").write_text(SUMMARY, encoding="utf-8")
    (d / "sin-esenciales.md").write_text(NO_ESSENTIALS, encoding="utf-8")
    (d / "sin-forma.md").write_text(WITHOUT_FORM, encoding="utf-8")
    (d / "active-pieces.txt").write_text(ACTIVE, encoding="utf-8")
    (d / "solo-p53.txt").write_text("P53\n", encoding="utf-8")
    (d / "p53-p57.txt").write_text("P53\nP57\n", encoding="utf-8")

    def essentials(summary, active, salvo, what):
        rc, out, err, calls = run(["--resumen", str(d / summary), "--activas", str(d / active), "--esenciales-salvo", salvo], d)
        if calls:
            problems.append(f"{what}: follow_up.py called gh ({calls.strip()[:120]}): it must read neither root nor GitHub")
        if rc != 0:
            problems.append(f"{what}: follow_up.py --resumen exited with {rc}, not 0: «{T_last(out + err)}»")
            return None
        titles, why = essential_titles(out)
        if why:
            problems.append(f"{what}: {why}")
        return titles

    # the main case: P01 active and not named, P02 named, P03 not active, P04 without essentials, P53 + P57 with P57 active
    t = essentials("SUMMARY.md", "active-pieces.txt", "P02", "P01, P02, P04 and P57 active, P02 named")
    if t is not None:
        if not [k for k in where(t, "1 · Ver la lista") if re.search(r"\bP01\b", k)]:
            problems.append(f"P01's «1 · Ver la lista (esencial)» is not under P01: {json.dumps(t, ensure_ascii=False)[:300]}")
        if where(t, "2 · Ordenar la lista"):
            problems.append("a title without «(esencial)» («2 · Ordenar la lista») comes out")
        if [k for k, v in t.items() for x in v if x.startswith("Añadido:")]:
            problems.append("a row «Añadido:» counts as an essential")
        if where(t, "1 · Ver el precio"):
            problems.append("an essential of P02, named in --esenciales-salvo, comes out")
        if where(t, "1 · Pedir"):
            problems.append("an essential of P03, which is not active, comes out")
        if not [k for k in where(t, "1 · Lo compartido") if re.search(r"\bP53\b|\bP57\b", k)]:
            problems.append("the row of the shared section «P53 + P57», with P57 active and not named, does not come out "
                            "under P53 or P57")
        if [k for k in t if re.search(r"\bP0?[23]\b", k) and t[k]]:
            problems.append(f"a key of P02 or P03 carries titles: {json.dumps(t, ensure_ascii=False)[:300]}")
    # the shared row: only P57 active and P57 named → it does not come out; P53 and P57 active, P57 named → it does
    t = essentials("SUMMARY.md", "solo-p53.txt", "P53", "only P53 active, and named")
    if t is not None and where(t, "1 · Lo compartido"):
        problems.append("the shared row comes out when its only active piece is named")
    t = essentials("SUMMARY.md", "p53-p57.txt", "P57", "P53 and P57 active, P57 named")
    if t is not None and not where(t, "1 · Lo compartido"):
        problems.append("the shared row does not come out when P53 is active and not named")
    # with the kit's form and no essentials: {} and 0
    rc, out, err, _ = run(["--resumen", str(d / "sin-esenciales.md"), "--activas", str(d / "active-pieces.txt"),
                           "--esenciales-salvo", "P02"], d)
    try:
        empty = json.loads(out) == {}
    except ValueError:
        empty = False
    if rc != 0 or not empty:
        problems.append(f"a summary with the kit's form and no essentials gives exit {rc} and «{out.strip()[:120]}», not {{}} "
                        f"and 0 ({T_last(err)})")
    # without the form: «resumen sin la forma del kit», never 0
    rc, out, err, _ = run(["--resumen", str(d / "sin-forma.md"), "--activas", str(d / "active-pieces.txt"),
                           "--esenciales-salvo", "P02"], d)
    if rc == 0 or "resumen sin la forma del kit" not in (out + err):
        problems.append(f"a summary without the kit's form exits with {rc} and does not say «resumen sin la forma del kit» "
                        f"with a code other than 0: «{T_last(out + err)}»")
    # a file that does not exist: an error with its path and exit 2
    missing = d / "no-esta" / "SUMMARY.md"
    rc, out, err, _ = run(["--resumen", str(missing), "--activas", str(d / "active-pieces.txt"), "--esenciales-salvo", "P02"], d)
    if rc != 2 or str(missing) not in (out + err):
        problems.append(f"a --resumen that does not exist exits with {rc} or does not name its path (it must exit 2 naming it): «{T_last(out + err)}»")
    missing = d / "no-esta" / "active-pieces.txt"
    rc, out, err, _ = run(["--resumen", str(d / "SUMMARY.md"), "--activas", str(missing), "--esenciales-salvo", "P02"], d)
    if rc != 2 or str(missing) not in (out + err):
        problems.append(f"an --activas that does not exist exits with {rc} or does not name its path (it must exit 2 naming it): «{T_last(out + err)}»")
    # without --resumen, everything as today: raiz and proyecto still required (argparse, exit 2)
    rc, out, err, calls = run([], d)
    if rc != 2 or not re.search(r"required", err) or "raiz" not in err or "proyecto" not in err:
        problems.append(f"without --resumen, follow_up.py no longer requires raiz and proyecto (exit {rc}): «{T_last(err)}»")
    rep.escenario("9 · Las esenciales sin raíz", problems)


def T_last(t, n=3):
    return " | ".join([l for l in (t or "").splitlines() if l.strip()][-n:])


if __name__ == "__main__":
    flow.principal("P135", scenarios)
