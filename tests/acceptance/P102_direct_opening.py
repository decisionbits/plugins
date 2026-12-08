#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

1. (esencial) The opening is never skipped. In a session without `device_list_dir`, `device_stage_files` and
   `device_commit_files` whose own shell reaches the root (Remote Control or Claude Code on the computer), the minimal
   and the full opening run the installed plugin's `open.py` directly over the root, with the same box, warnings and
   sections as from a copy. Nothing is staged and nothing is downloaded.

How: tests/common.py's sample root (`raiz_125`) with its metodo.md up to date, copied twice: `open.py <root>
ventas/cuentas --directa` over one and the copy path (`--sin-fechas`) over the other, with the same `--cuenta` and
`--plugin`. Both copies are made so the copy path is not blind to anything the direct one sees (no «Claude outputs», no
taller note nobody cites, every path a basado_en names in its place, every file dated before the last session), so «the
same» is exact: the same `=== ` headings
(RESPONSE, WARNINGS, GUIDE, PROJECT, RECORDS, DECISIONS, SESSIONS, DELIVERABLES, INVENTORY among them), the same box
line «| Decisionbits · Organización de prueba · v… |» and the same WARNINGS lines; and `--minima --directa` against
`--minima --sin-fechas`, the same headings and box. Exit 0; no RESPONSE names device_list_dir, device_stage_files,
device_commit_files or mirror.py; the root is byte-identical after them (the opening only reads). With the root's
metodo.md behind the plugin's (ROOT BEHIND), the RESPONSE of both openings tells to copy the installed plugin's metodo.md
over the root's directly, with a `cp` carrying both absolute paths. The text: session/SKILL.md and session/minimal.md
say that a session without those three tools whose shell reaches the root runs open.py directly over the root, with
`--directa`, staging and downloading nothing.

This file also keeps the helpers of P102's other files (the sample root, running open.py, close.py and start.sh, the
headings and blocks).
Usage, from the repository root: python3 -I tests/acceptance/P102_direct_opening.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
START = PLUGIN / "hooks" / "start.sh"
SESSION = PLUGIN / "skills" / "session"
OPEN, CLOSE = SESSION / "open.py", SESSION / "close.py"
ANA = "ana@ejemplo.test"
PROJECT = "ventas/cuentas"
DEVICE = re.compile(r"device_list_dir|device_stage_files|device_commit_files|mirror\.py")
# what the copy path says of what it could not check (open.py, close.py and mirror.py of 2.2.6): never with --directa
UNCHECKED = [r"not checked", r"could not be checked", r"sin comprobar", r"no listing covers",
             r"its time is not known", r"they are not counted", r"do not come whole in the copy"]
SECTIONS = ["RESPONSE", "WARNINGS", "GUIDE", "PROJECT", "RECORDS", "DECISIONS", "SESSIONS", "DELIVERABLES", "INVENTORY"]
_PRISTINE = []


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix)).resolve()
    atexit.register(shutil.rmtree, d, True)
    return d


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except OSError as ex:
        raise flow.Montaje(f"{p} cannot be read: {ex}")


def plugin_line():
    """The first line of the installed plugin's metodo.md, as the notice's METHOD line gives it for --plugin."""
    line = read(PLUGIN / "metodo.md").split("\n", 1)[0].strip()
    if not line.startswith("# Método de trabajo"):
        raise flow.Montaje(f"the plugin's metodo.md does not start with its method line: {line[:80]}")
    return line


def este_plugin():
    m = re.search(r'^ESTE_PLUGIN\s*=\s*"(\d+(?:\.\d+)*)"', read(OPEN), re.M)
    if not m:
        raise flow.Montaje("open.py carries no ESTE_PLUGIN")
    return m.group(1)


def _pristine():
    """tests/common.py's raiz_125, built once per process and prepared for an exact comparison with the copy path."""
    if _PRISTINE:
        return _PRISTINE[0]
    sys.path.insert(0, str(REPO / "tests"))
    try:
        import common
        r, _ = common.raiz_125(ANA, "Ana Prueba")
    except Exception as ex:
        raise flow.Montaje(f"tests/common.py could not build its sample root: {type(ex).__name__}: {ex}")
    finally:
        sys.path.pop(0)
    atexit.register(shutil.rmtree, r.parent, True)
    if not (r / "guia.md").is_file() or not (r / PROJECT / "proyecto.md").is_file():
        raise flow.Montaje(f"the sample root has no guia.md or no {PROJECT}/proyecto.md")
    # what the copy path cannot see is left out, so that «the same as from a copy» can be exact
    shutil.rmtree(r / "Claude outputs", ignore_errors=True)
    for n in ("taller/estado-anterior.md", "taller/borradores/nota-sub.md"):   # the notes nothing cites
        try:
            (r / PROJECT / n).unlink()
        except OSError:
            pass
    # every path a deliverable's basado_en names exists (kit-cuentas.md names this one): what is missing is P102's
    # scenario 3, with a deliverable of its own
    src = r / PROJECT / "fuentes" / "notas-cliente.md"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text("---\nestado: vigente\nactualizado: 2026-09-01\n---\n\n# Notas del cliente\n\nCuerpo.\n", encoding="utf-8")
    m = r / "metodo.md"
    rest = read(m).split("\n", 1)
    m.write_text(plugin_line() + "\n" + (rest[1] if len(rest) > 1 else ""), encoding="utf-8")
    _PRISTINE.append(r)
    return r


def sample_root(behind=False, minimum=None, prefix="aceptacion-p102-"):
    """A fresh copy of the sample root, its absolute path. behind: its metodo.md's first line is an older version
    (ROOT BEHIND). minimum: the section «Versión mínima del plugin» of guia.md with that version. Every file is dated
    2026-09-01, before the project's last session (2026-10-01): no date-based warning tells the two paths apart."""
    root = tmp(prefix) / "raiz"
    shutil.copytree(_pristine(), root)
    if behind:
        m = root / "metodo.md"
        rest = read(m).split("\n", 1)
        m.write_text("# Método de trabajo · versión 2.0.0 · huella 0000000 · generado desde el plugin Decisionbits Local, "
                     "no se edita a mano\n" + (rest[1] if len(rest) > 1 else ""), encoding="utf-8")
    if minimum:
        g = root / "guia.md"
        g.write_text(read(g).rstrip("\n") + f"\n\n## Versión mínima del plugin\n{minimum}\n", encoding="utf-8")
    old = time.mktime((2026, 9, 1, 12, 0, 0, 0, 0, -1))
    for f in [root] + list(root.rglob("*")):
        os.utime(f, (old, old))
    return root


def snapshot(root):
    """Each file of the root with its content's hash: to see that something wrote nothing."""
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def run_open(root, *args):
    """open.py with «python3 -I», from the installed plugin: (exit code, stdout, and stderr if it failed)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {OPEN}")
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), *map(str, args)], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        out += r.stderr.decode("utf-8", errors="replace")
    return r.returncode, out


def run_close(root, project, changes, *args):
    """close.py with «python3 -I», with a cambios.json written outside the root: (exit code, stdout+stderr, last JSON)."""
    if not CLOSE.is_file():
        raise flow.Montaje(f"close.py is not at {CLOSE}")
    f = tmp("aceptacion-p102-cambios-") / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CLOSE), str(root), project, str(f), *map(str, args)], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    out = r.stdout.decode("utf-8", errors="replace") + r.stderr.decode("utf-8", errors="replace")
    data = {}
    for line in reversed(r.stdout.decode("utf-8", errors="replace").strip().splitlines()):
        try:
            data = json.loads(line)
            break
        except ValueError:
            continue
    return r.returncode, out, data if isinstance(data, dict) else {}


def notice(home, cwd):
    """What start.sh injects, run as P89 runs it but from cwd, with CLAUDE_PROJECT_DIR set to it: the notice's text
    (additionalContext), or the raw output if it is not its JSON, and the exit code."""
    if not START.is_file():
        raise flow.Montaje(f"start.sh is not at {START}")
    env = dict(os.environ, HOME=str(home), CLAUDE_PLUGIN_ROOT=str(PLUGIN), CLAUDE_PROJECT_DIR=str(cwd))
    r = subprocess.run(["bash", str(START)], cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace", timeout=60)
    try:
        return r.returncode, json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    except (ValueError, KeyError, TypeError):
        return r.returncode, r.stdout


def home_with_root():
    """A HOME whose mnt/ holds a root, as P89 builds it."""
    home = tmp("aceptacion-p102-home-")
    (home / "mnt" / "Raiz").mkdir(parents=True)
    for n in ("guia.md", "metodo.md"):
        (home / "mnt" / "Raiz" / n).write_text("# x\n", encoding="utf-8")
    return home


def near(text, *patterns, span=600):
    """Whether every pattern appears within «span» characters of one of the first one's matches (P89's)."""
    for m in re.finditer(patterns[0], text, re.I | re.S):
        w = text[max(0, m.start() - span): m.end() + span]
        if all(re.search(p, w, re.I | re.S) for p in patterns[1:]):
            return True
    return False


def headings(out):
    """The «=== » headings, without what goes in parentheses after the name."""
    return [re.sub(r"\s*\(.*$", "", l[4:]).strip() for l in out.splitlines() if l.startswith("=== ")]


def block(out, name):
    m = re.search(r"^=== " + re.escape(name) + r"\b.*?(?=^=== |\Z)", out, re.M | re.S)
    return m.group(0) if m else ""


def box(out):
    return next((l.strip() for l in block(out, "RESPONSE").splitlines() if l.strip().startswith("| Decisionbits ·")), "")


def warnings_of(out):
    return [l.strip() for l in block(out, "WARNINGS").splitlines()[1:] if l.strip()]


def said(rc, out):
    return f"exited with {rc}: " + " | ".join(l for l in out.strip().splitlines()[-3:])[:300]


def compare(p, what, direct, copy):
    """What differs between the --directa output and the copy's: headings, box and warnings."""
    rc_d, out_d = direct
    rc_c, out_c = copy
    if rc_c != 0:
        raise flow.Montaje(f"the copy path ({what}) {said(rc_c, out_c)}")
    if rc_d != 0:
        p.append(f"{what} with --directa {said(rc_d, out_d)}")
        return False
    if headings(out_d) != headings(out_c):
        p.append(f"{what} with --directa prints the headings {' · '.join(headings(out_d))}; from a copy, "
                 f"{' · '.join(headings(out_c))}")
    if not box(out_c):
        raise flow.Montaje(f"the copy path ({what}) brings no box line «| Decisionbits · …»")
    if box(out_d) != box(out_c):
        p.append(f"{what} with --directa has the box «{box(out_d) or '(none)'}»; from a copy, «{box(out_c)}»")
    if warnings_of(out_d) != warnings_of(out_c):
        p.append(f"{what} with --directa gives the warnings {warnings_of(out_d)}; from a copy, {warnings_of(out_c)}")
    resp = block(out_d, "RESPONSE")
    if not resp:
        p.append(f"{what} with --directa has no RESPONSE")
    for m in sorted(set(DEVICE.findall(resp))):
        p.append(f"the RESPONSE of {what} with --directa names {m}")
    return True


def cp_line(resp, root):
    """Whether the RESPONSE tells to copy the installed plugin's metodo.md over the root's with a cp of both absolute paths."""
    source, target = str((PLUGIN / "metodo.md").resolve()), str(root / "metodo.md")
    return any(re.search(r"\bcp\b", l) and source in l and target in l for l in resp.splitlines())


def text_says_direct(p):
    for name in ("SKILL.md", "minimal.md"):
        t = read(SESSION / name)
        if not near(t, r"--directa", r"device_list_dir", r"device_stage_files", r"device_commit_files",
                    r"shell", r"root", r"open\.py", r"directly",
                    r"(nothing|not|no)[^.]{0,40}(staged|stage)", r"download"):
            p.append(f"session/{name} does not say that a session without device_list_dir, device_stage_files and "
                     "device_commit_files whose shell reaches the root runs open.py directly over the root with "
                     "--directa, staging and downloading nothing")


def scenarios(rep):
    p = []
    line = plugin_line()
    root_d, root_c = sample_root(), sample_root()
    before = snapshot(root_d)
    args = ["--cuenta", ANA, "--plugin", line]
    full_d = run_open(root_d, PROJECT, "--directa", *args)
    full_c = run_open(root_c, PROJECT, "--sin-fechas", *args)
    if compare(p, "the full opening", full_d, full_c):
        missing = [s for s in SECTIONS if not any(h == s or h.startswith(s + " ") for h in headings(full_d[1]))]   # «PROJECT <area>/<proyecto>/proyecto.md»
        if missing:
            p.append(f"the full opening with --directa lacks the sections {', '.join(missing)}")
        if f"PROJECT {PROJECT}/proyecto.md" not in headings(full_d[1]):
            p.append(f"the full opening with --directa does not open {PROJECT}")
    compare(p, "the minimal opening", run_open(root_d, "--minima", "--directa", *args), run_open(root_c, "--minima", "--sin-fechas", *args))
    if snapshot(root_d) != before:
        p.append("open.py --directa changed files of the root: the opening only reads")

    behind = sample_root(behind=True)
    before = snapshot(behind)
    for what, extra in (("the full opening", [PROJECT]), ("the minimal opening", ["--minima"])):
        rc, out = run_open(behind, *extra, "--directa", *args)
        resp = block(out, "RESPONSE")
        if rc != 0:
            p.append(f"{what} with --directa over a root behind {said(rc, out)}")
            continue
        if "ROOT BEHIND" not in out:
            p.append(f"{what} with --directa does not see the root's metodo.md behind the plugin's (ROOT BEHIND)")
        if not cp_line(resp, behind):
            p.append(f"the RESPONSE of {what} with --directa over a root behind does not tell to copy "
                     f"{(PLUGIN / 'metodo.md').resolve()} over {behind / 'metodo.md'} with a cp of both paths")
        for m in sorted(set(DEVICE.findall(resp))):
            p.append(f"the RESPONSE of {what} with --directa over a root behind names {m}")
    if snapshot(behind) != before:
        p.append("open.py --directa over a root behind wrote in the root itself: it is the session's cp that copies it")
    text_says_direct(p)
    rep.escenario("The opening is never skipped (esencial)", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
