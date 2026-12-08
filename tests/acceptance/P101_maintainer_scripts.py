#!/usr/bin/env python3
"""P101 · What the directory refuses whatever the verification (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07,
«Sí, los 6»; version 2.2.6, F15; taller/escenarios-P101.md).

3. The maintainer scripts leave the plugin folder. `build-method.sh`, which the findings name, and `release.sh`, which
   calls it, move to the repository's `scripts/`, and what runs or names them points there (…, and the sentence of
   `skills/conventions/setup.md` that says they come with the plugin). `verify.sh` stays. A version is still prepared
   and `metodo.md` still generated as before. Error case: a `release.sh` or `build-method.sh` inside
   `plugins/decisionbits-local/` fails the test.

How: no file called release.sh or build-method.sh anywhere under plugins/decisionbits-local/, both under scripts/, and
verify.sh still in the plugin; setup.md does not say, in the paragraph that names them, that they come with the
plugin. Then, in a copy of the repository (without .git) in a temporary folder, with the plugin's metodo.md removed,
«bash scripts/build-method.sh» from the copy's root exits with 0 and writes plugins/decisionbits-local/metodo.md again:
its first line «# Método de trabajo · versión X · huella <hex>», X the version of plugin.json, and the whole file the
same as the metodo.md the repository carries.

Usage, from the repository root: python3 -I tests/acceptance/P101_maintainer_scripts.py (0 passes, 1 fails, 2 not set up).
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUG = REPO / "plugins" / "decisionbits-local"
SETUP = PLUG / "skills" / "conventions" / "setup.md"
NAMES = ("release.sh", "build-method.sh")
FIRST = re.compile(r"^# Método de trabajo · versión (\d+\.\d+\.\d+) · huella ([0-9a-f]+)\b")
COMES = re.compile(r"\b(come|comes|coming|ship|ships|travel|travels)\s+with\s+the\s+plugin|"
                   r"\b(included|bundled)\s+(in|with)\s+the\s+plugin|vienen? con el plugin", re.I)


def plugin_version(plug):
    m = re.search(r'"version"\s*:\s*"(\d+\.\d+\.\d+)"',
                  (plug / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if not m:
        raise flow.Montaje("plugin.json has no version")
    return m.group(1)


def scenarios(rep):
    p = []
    for n in NAMES:
        inside = sorted(str(f.relative_to(REPO)) for f in PLUG.rglob(n))
        if inside:
            p.append(f"{n} is still inside the plugin folder: {', '.join(inside)}")
        if not (REPO / "scripts" / n).is_file():
            p.append(f"scripts/{n} does not exist")
    if not (PLUG / "verify.sh").is_file():
        p.append("verify.sh left the plugin folder (it stays: the maintenance and the board run it)")
    if not SETUP.is_file():
        raise flow.Montaje(f"{SETUP.relative_to(REPO)} does not exist")
    for para in re.split(r"\n\s*\n", SETUP.read_text(encoding="utf-8")):
        if any(n in para for n in NAMES) and COMES.search(para):
            p.append(f"setup.md still says they come with the plugin: «{COMES.search(para).group(0)}» in "
                     f"«{para.strip()[:140]}…»")

    if not shutil.which("bash"):
        raise flow.Montaje("there is no bash")
    original = (PLUG / "metodo.md").read_text(encoding="utf-8")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p101-"))
    try:
        copy = tmp / "repo"
        shutil.copytree(str(REPO), str(copy), symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
        out = copy / "plugins" / "decisionbits-local" / "metodo.md"
        out.unlink()
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(tmp), "LANG": "C.UTF-8",
               "TMPDIR": str(tmp)}
        r = subprocess.run(["bash", "scripts/build-method.sh"], cwd=str(copy), env=env, capture_output=True, text=True,
                           errors="replace", timeout=120, stdin=subprocess.DEVNULL)
        if r.returncode != 0:
            p.append(f"«bash scripts/build-method.sh» exits with {r.returncode}: {(r.stderr or r.stdout).strip()[-200:]}")
        elif not out.is_file():
            p.append("«bash scripts/build-method.sh» exits with 0 but does not write plugins/decisionbits-local/metodo.md")
        else:
            text = out.read_text(encoding="utf-8")
            first = text.split("\n", 1)[0]
            m = FIRST.match(first)
            if not m:
                p.append(f"the generated metodo.md does not start with «# Método de trabajo · versión X · huella <hex>»: "
                         f"«{first[:120]}»")
            elif m.group(1) != plugin_version(copy / "plugins" / "decisionbits-local"):
                p.append(f"the generated metodo.md says version {m.group(1)}, not plugin.json's")
            if text != original:
                p.append("the metodo.md that scripts/build-method.sh generates is not the one the repository carries "
                         "(it is no longer generated as before)")
    finally:
        shutil.rmtree(str(tmp), True)
    rep.escenario("The maintainer scripts leave the plugin folder", p)


if __name__ == "__main__":
    flow.principal("P101", scenarios)
