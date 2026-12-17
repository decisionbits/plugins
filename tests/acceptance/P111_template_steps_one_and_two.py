#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 11: lo que pide la plantilla en los
pasos 1 y 2.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

11. Lo que pide la plantilla en los pasos 1 y 2. Dada la plantilla de configuración, entonces el ejemplo de «Cómo se
    hace» del paso 1 nombra la raíz de la organización que abre cada sesión además del `proyecto.md`, y el del paso 2
    nombra los prototipos junto al diseño; P62 lo admite como un cambio aprobado y nada más de la plantilla cambia.

How (text, and P62 run as it is): in skills/development/templates/configuration.md, the «Cómo se hace» cell of step 1 of
«## Cómo se trabaja» says «la raíz de la organización», «cada sesión» and «proyecto.md»; step 2's says «prototipos» and
«diseño». With those two cells put back as they are at origin/main (commit 14c72d5, below), the template is byte for byte
that one, by its SHA-256 (so «Bloquea», «Guía» and «La declara la organización» stay, scenario 1); and
`tests/acceptance/P62_root_keeps_its_names.py`, run as P110_template_sentence.py runs it, exits with 0.
Usage, from the repository root: python3 -I tests/acceptance/P111_template_steps_one_and_two.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P134_rows_and_notice as P134  # noqa: E402
import hashlib, subprocess  # noqa: E402

BEFORE = "1b497897e5971a3877d27ff265340579b1e3242c6dd80952baabb163961f4a58"   # the template at 14c72d5 (2.3.2)
CELL_1 = "[dónde están el alcance y las personas: el `proyecto.md`]"
CELL_2 = "[el diseño y sus prototipos, con cómo se probará el producto]"
P62 = pathlib.Path(__file__).resolve().parent / "P62_root_keeps_its_names.py"


def scenarios(inf):
    problems = []
    t = W.template_text()
    lines = t.split("\n")
    rows = {}
    inside = False
    for l in lines:
        if l.startswith("## "):
            inside = l == "## " + W.TITLE
            continue
        c = W.cells(l) if inside and l.startswith("|") else []
        if len(c) == 6 and c[0] in ("1", "2"):
            rows[c[0]] = c[4]
    if sorted(rows) != ["1", "2"]:
        raise flow.Montaje(f"the template's «{W.TITLE}» has no rows 1 and 2 of six cells")
    low1, low2 = rows["1"].lower(), rows["2"].lower()
    missing = [w for w in ("la raíz de la organización", "cada sesión", "proyecto.md") if w not in low1]
    if missing:
        problems.append(f"step 1's «Cómo se hace» is «{rows['1']}», without {missing}")
    missing = [w for w in ("prototipos", "diseño") if w not in low2]
    if missing:
        problems.append(f"step 2's «Cómo se hace» is «{rows['2']}», without {missing}")
    back = W.fill_rows(t, W.TITLE, {"1": {4: CELL_1}, "2": {4: CELL_2}})
    # 2.4.0 (P134, scenario 1, approved by Juanjo Jiménez-Alfaro on 2026-12-16; this narrowing, shown in the version's pull request): the section «Pruebas» appended at the
    # end is taken out once too; P134_rows_and_notice checks it alone
    back = P134.without(back)
    if hashlib.sha256(back.encode("utf-8")).hexdigest() != BEFORE:
        problems.append(f"with steps 1 and 2's «Cómo se hace» put back, the template is not the one of 14c72d5 (sha256 "
                        f"{BEFORE[:12]}…): something else of it changed")
    if not P62.is_file():
        raise flow.Montaje(f"there is no {P62.name}")
    try:
        r = subprocess.run([sys.executable, "-I", str(P62)], cwd=str(W.P59.REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240)
    except subprocess.TimeoutExpired:
        raise flow.Montaje(f"{P62.name} took over 240 seconds")
    if r.returncode != 0:
        last = [l for l in r.stdout.splitlines() if l.strip()][-4:]
        problems.append(f"{P62.name} exited with {r.returncode}, not 0: " + " | ".join(l.strip()[:200] for l in last))
    inf.escenario("Lo que pide la plantilla en los pasos 1 y 2", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
