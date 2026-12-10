#!/usr/bin/env python3
"""P122 · La apertura no pide lo que el listado ya dice que falta · scenarios 1 to 4.

Approved by Juanjo Jiménez-Alfaro: the F22 proposal on 2026-12-09 («Sí, todo»), and its scenarios 1 to 4 changed to
the three filters on 2026-12-10 (decision card «¿Arreglo la apertura del eval 28 con los tres filtros, sin listar
áreas?», «Sí, los tres filtros»), in decisionbits-product/plugin/taller/escenarios-F22.md:

1. Lo que un listado completo niega no se pide (esencial). Dado un listado anotado y completo que cubre una ruta y no la
   tiene, cuando `mirror.py rutas` arma una ronda, entonces no la propone, la anota como que falta y no la busca en
   `_ARCHIVO` donde un listado también dice que no está. Una ruta que ningún listado completo cubre se sigue pidiendo
   como hoy.
2. Lo restringido que la apertura no lee no se copia (esencial). Dado un proyecto declarado restringido en el índice de
   su área, o un área restringida que no es la del proyecto que se abre, cuando `rutas` arma las rondas, entonces no
   pide su `decisiones.md`, y pide de los demás proyectos los mismos que `open.py` lee: lo que `open.py` dice de las
   decisiones de otros proyectos es igual sobre la copia que sobre la raíz.
3. El eval 28 llega al final (esencial). La apertura completa lista la raíz y su `base/` en el mismo mensaje que los
   otros listados. Dada la raíz de prueba del eval 28 y esos listados, `rutas` no propone ninguna ruta que la raíz no
   tenga; con el modelo, la apertura responde en 25 turnos o menos en tres corridas seguidas y pasan sus nueve
   comprobaciones (el eval, con la etiqueta `evals`).
4. Una raíz completa, igual. Dada una raíz donde todo lo que se pide existe y nada es restringido, `rutas` propone las
   mismas rutas, en las mismas rondas, que 2.3.5.
5. Si un eval que falla bloquea. `entregables/configuracion.md` (paso 5) y `tests/evals/README.md` dicen la regla
   (decisionbits-product/plugin#2026-12-09-6): los evals corren antes del sí, con la etiqueta; un eval que falla no
   bloquea por sí solo, sino solo si falla por lo que cambia la versión.

How, as P94_absolute_paths.py drives `rutas` (its sample root, its listings and its fake device_stage_files):
- 1: the sample with an area `futura` in guia.md without a folder, and `compras/fantasma` in its area's index without a
  folder. With the root, the project and its entregables/ listed: no round asks for `futura/area.md` nor any `_ARCHIVO`
  path of `futura`, the copy's state has it in «faltan», and `compras/fantasma/decisiones.md`, which no listing covers,
  is still asked for. With the root's listing truncated, `futura/area.md` is asked for, as today.
- 2: the sample with `ventas/precios` (`- `precios/` — restringido: …`) and an area `legal` whose row says «Restringida»,
  each with a decision «Afecta a: ventas/portal», as `ventas/campana`. No round asks for `ventas/precios/decisiones.md`
  nor `legal/contratos/decisiones.md`, and what `open.py` warns of other projects' decisions over the copy
  (`--sin-fechas --listado`) is what it warns over the root (`--directa`), with `ventas/campana`'s.
- 3: `tests/board/root` (the eval's `raiz: root`), opening `ventas/cuentas`, with the root, `base/`, the project and its
  entregables/ listed: every path of every round exists in the root. The skill `session` says, in its step 1, that
  `base/` is listed in the same message as the root.
- 4: the sample as it is, with the root, the project and its entregables/ listed: the rounds are those of the `mirror.py`
  of the commit before P122 (`git show bd1887e`, version 2.3.5).
- 5: `tests/evals/README.md` has one paragraph that says the evals run before the yes with the label, and that a
  failing one blocks only if it fails because of what the version changes (`entregables/configuracion.md` is in the
  folder, not in this repository: the session checks it there).
Usage, from the repository root: python3 -I tests/acceptance/P122_opening_asks_what_exists.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, re, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as A  # noqa: E402  (the sample root, the listings and the rounds)

BOARD_ROOT = A.REPO / "tests" / "board" / "root"
SESSION_SKILL = A.SESSION / "SKILL.md"
BEFORE = "bd1887e"   # P116 + P117 + P118 + P119 + P120 · 2.3.5 (#201): the mirror.py before P122
ROOT = "."


def state(copy):
    p = pathlib.Path(str(copy).rstrip("/") + ".estado.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def opening(files, folders, active=A.ACTIVE, truncate_root=False):
    root = A.write_root(files) if isinstance(files, dict) else files
    copy = A.new_copy()
    noted = A.note_listings(root, copy, folders)
    if truncate_root and ROOT in noted:
        f = noted[ROOT]
        d = json.loads(f.read_text(encoding="utf-8"))
        d["truncated"] = True
        f.write_text(json.dumps(d), encoding="utf-8")
        A.run(A.MIRROR, "listado", copy, ROOT, f)
    rounds, asked, p = A.relative_rounds(root, copy, active=active, project_listing=noted.get(active))
    return root, copy, noted, rounds, asked, p


def with_area(files, slug, access="Abierta"):
    files["guia.md"] = files["guia.md"].replace("| compras | Las compras | Ana Pérez | — | todos | Abierta |\n",
                                                "| compras | Las compras | Ana Pérez | — | todos | Abierta |\n"
                                                f"| {slug} | El área {slug} | Ana Pérez | — | todos | {access} |\n")
    return files


def affects_lines(out):
    """What open.py says of other projects' decisions: the WARNINGS lines «Le afecta…» or «…nombra este proyecto en
    «Afecta a»…» and the line «(also, N decisions of other projects…)»; None without a WARNINGS block."""
    m = re.search(r"^=== WARNINGS.*?(?=^=== |\Z)", out or "", re.M | re.S)
    if not m:
        return None
    return [l for l in m.group(0).splitlines() if l.startswith("- Le afecta") or "«Afecta a»" in l or l.startswith("(also,")]


def old_mirror():
    """The mirror.py of 2.3.5, beside the plugin's lib/ (it finds context_core there), in a temporary plugin folder."""
    try:
        text = subprocess.run(["git", "show", f"{BEFORE}:plugins/decisionbits-local/mirror.py"], cwd=str(A.REPO),
                              capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError) as e:
        raise flow.Montaje(f"git show {BEFORE}:plugins/decisionbits-local/mirror.py gave nothing: {e}")
    d = A.tmp("aceptacion-p122-old-") / "decisionbits-local"
    d.mkdir()
    (d / "lib").symlink_to(A.PLUGIN / "lib")
    (d / "mirror.py").write_text(text, encoding="utf-8")
    return d / "mirror.py"


def scenarios(rep):
    # 1
    p1 = []
    files = with_area(A.sample(compras_lines=["- `proveedores/` — los proveedores", "- `fantasma/` — sin carpeta aún"]), "futura")
    root, copy, _, rounds, asked, p = opening(files, [ROOT, "ventas/portal", "ventas/portal/entregables"])
    p1 += p
    if "futura/area.md" in asked:
        p1.append(f"with the root listed and no folder futura/, rutas still asks for futura/area.md: {rounds}")
    if any("futura" in r and "_ARCHIVO" in r for r in asked):
        p1.append(f"rutas looks for futura in _ARCHIVO, which the root's listing also denies: {rounds}")
    if "futura/area.md" not in state(copy).get("faltan", []):
        p1.append("futura/area.md is not noted as missing in the copy's state")
    if "compras/fantasma/decisiones.md" not in asked:
        p1.append("compras/fantasma/decisiones.md, which no listing covers, is no longer asked for")
    _, _, _, rounds, asked, p = opening(files, [ROOT, "ventas/portal", "ventas/portal/entregables"], truncate_root=True)
    p1 += p
    if "futura/area.md" not in asked:
        p1.append(f"with the root's listing truncated, futura/area.md is not asked for, as today: {rounds}")
    # added (review of 2.3.6): a listing that spells a folder with capitals or accents in another form does not deny it
    files2 = A.sample()
    root2 = A.write_root(files2)
    copy2 = A.new_copy()
    f = A.listing(root2, ".")
    d = json.loads(f.read_text(encoding="utf-8"))
    for e in d["entries"]:
        if e["name"] == "compras":
            e["name"] = "Compras"
    f.write_text(json.dumps(d), encoding="utf-8")
    A.run(A.MIRROR, "listado", copy2, ROOT, f)
    _, asked2, p = A.relative_rounds(root2, copy2)
    p1 += p
    if "compras/area.md" not in asked2:
        p1.append("(added) a root listing that names «Compras» makes rutas skip compras/area.md")
    # added: a newer listing that shows what was missing takes it out of «faltan», and it is asked for again
    files3 = with_area(A.sample(), "futura")
    root3, copy3, _, _, asked3, p = opening(files3, [ROOT])
    p1 += p
    (root3 / "futura").mkdir()
    (root3 / "futura/area.md").write_text(A.H + "# Futura\n\n## Proyectos\n", encoding="utf-8")
    A.run(A.MIRROR, "listado", copy3, ROOT, A.listing(root3, "."))
    if "futura/area.md" in state(copy3).get("faltan", []):
        p1.append("(added) a newer root listing with futura/ leaves futura/area.md in «faltan»")
    _, asked3b, p = A.relative_rounds(root3, copy3)
    p1 += p
    if "futura/area.md" not in asked3b:
        p1.append("(added) after a newer root listing with futura/, rutas does not ask for futura/area.md")
    rep.escenario("Lo que un listado completo niega no se pide (esencial)", p1)

    # 2
    p2 = []
    affects = "\n## 2026-11-21 · Cambia el portal\nDecidió: Ana Pérez\nPor qué: sí.\nAfecta a: ventas/portal\n"
    files = with_area(A.sample(ventas_lines=["- `portal/` — el portal", "- `campana/` — la campaña",
                                             "- `precios/` — restringido: los márgenes"]), "legal", "Restringida")
    files["legal/area.md"] = A.H + "# Legal\n\n## Estatus\n2026-11-20 · **En marcha.**\n\n## Proyectos\n- `contratos/` — los contratos\n"
    files.update(A.project("ventas/precios", "los precios", extra_decision=affects))
    files.update(A.project("legal/contratos", "los contratos", extra_decision=affects))
    files.update(A.project("ventas/campana", "la campaña", extra_decision=affects))
    root, copy, noted, rounds, asked, p = opening(files, [ROOT, "ventas/portal", "ventas/portal/entregables"])
    p2 += p
    for r in ("ventas/precios/decisiones.md", "legal/contratos/decisiones.md"):
        if r in asked:
            p2.append(f"rutas asks for {r}, which open.py does not read")
    if "ventas/campana/decisiones.md" not in asked:
        p2.append("rutas no longer asks for ventas/campana/decisiones.md, which open.py reads")
    rc, out_copy, err = A.run(A.OPEN, copy, A.ACTIVE, "--cuenta", A.ANA, "--sin-fechas", "--listado", noted[A.ACTIVE])
    rc2, out_root, err2 = A.run(A.OPEN, root, A.ACTIVE, "--cuenta", A.ANA, "--directa")
    if rc != 0 or rc2 != 0:
        p2.append(f"open.py exited with {rc} over the copy and {rc2} over the root: {(err + err2).strip()[-300:]}")
    else:
        a, b = affects_lines(out_copy), affects_lines(out_root)
        if a is None or a != b:
            p2.append(f"what open.py says of other projects' decisions over the copy is not what it says over the root:"
                      f"\ncopy: {a}\nroot: {b}")
        elif not any("ventas/campana" in l for l in a):
            p2.append(f"open.py does not warn of ventas/campana's decision that names the portal: {a}")
    rep.escenario("Lo restringido que la apertura no lee no se copia (esencial)", p2)

    # 3
    p3 = []
    if not (BOARD_ROOT / "guia.md").is_file():
        raise flow.Montaje(f"{BOARD_ROOT} has no guia.md")
    root, copy, _, rounds, asked, p = opening(BOARD_ROOT, [ROOT, "base", "ventas/cuentas", "ventas/cuentas/entregables"],
                                              active="ventas/cuentas")
    p3 += p
    absent = [r for r in asked if not (root / r).is_file()]
    if absent:
        p3.append(f"over the eval's root, rutas asks for {len(absent)} paths the root does not have: {absent}")
    skill = SESSION_SKILL.read_text(encoding="utf-8") if SESSION_SKILL.is_file() else ""
    step = re.search(r"^1\. \*\*The copy, by rounds\.\*\*(.*?)$", skill, re.M)
    if not step or "`base/`" not in step.group(1):
        p3.append("step 1 of the session skill («The copy, by rounds») does not say that `base/` is listed with the root")
    rep.escenario("El eval 28 llega al final (esencial)", p3)

    # 4
    p4 = []
    old = old_mirror()
    files = A.sample()
    _, _, _, rounds, _, p = opening(dict(files), [ROOT, "ventas/portal", "ventas/portal/entregables"])
    p4 += p
    saved, A.MIRROR = A.MIRROR, old
    try:
        _, _, _, before, _, p = opening(dict(files), [ROOT, "ventas/portal", "ventas/portal/entregables"])
    finally:
        A.MIRROR = saved
    p4 += [f"(2.3.5) {x}" for x in p]
    if rounds != before:
        p4.append(f"over a complete root, the rounds changed:\n2.3.5: {before}\nnow: {rounds}")
    rep.escenario("Una raíz completa, igual", p4)

    # 5
    readme = (A.REPO / "tests" / "evals" / "README.md")
    text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    ok = any(re.search(r"before the yes", x) and "label" in x and re.search(r"blocks? only if", x)
             and "what the version changes" in x for x in re.split(r"\n\s*\n", text))
    rep.escenario("Si un eval que falla bloquea", [] if ok else [
        "no paragraph of tests/evals/README.md says that the evals run before the yes with the label and that a failing "
        "one blocks only if it fails because of what the version changes"])


if __name__ == "__main__":
    flow.principal("P122", scenarios)
