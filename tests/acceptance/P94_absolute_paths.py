#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

1. Absolute paths (esencial). Given a copy and the root's path on the computer, when `mirror.py rutas` runs with
   `--origen "<root path>"`, then it prints the paths to stage as one JSON list of absolute paths that
   `device_stage_files` takes as they are, at most 50 per list, or COMPLETE; without `--origen` it prints one relative
   path per line, as today.

How: a small root written here (two areas, the active project `ventas/portal` and 55 more projects in `compras`, so
that one round asks for more than 50 paths) and an empty copy. Round by round, over the same state of the copy, `rutas`
runs without and with `--origen "/Users/ana/…/Mi unidad/Muestra"`: without it, relative lines as today; with it, one
line per list of at most 50, each a JSON list, whose paths are the same ones as `<origen>/<relative>`; with nothing left,
exactly COMPLETE. What exists is copied, what does not is noted with `mirror.py falta`.
This file also keeps the helpers of P94's other files (the sample root, running a script, the copy's rounds).

Usage, from the repository root: python3 -I tests/acceptance/P94_absolute_paths.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, math, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402  (only Informe, Montaje and principal)

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESSION = PLUGIN / "skills" / "session"
MIRROR, OPEN, CLOSE, MAINTENANCE = PLUGIN / "mirror.py", SESSION / "open.py", SESSION / "close.py", SESSION / "maintenance.py"
ANA = "ana@muestra.mx"
H = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
ACTIVE = "ventas/portal"
ORIGIN = "/Users/ana/Library/CloudStorage/GoogleDrive-ana@muestra.mx/Mi unidad/Muestra"


# ---------- the sample root ----------
def project(path, title, extra_decision=""):
    return {f"{path}/proyecto.md": H + f"# {title}\n\n## Estatus\n2026-11-20 · **En marcha.**\n\n## Objetivo\nHacer {title}.\n\n"
                                   "## Quién participa\nResponsable: Ana Pérez\n",
            f"{path}/decisiones.md": f"# Decisiones\n\n## 2026-11-20 · Se hace {title}\nDecidió: Ana Pérez\nPor qué: sí.\n"
                                     + extra_decision,
            f"{path}/sesiones.md": f"# Sesiones\n\n## 2026-11-20\nTema: inicio\nSesión de: Ana Pérez\n"}


def sample(ventas_lines=None, compras_lines=None, more=0):
    """{relative path: text}. ventas_lines / compras_lines: the lines of each area's «Proyectos» block (without the
    projects' folders, which the caller adds); more: how many extra live projects compras has (p01, p02…)."""
    ventas_lines = ventas_lines if ventas_lines is not None else ["- `portal/` — el portal", "- `campana/` — la campaña"]
    compras_lines = (compras_lines if compras_lines is not None else ["- `proveedores/` — los proveedores"]) + \
        [f"- `p{i:02d}/` — el proyecto {i}" for i in range(1, more + 1)]
    files = {
        "guia.md": H + "# Muestra\n\n## Áreas\n| Área | Qué lleva | Responsable | Colabora | Quién lee | Acceso |\n"
                   "|---|---|---|---|---|---|\n| ventas | Las ventas | Ana Pérez | — | todos | Abierta |\n"
                   "| compras | Las compras | Ana Pérez | — | todos | Abierta |\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n\nZona horaria: America/Mexico_City\n",
        "metodo.md": "# Método de trabajo · versión 2.0.0\n",
        "base/contexto.md": H + "# Contexto\n",
        "ventas/area.md": H + "# Ventas\n\n## Estatus\n2026-11-20 · **En marcha.**\n\n## Proyectos\n" + "\n".join(ventas_lines) + "\n",
        "compras/area.md": H + "# Compras\n\n## Estatus\n2026-11-20 · **En marcha.**\n\n## Proyectos\n" + "\n".join(compras_lines) + "\n",
        "ventas/portal/entregables/plan.md": H + "# Plan\n",
    }
    files.update(project("ventas/portal", "el portal"))
    files.update(project("ventas/campana", "la campaña"))
    files.update(project("compras/proveedores", "los proveedores"))
    for i in range(1, more + 1):
        files.update(project(f"compras/p{i:02d}", f"el proyecto {i}"))
    return files


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
    atexit.register(shutil.rmtree, d, True)
    return d


def write_root(files):
    root = tmp("aceptacion-p94-") / "raiz"
    root.mkdir()
    for k, v in files.items():
        (root / k).parent.mkdir(parents=True, exist_ok=True)
        (root / k).write_text(v, encoding="utf-8")
    return root


def new_copy():
    c = tmp("aceptacion-p94-c-") / "raiz"
    c.mkdir()
    return c


def run(*a):
    """A plugin script with «python3 -I», from the repository root: (exit code, stdout and stderr together)."""
    for x in a[:1]:
        if not pathlib.Path(x).is_file():
            raise flow.Montaje(f"{x} is not there")
    try:
        r = subprocess.run([sys.executable, "-I", *map(str, a)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=180)
    except subprocess.TimeoutExpired:
        return None, "took more than 180 seconds", ""
    return r.returncode, r.stdout, r.stderr


def rutas(copy, active=ACTIVE, origin=None, listing=None):
    a = [MIRROR, "rutas", copy] + ([active] if active else [])
    if listing:
        a += ["--listado", listing]
    if origin is not None:
        a += ["--origen", origin]
    return run(*a)


def lines(out):
    return [l.strip() for l in (out or "").splitlines() if l.strip()]


def listing(root, folder):
    """A device_list_dir of root/folder, not recursive, as JSON in a file."""
    base, entries = root / folder, []
    for p in sorted(base.iterdir()):
        e = {"name": p.name, "type": "dir" if p.is_dir() else "file"}
        if p.is_file():
            e.update(size=p.stat().st_size, mtimeMs=int(p.stat().st_mtime * 1000))
        entries.append(e)
    f = tmp("aceptacion-p94-l-") / "listado.json"
    f.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return f


def note_listings(root, copy, folders):
    """The listings the session notes before its rounds (P87): the project and its entregables/, one level deep."""
    out = {}
    for folder in folders:
        if not (root / folder).is_dir():
            continue
        f = listing(root, folder)
        rc, o, e = run(MIRROR, "listado", copy, folder, f)
        if rc != 0:
            raise flow.Montaje(f"mirror.py listado {folder} exited with {rc}: {(o + e).strip()[:200]}")
        out[folder] = f
    return out


def bring(root, copy, rels):
    """What device_stage_files does: what exists is copied; what does not is noted with «mirror.py falta» (relative)."""
    for r in rels:
        if (root / r).is_file():
            (copy / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(root / r, copy / r)
        else:
            run(MIRROR, "falta", copy, r)


def relative_rounds(root, copy, active=ACTIVE, project_listing=None, limit=8):
    """The session's rounds without --origen, as before 2.2.3: (rounds, every path asked, problems)."""
    rounds, asked, problems = [], [], []
    for _ in range(limit):
        rc, out, err = rutas(copy, active, listing=project_listing)
        if rc != 0:
            problems.append(f"mirror.py rutas exited with {rc}: {(out + err).strip()[:200]}")
            break
        ls = lines(out)
        if ls == ["COMPLETE"]:
            break
        rounds.append(ls)
        asked += ls
        bring(root, copy, ls)
    else:
        problems.append(f"mirror.py rutas did not say COMPLETE in {limit} rounds; it kept asking {rounds[-1][:6]}")
    return rounds, asked, problems


def json_lists(out):
    """Each non-empty line of a «rutas --origen» output read as a JSON list of strings: (lists, the first line that is not one)."""
    got = []
    for l in lines(out):
        try:
            v = json.loads(l)
        except ValueError:
            return got, l
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            return got, l
        got.append(v)
    return got, None


def absolute(origin, rel, sep="/"):
    return origin.rstrip(sep) + sep + rel.replace("/", sep)


def compare_round(origin, sep, rel, out_abs, rc_abs, err_abs, where):
    """The problems of one round asked with --origen against the same round asked without it."""
    p = []
    if rc_abs != 0:
        return [f"{where}: «rutas --origen» exited with {rc_abs}: {(out_abs + err_abs).strip()[:200]}"]
    lists, bad = json_lists(out_abs)
    if bad is not None:
        return [f"{where}: with --origen a line is not a JSON list of paths: «{bad[:160]}»"]
    expected = [absolute(origin, r, sep) for r in rel]
    flat = [x for l in lists for x in l]
    if sorted(flat) != sorted(expected):
        missing = [x for x in expected if x not in flat][:3]
        extra = [x for x in flat if x not in expected][:3]
        p.append(f"{where}: the absolute paths are not «<origen>{sep}<relative>» of the round without --origen "
                 f"(missing {missing}, extra {extra})")
    if any(len(l) > 50 for l in lists):
        p.append(f"{where}: a list carries {max(len(l) for l in lists)} paths, more than 50")
    if any(len(l) == 0 for l in lists):
        p.append(f"{where}: an empty list")
    if len(lists) != math.ceil(len(expected) / 50):
        p.append(f"{where}: {len(expected)} paths came in {len(lists)} lists, not in {math.ceil(len(expected) / 50)}")
    for x in flat:
        if sep == "/" and ("\\" in x or "/../" in x or "/./" in x or not x.startswith("/")):
            p.append(f"{where}: «{x}» is not an absolute path device_stage_files takes as it is")
            break
        if sep == "\\" and ("/" in x or "\\..\\" in x or not re.match(r"^[A-Za-z]:\\", x)):
            p.append(f"{where}: «{x}» is not a Windows path with «\\» after the root")
            break
    return p


def both_ways(root, origin, sep="/", active=ACTIVE, limit=8, need_over_50=False):
    """Round by round over the same copy: without and with --origen. Returns the problems."""
    copy, p, over_50 = new_copy(), [], False
    for i in range(1, limit + 1):
        where = f"round {i}"
        rc_rel, out_rel, err_rel = rutas(copy, active)
        rc_abs, out_abs, err_abs = rutas(copy, active, origin=origin)
        if rc_rel != 0:
            raise flow.Montaje(f"mirror.py rutas without --origen exited with {rc_rel}: {(out_rel + err_rel).strip()[:200]}")
        rel = lines(out_rel)
        if any(l.startswith("[") or origin in l for l in rel):
            p.append(f"{where}: without --origen the output is not one relative path per line: «{rel[0][:160]}»")
        if rel == ["COMPLETE"]:
            if rc_abs != 0 or lines(out_abs) != ["COMPLETE"]:
                p.append(f"{where}: with the copy complete, «rutas --origen» does not print exactly COMPLETE: "
                         f"«{(out_abs + err_abs).strip()[:160]}»")
            break
        over_50 = over_50 or len(rel) > 50
        p += compare_round(origin, sep, rel, out_abs, rc_abs, err_abs, where)
        bring(root, copy, rel)
    else:
        p.append(f"rutas did not say COMPLETE in {limit} rounds")
    if need_over_50 and not over_50:
        raise flow.Montaje("no round asked for more than 50 paths: the sample does not test the cap")
    return p


def scenarios(rep):
    root = write_root(sample(more=55))
    rep.escenario("Absolute paths (esencial)", both_ways(root, ORIGIN, need_over_50=True))


if __name__ == "__main__":
    flow.principal("P94", scenarios)
