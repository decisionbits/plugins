#!/usr/bin/env python3
"""P101 · What the directory refuses whatever the verification (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07,
«Sí, los 6»; version 2.2.6, F15; taller/escenarios-P101.md).

5. `verify.sh` without the pattern the validator cannot check. The line of `verify.sh` that takes «Responsable:» off a
   line (three `\\**`) is shortened so it has at most two, as the finding «Image or font file…» asks, and reads the
   same lines as in 2.2.5. Error case: «**Responsable:** Ana», «- Responsable: Ana» and «Responsable : **Ana**» give
   «Ana» as before.

How: no line of plugins/decisionbits-local/verify.sh has more than two «\\**». Then verify.sh runs over a minimal root in
a temporary folder whose project says, in «Quién participa», each of the three forms. With a «Quién es quién» that does
not have her, verify.sh names the person it read, and it must be exactly «Ana» («nombre que no está en «Quién es
quién»  … («Ana», en «Quién participa»)»); with «Ana Pérez» in «Quién es quién» and the three forms with «Ana Pérez», it
finds no name missing, as on main today.

Usage, from the repository root: python3 -I tests/acceptance/P101_verify_pattern.py (0 passes, 1 fails, 2 not set up).
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUG = REPO / "plugins" / "decisionbits-local"
VERIFY = PLUG / "verify.sh"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
FORMS = ("**Responsable:** {}", "- Responsable: {}", "Responsable : **{}**")
MISSING = re.compile(r"nombre que no está en «Quién es quién».*\(«(.*)», en «Quién participa»\)")


def write_root(base, person_in_register):
    root = base / "raiz"
    (root / "ventas" / "campana").mkdir(parents=True)
    (root / "guia.md").write_text(
        HEADER + "# Prueba\n\n## Áreas\n| Área | Qué lleva | Responsable | Colabora | Quién lee |\n"
        "|---|---|---|---|---|\n" f"| ventas | Las ventas | {person_in_register} | — | todos |\n\n"
        f"## Quién es quién\n- {person_in_register} · persona@muestra.mx\n", encoding="utf-8")
    shutil.copy(str(PLUG / "metodo.md"), str(root / "metodo.md"))
    (root / "ventas" / "area.md").write_text(HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña\n",
                                             encoding="utf-8")
    return root


def run_verify(root, line):
    (root / "ventas" / "campana" / "proyecto.md").write_text(
        HEADER + f"# Campaña\n\n## Estatus\nEmpezada.\n\n## Quién participa\n{line}\n", encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(root.parent), "LANG": "C.UTF-8",
           "TMPDIR": str(root.parent)}
    r = subprocess.run(["bash", str(VERIFY), str(root)], env=env, cwd=str(root.parent), capture_output=True,
                       text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
    if r.returncode not in (0, 1):
        raise flow.Montaje(f"verify.sh exits with {r.returncode} over the sample root: {(r.stderr or r.stdout).strip()[-300:]}")
    return [m.group(1) for m in MISSING.finditer(r.stdout)]


def scenarios(rep):
    if not VERIFY.is_file():
        raise flow.Montaje("plugins/decisionbits-local/verify.sh does not exist")
    if not shutil.which("bash") or not shutil.which("python3"):
        raise flow.Montaje("verify.sh needs bash and python3 in the PATH")
    p = []
    for k, l in enumerate(VERIFY.read_text(encoding="utf-8").splitlines(), 1):
        n = l.count("\\**")
        if n > 2:
            p.append(f"verify.sh line {k} has {n} occurrences of «\\**» (at most two): {l.strip()[:120]}")

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p101-"))
    try:
        (tmp / "a").mkdir()
        (tmp / "b").mkdir()
        unknown = write_root(tmp / "a", "Bea Ruiz")
        for f in FORMS:
            line = f.format("Ana")
            names = run_verify(unknown, line)
            if names != ["Ana"]:
                p.append(f"«{line}» is read as {names or 'no name'}, not «Ana»")
        known = write_root(tmp / "b", "Ana Pérez")
        for f in FORMS:
            line = f.format("Ana Pérez")
            names = run_verify(known, line)
            if names:
                p.append(f"with Ana Pérez in «Quién es quién», «{line}» is read as {names}, which is not there")
    finally:
        shutil.rmtree(str(tmp), True)
    rep.escenario("`verify.sh` without the pattern the validator cannot check", p)


if __name__ == "__main__":
    flow.principal("P101", scenarios)
