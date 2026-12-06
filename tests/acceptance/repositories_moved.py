"""Since 2.1.0 (P87, decisionbits-product/plugin#2026-12-05-5) the opening connects no repository nor checks the kit in
the clone: the session connects them when the work touches code, as development/SKILL.md says in «The repositories, when
the work touches code». The scenarios of P23, P31, P35, P47, P65 and P69 that asked the opening's RESPONSE for it were
changed with Juanjo Jiménez-Alfaro's yes of 2026-12-05: each changed scenario calls these two checks, that the opening
names no repository and that the development skill's section says what the RESPONSE used to say. Same titles, so the
plan's reader and the follow-up keep finding them."""
import pathlib, re, shutil, subprocess, sys, tempfile, atexit

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
DEV = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "SKILL.md"
HEADING = "## The repositories, when the work touches code"


def section():
    t = DEV.read_text(encoding="utf-8") if DEV.is_file() else ""
    m = re.search(re.escape(HEADING) + r"\n(.*?)(?=\n## |\Z)", t, re.S)
    return m.group(1) if m else ""


def opening_names_no_repository(root_files, project, account, repos):
    """Problems if the opening's RESPONSE, with that account, names one of the repositories."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p87-movidos-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in root_files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), project, "--cuenta", account], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if r.returncode != 0:
        return [f"the opening exited with {r.returncode}"]
    resp = r.stdout.split("=== RESPONSE", 1)[1] if "=== RESPONSE" in r.stdout else ""
    resp = resp.split("\n=== ", 1)[0]   # 2.2.3, P95: RESPONSE is no longer the last section; it ends at the next one
    return [f"the opening's RESPONSE still names {x} (P87: the opening connects nothing)" for x in repos if x in resp]


def moved_problems(phrases, root_files, project, account, repos):
    """The new check of a changed scenario: the section says each phrase, and the opening names no repository."""
    body, out = section(), []
    if not body:
        out.append(f"development/SKILL.md has no section «{HEADING}»")
    for f in phrases:
        if body and f.lower() not in body.lower():
            out.append(f"«{HEADING}» of development/SKILL.md does not say «{f}»")
    return out + opening_names_no_repository(root_files, project, account, repos)


def root_with(changes):
    """P05_readers' sample root as a dict, with the changes (path, text that is there once, new text) made."""
    from P05_readers import MUESTRA, flow
    files = dict(MUESTRA)
    for path, old, new in changes:
        if files[path].count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old.strip()[:60]}» exactly once")
        files[path] = files[path].replace(old, new)
    return files
