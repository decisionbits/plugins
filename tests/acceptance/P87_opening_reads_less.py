#!/usr/bin/env python3
"""P87 · The opening without what it does not read (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, in
decisionbits-product/plugin/taller/escenarios-F15-P87-P89.md; decision decisionbits-product/plugin#2026-12-05-5).

- S1 · The repository waits for code. Given a project with «Repositorios:» and the account in «Construye», When it is
  opened, Then RESPONSE neither asks to connect the repositories nor to check the kit in the clone.
- S2 · The kit is not checked at opening. Given a development project whose «Desarrollo» names files of the kit, When
  it is opened, Then `mirror.py rutas` asks for none of the kit's files outside `entregables/` and WARNINGS carries no
  «Desarrollo: …» line about whether a file exists (what the section itself lacks is still said, P29); `follow_up.py` still stops when a kit file is in the folder and not in the copy.
- S3 · An archived area costs nothing. Given an area whose row in guia.md says it is archived, When rutas runs, Then no
  path of that area is asked for, in its place or in _ARCHIVO/.
- S4 · A closed project costs nothing more. Given a project in <area>/_ARCHIVO/, When another project is opened, Then
  its decisiones.md is asked for at most once in its place, never in _ARCHIVO/ (wording changed with Juanjo
  Jiménez-Alfaro's yes of 2026-12-06: knowing it is closed before asking would need a new mark in area.md).
- S5 · Other projects' archives are not read. Given other projects with decisiones-2026.md, When rutas runs, Then only
  their live decisiones.md is asked for; the active project still brings its archives.
- S6 · One round after the minimal opening. Given a copy with guia.md, metodo.md and the area.md files, When rutas runs
  with the project's listings, Then one round lists everything left and the next says COMPLETE. On an empty copy, the
  session stages the minimal opening's files first, then one round (wording changed with his yes of 2026-12-06).
- S7 · The project listed one level deep. Given the opening, Then session/SKILL.md asks for a non-recursive listing of
  the project and one of entregables/, and the deliverables' headers come from that listing.
- S8 · What stays. Given a live project of another area that names this one in «Afecta a:», Then the warning comes out.

Usage, from the repository root: python3 -I tests/acceptance/P87_opening_reads_less.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
OPEN, MIRROR = PLUGIN / "skills" / "session" / "open.py", PLUGIN / "mirror.py"
FOLLOW_UP = PLUGIN / "skills" / "development" / "follow_up.py"
SKILL = PLUGIN / "skills" / "session" / "SKILL.md"
ANA = "ana@muestra.mx"
H = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"

ROOT = {
    "guia.md": H + "# Muestra\n\n## Áreas\n| Área | Qué lleva | Responsable | Colabora | Quién lee | Acceso |\n|---|---|---|---|---|---|\n"
               "| ventas | Las ventas | Ana Pérez | — | todos | Abierta |\n| compras | Las compras | Ana Pérez | — | todos | Abierta |\n"
               "| viejo | Archivada el 2026-10-15. Lo de antes | Ana Pérez | — | todos | Abierta |\n\n"
               "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n\nZona horaria: America/Mexico_City\n",
    "metodo.md": "# Método de trabajo · versión 2.0.0\n",
    "base/contexto.md": H + "# Contexto\n",
    "ventas/area.md": H + "# Ventas\n\n## Proyectos\n- `portal/` — el portal\n- `campana/` — la campaña\n",
    "ventas/portal/proyecto.md": H + "# Portal\n\n## Objetivo\nPedidos en línea.\n\n## Quién participa\nAna Pérez\n\n"
        "## Desarrollo\nRepositorios: muestra/portal\nConfiguración de plataforma: ventas/portal/entregables/configuracion.md\n"
        "Configuración de repositorios: ventas/portal/entregables/configuracion.md\nDiseño: ventas/portal/entregables/diseno.md\n"
        "Prototipos: ventas/portal/taller/prototipo.html\nPlan: ventas/portal/entregables/plan.md\n"
        "Seguimiento: ventas/portal/entregables/seguimiento.md\nPaso a Prod: release de GitHub\nAcepta: Ana Pérez (ana@muestra.mx)\n"
        "Audita: Ana Pérez (ana@muestra.mx)\nConstruye: Ana Pérez (ana@muestra.mx)\nAdministra: Ana Pérez (ana@muestra.mx)\n",
    "ventas/portal/decisiones.md": "# Decisiones\nArchivado: decisiones-2026.md\n\n## 2026-11-20 · Uno\nDecidió: Ana Pérez\nPor qué: sí.\n",
    "ventas/portal/decisiones-2026.md": "# Decisiones\n\n## 2026-01-20 · Viejo\nDecidió: Ana Pérez\nPor qué: sí.\n",
    "ventas/portal/sesiones.md": "# Sesiones\n\n## 2026-11-20\nTema: inicio\nSesión de: Ana Pérez\n",
    "ventas/portal/entregables/configuracion.md": H + "# Configuración\n",
    "ventas/portal/entregables/diseno.md": H + "# Diseño\n",
    "ventas/portal/entregables/plan.md": H + "# Plan\n",
    "ventas/portal/entregables/seguimiento.md": H + "# Seguimiento\n",
    "ventas/portal/entregables/nota-suelta.md": H + "# Nota\n",
    "ventas/portal/taller/prototipo.html": "<html></html>\n",
    "ventas/campana/proyecto.md": H + "# Campaña\n\n## Objetivo\nVender.\n",
    "ventas/campana/decisiones.md": "# Decisiones\n",
    "ventas/campana/sesiones.md": "# Sesiones\n",
    "compras/area.md": H + "# Compras\n\n## Proyectos\n- `proveedores/` — los proveedores\n- `licitacion/` — la licitación, cerrada\n",
    "compras/proveedores/proyecto.md": H + "# Proveedores\n",
    "compras/proveedores/decisiones.md": "# Decisiones\nArchivado: decisiones-2026.md\n\n## 2026-11-21 · El portal lista proveedores\n"
        "Decidió: Ana Pérez\nPor qué: sí.\nAfecta a: ventas/portal\n",
    "compras/proveedores/decisiones-2026.md": "# Decisiones\n\n## 2026-02-01 · Viejo\nDecidió: Ana Pérez\nPor qué: sí.\n",
    "compras/proveedores/sesiones.md": "# Sesiones\n",
    "compras/_ARCHIVO/licitacion/proyecto.md": H + "# Licitación\n\n## Estatus\n2026-10-01 · **Proyecto terminado el 2026-10-01.**\n",
    "compras/_ARCHIVO/licitacion/decisiones.md": "# Decisiones\n\n## 2026-10-01 · Cierra\nDecidió: Ana Pérez\nPor qué: sí.\nAfecta a: ventas/portal\n",
    "_ARCHIVO/viejo/area.md": H + "# Viejo\n\n## Proyectos\n- `antiguo/` — lo antiguo\n",
    "_ARCHIVO/viejo/antiguo/decisiones.md": "# Decisiones\n",
}
KIT_OUTSIDE = ["ventas/portal/taller/prototipo.html"]


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
    atexit.register(shutil.rmtree, d, True)
    return d


def write_root():
    root = tmp("aceptacion-p87-") / "raiz"
    for k, v in ROOT.items():
        (root / k).parent.mkdir(parents=True, exist_ok=True)
        (root / k).write_text(v, encoding="utf-8")
    return root


def run(*a):
    r = subprocess.run([sys.executable, "-I", *map(str, a)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    return r.returncode, r.stdout


def listing(root, folder, recursive):
    """A device_list_dir of root/folder, as JSON in a file: names relative to the folder."""
    base, entries = root / folder, []
    for p in sorted(base.rglob("*") if recursive else base.iterdir()):
        rel = p.relative_to(base).as_posix()
        e = {"name": rel, "type": "dir" if p.is_dir() else "file"}
        if p.is_file():
            e.update(size=p.stat().st_size, mtimeMs=int(p.stat().st_mtime * 1000))
        if recursive and "/" in rel:
            e["depth"] = rel.count("/")
        entries.append(e)
    f = tmp("aceptacion-p87-l-") / "listado.json"
    f.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return f


def copy_flow(root, seed=()):
    """The session's rounds on a copy: the project and entregables/ listed one level deep and noted; each round, what
    exists is copied, what does not is noted with «mirror.py falta» and the stage call repeated without it (review of
    2.1.0: nothing is taken as missing for not arriving). Returns (rounds, every path asked, problems)."""
    if not MIRROR.is_file():
        raise flow.Montaje(f"mirror.py is not at {MIRROR}")
    copy, problems, asked, rounds = tmp("aceptacion-p87-c-") / "raiz", [], [], []
    copy.mkdir(parents=True)
    for k in seed:
        (copy / k).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / k, copy / k)
    project_listing = listing(root, "ventas/portal", False)
    for folder, f in (("ventas/portal", project_listing), ("ventas/portal/entregables", listing(root, "ventas/portal/entregables", False))):
        rc, out = run(MIRROR, "listado", copy, folder, f)
        if rc != 0:
            raise flow.Montaje(f"mirror.py listado {folder} exited with {rc}: {out.strip()[:200]}")
    for _ in range(8):
        rc, out = run(MIRROR, "rutas", copy, "ventas/portal", "--listado", project_listing)
        if rc != 0:
            problems.append(f"mirror.py rutas exited with {rc}: {out.strip()[:200]}")
            break
        paths = [l.strip() for l in out.splitlines() if l.strip()]
        if paths == ["COMPLETE"]:
            break
        rounds.append(paths)
        asked += paths
        for r in paths:
            if (root / r).is_file():
                (copy / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(root / r, copy / r)
            else:
                run(MIRROR, "falta", copy, r)
    else:
        problems.append(f"mirror.py rutas did not say COMPLETE in eight rounds; it kept asking {rounds[-1][:6]}")
    return copy, rounds, asked, problems, project_listing


def response(output):
    out, inside = [], False
    for l in output.splitlines():
        if l.startswith("=== "):
            inside = l.startswith("=== RESPONSE")
            continue
        if inside:
            out.append(l)
    return "\n".join(out)


def warnings(output):
    out, inside = [], False
    for l in output.splitlines():
        if l.startswith("=== "):
            inside = l.startswith("=== WARNINGS")
            continue
        if inside and l.strip():
            out.append(l.strip())
    return out


def scenarios(rep):
    root = write_root()
    if not OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {OPEN}")

    # S1 · the repository waits for code
    p = []
    rc, out = run(OPEN, root, "ventas/portal", "--cuenta", ANA)
    if rc != 0:
        p.append(f"open.py exited with {rc}: {out.strip()[-300:]}")
    else:
        resp = response(out).lower()
        for f in ("connect each repository", "before working, connect", "check in the clone", "muestra/portal"):
            if f in resp:
                p.append(f"RESPONSE still says «{f}»")
    rep.escenario("S1 · The repository waits for code", p)

    copy, rounds, asked, problems, project_listing = copy_flow(root)

    # S2 · the kit is not checked at opening
    p = list(problems)
    for k in KIT_OUTSIDE:
        if k in asked:
            p.append(f"rutas asks for the kit's {k}")
    rc, out = run(OPEN, copy, "ventas/portal", "--cuenta", ANA, "--sin-fechas", "--listado", project_listing)
    if rc != 0:
        p.append(f"open.py on the copy exited with {rc}: {out.strip()[-300:]}")
    else:
        for w in warnings(out):
            if "Desarrollo:" in w and ("no existe" in w or "no se pudo comprobar" in w):
                p.append(f"WARNINGS carries «{w[:160]}»")
    if not FOLLOW_UP.is_file():
        p.append(f"follow_up.py is not at {FOLLOW_UP}")
    else:
        src = FOLLOW_UP.read_text(encoding="utf-8")
        if "not in the copy" not in src and "no está en la copia" not in src:
            p.append("follow_up.py no longer says it stops when a kit file is in the folder and not in the copy")
        # review of 2.1.0: on the copy as the opening leaves it (the project listed one level deep), «carpetas» names the
        # project's taller/ for the follow-up to list, and follow_up.py stops for what no listing covers
        rc, out = run(MIRROR, "carpetas", copy, "ventas/portal")
        if "ventas/portal/taller" not in out.split():
            p.append(f"mirror.py carpetas does not name ventas/portal/taller: {out.strip()[:200]}")
        if "no listing covers" not in src:
            p.append("follow_up.py does not stop for a path no listing covers")
    rep.escenario("S2 · The kit is not checked at opening", p)

    # S3 · an archived area costs nothing
    p = list(problems)
    for r in asked:
        if r.startswith("viejo/") or r.startswith("_ARCHIVO/viejo/"):
            p.append(f"rutas asks for {r}, of the archived area")
    rep.escenario("S3 · An archived area costs nothing", p)

    # S4 · a closed project costs nothing more
    p = list(problems)
    for r in asked:
        if r.startswith("compras/_ARCHIVO/licitacion/"):
            p.append(f"rutas asks for {r}, the closed project in _ARCHIVO")
    if asked.count("compras/licitacion/decisiones.md") > 1:
        p.append("rutas asks for compras/licitacion/decisiones.md more than once")
    rep.escenario("S4 · A closed project costs nothing more", p)

    # S5 · other projects' archives are not read; the active one's are
    p = list(problems)
    if "compras/proveedores/decisiones-2026.md" in asked:
        p.append("rutas asks for compras/proveedores/decisiones-2026.md, another project's archive")
    if "compras/proveedores/decisiones.md" not in asked:
        p.append("rutas does not ask for compras/proveedores/decisiones.md, a live project's record")
    if "ventas/portal/decisiones-2026.md" not in asked:
        p.append("rutas does not ask for ventas/portal/decisiones-2026.md, the active project's archive")
    rep.escenario("S5 · Other projects' archives are not read", p)

    # S6 · one round after the minimal opening
    seed = ["guia.md", "metodo.md", "ventas/area.md", "compras/area.md"]
    _, rounds6, asked6, problems6, _ = copy_flow(root, seed=seed)
    p = list(problems6)
    if len(rounds6) != 1:
        p.append(f"after the minimal opening rutas took {len(rounds6)} rounds, not 1: {json.dumps(rounds6)[:300]}")
    for need in ("base/contexto.md", "ventas/portal/proyecto.md", "ventas/portal/decisiones.md", "ventas/portal/sesiones.md",
                 "ventas/portal/decisiones-2026.md", "ventas/portal/entregables/nota-suelta.md", "compras/proveedores/decisiones.md"):
        if need not in asked6:
            p.append(f"rutas never asks for {need}")
    skill = (PLUGIN / "skills" / "session" / "SKILL.md").read_text(encoding="utf-8")
    if not re.search(r"no `guia\.md` yet.*?steps 2 and 3 of `minimal\.md` go first", skill, re.S):
        p.append("session/SKILL.md does not say that an empty copy stages the minimal opening's files first")
    rep.escenario("S6 · One round after the minimal opening", p)

    # S7 · the project listed one level deep; the deliverables' headers from that listing
    p = []
    text = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    step1 = re.search(r"\n1\. \*\*The copy, by rounds\.\*\*(.*?)\n2\. ", text, re.S)
    s1 = step1.group(1) if step1 else text
    if not step1:
        p.append("session/SKILL.md has no step «1. **The copy, by rounds.**»")
    if re.search(r"device_list_dir` recursive of the project", s1):
        p.append("session/SKILL.md still asks for a recursive listing of the project's folder")
    if "not recursive" not in s1 or "entregables/" not in s1:
        p.append("session/SKILL.md does not ask for a non-recursive listing of the project and one of entregables/")
    rc, out = run(OPEN, copy, "ventas/portal", "--cuenta", ANA, "--sin-fechas", "--listado", project_listing)
    if rc == 0 and "nota-suelta.md" not in out:
        p.append("DELIVERABLES does not carry entregables/nota-suelta.md, which the listing of entregables/ names")
    rep.escenario("S7 · The project listed one level deep", p)

    # S8 · what stays: a live project's «Afecta a:»
    p = []
    if rc == 0:
        if not any("proveedores" in w for w in warnings(out)):
            p.append("WARNINGS does not carry compras/proveedores's decision that names ventas/portal")
    else:
        p.append(f"open.py on the copy exited with {rc}")
    rep.escenario("S8 · What stays", p)


if __name__ == "__main__":
    flow.principal("P87", scenarios)
