#!/usr/bin/env python3
"""P81 · The button gives the sentence (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»;
changed for 2.2.2 with his yes of 2026-12-06, decisionbits-product/plugin#2026-12-06-2).

1. (esencial) The button gives the sentence. Given a development project and anyone who opens its «Desarrollo» tab,
   the button is «Copiar la frase» with «haz el seguimiento de <area>/<project>», and one line says to paste it in a
   Claude conversation with the folder connected and, when it ends, to sync the board. The page launches no task for it.

From three sides:
- the page: the pure function botonDesarrollo(x) of the «paginas» block of view.html, run with node as P59 does, with
  x = {proyecto}, gives {etiqueta: «Copiar la frase», frase: the sentence, linea: one line that says «conversación de
  Claude» and «sincroniza el tablero»}; view.html has no data-accion="actualizar-desarrollo" and no fire_trigger call
  that passes text:;
- the board task: plugins/decisionbits-local/skills/board-task/SKILL.md no longer names «Actualizar desarrollo de» nor
  follow_up.py (a task with no one present does not read GitHub);
- what the conversation runs, over the sample root of P05 (as P61 writes it) with its follow-up replaced by one dated
  2026-12-04: follow_up.py ventas/portal --save against the fake GitHub of P81_never_gh.py (a public repository), then
  build_view.py: the project's development JSON carries the new entry's date in fuentes.seguimiento.fecha and each
  piece's state from it.

This file also keeps what P81's page tests share (how botonDesarrollo is run): the other P81_* import it. How the button
and its line look, and that copying works, is left to the verification on screen: SUMMARY.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P81_button_updates_development.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P05_readers as P05  # noqa: E402  (the sample root MUESTRA)
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run with node)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)
import json, re, subprocess  # noqa: E402

PROJECT = "ventas/portal"
COPY = "Copiar la frase"
SENTENCE = f"haz el seguimiento de {PROJECT}"
WHERE = "conversación de Claude"
SYNC = "sincroniza el tablero"
TRIGGER_TEXT = "Actualizar desarrollo de"
OLD_DATE = "2026-12-04"
OLD_FOLLOW_UP = (f"---\nestado: vigente\nactualizado: {OLD_DATE}\n---\n\n# Seguimiento\n\n## {OLD_DATE}\n"
                 "Pidió: Ana Pérez\n\n| Pieza | Estado | Pull request |\n|---|---|---|\n| P01 | en curso | muestra/portal#1 |\n"
                 "| P02 | pendiente | — |\n| P03 | pendiente | — |\n")
# GitHub after the 4th: P01 merged on the 5th (no releases: merging publishes), P02 open, P03 nothing
NEW_PULLS = [G.pr(1, "P01 · Lista de productos", "2026-12-05T10:00:00Z"), G.pr(2, "P02 · Precios", state="open")]
NEW_STATES = {"P01": "entregada", "P02": "en curso", "P03": "pendiente"}


# ---------- the page ----------
def boton(x, problems):
    """botonDesarrollo(x) of the «paginas» block: {etiqueta, frase, linea}, or None with the reason in problems."""
    before = len(problems)
    r = P59.run_js("botonDesarrollo", [x], problems)
    if len(problems) > before:
        return None
    if not isinstance(r, dict) or not isinstance(r.get("etiqueta"), str):
        problems.append(f"botonDesarrollo({json.dumps(x, ensure_ascii=False)}) returned "
                        f"{json.dumps(r, ensure_ascii=False)[:160]}, not {{etiqueta, frase, linea}}")
        return None
    return r


def sentence_problems(what, r, problems):
    """What the button gives anyone: «Copiar la frase», the sentence, and one line with where to paste it and the sync."""
    if r.get("etiqueta") != COPY:
        problems.append(f"{what}: the label is {json.dumps(r.get('etiqueta'), ensure_ascii=False)}, not «{COPY}»")
    if r.get("frase") != SENTENCE:
        problems.append(f"{what}: the sentence is {json.dumps(r.get('frase'), ensure_ascii=False)}, not «{SENTENCE}»")
    linea = r.get("linea")
    if not isinstance(linea, str):
        problems.append(f"{what}: there is no line")
        return
    for needed in (WHERE, SYNC):
        if needed not in linea:
            problems.append(f"{what}: the line does not say «{needed}»: {json.dumps(linea, ensure_ascii=False)}")
    if "\n" in linea.strip():
        problems.append(f"{what}: the line is more than one line: {json.dumps(linea, ensure_ascii=False)}")


def scenarios(inf):
    problems = []
    # the page: the button gives the sentence, to anyone, and launches nothing
    r = boton({"proyecto": PROJECT}, problems)
    if r is not None:
        sentence_problems("botonDesarrollo", r, problems)
    t = P59.page_text()
    if re.search(r"""data-accion=\\?["']actualizar-desarrollo\\?["']""", t):
        problems.append("view.html still has a button data-accion=\"actualizar-desarrollo\" that launches a task")
    for m in re.finditer(r"""["']fire_trigger["']""", t):
        if re.search(r"\btext\s*:", t[m.end():m.end() + 300]):
            problems.append("view.html still launches the board's task with a text: (fire_trigger with text:)")
            break
    if TRIGGER_TEXT in t:
        problems.append(f"view.html still sends «{TRIGGER_TEXT} …»")
    # the board task: no section runs the follow-up any more
    task = G.BOARD_TASK.read_text(encoding="utf-8") if G.BOARD_TASK.is_file() else ""
    for gone in (TRIGGER_TEXT, "follow_up.py"):
        if gone in task:
            problems.append(f"board-task/SKILL.md still names «{gone}»: a task with no one present does not read GitHub")
    # what the conversation runs: follow_up.py --save over a follow-up of the 4th, then the generator
    gh = G.FakeGitHub(G.routes(pulls=NEW_PULLS, merged_by={1: "ana"}))
    root = P61.root(files={P05.SEGUIMIENTO: OLD_FOLLOW_UP})
    rc, out, err, ran, asked = G.follow_up(root, PROJECT, api=gh.url)
    saved = (root / P05.SEGUIMIENTO).read_text(encoding="utf-8")
    m = re.search(r"^## (\d{4}-\d{2}-\d{2})\s*$", saved, re.M)
    new_date = m.group(1) if m else None
    if rc != 0:
        problems.append(f"follow_up.py {PROJECT} --save against the API at {G.API_ENV} exited with {rc}, not 0"
                        + (" (it ran `gh`)" if ran else "") + f": {G.short(out + err, 300)}")
    elif new_date in (None, OLD_DATE):
        problems.append(f"follow_up.py --save exited with 0 but seguimiento.md still has the entry of {OLD_DATE} on top")
    else:
        rc2, out2, sal = generate(root)
        d = P61.development_data(rc2, out2, sal, problems)
        if d is not None:
            P05.igual(problems, "fuentes.seguimiento.fecha after the follow-up",
                      P05.saca(d, "fuentes", "seguimiento", "fecha"), new_date)
            seen = P05.por_clave(P05.saca(d, "plan", "piezas"), "id")
            for pid, state in NEW_STATES.items():
                P05.igual(problems, f"the state of {pid} after the follow-up", seen.get(pid, {}).get("estado"), state)
    inf.escenario("The button gives the sentence (esencial)", problems)


def generate(r, *extra):
    """Runs build_view.py <root> <out> [extra] from the repository root. Returns (code, output, out folder)."""
    if not G.GENERATOR.is_file():
        raise flow.Montaje(f"the board's generator is not at {G.GENERATOR}")
    sal = r.parent / ("salida-" + str(len(list(r.parent.iterdir()))))
    try:
        p = subprocess.run([sys.executable, "-I", str(G.GENERATOR), str(r), str(sal), *extra], cwd=str(G.REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "took more than 120 seconds", sal
    return p.returncode, p.stdout, sal


if __name__ == "__main__":   # the other P81_* import what they share from here
    flow.principal("P81", scenarios)
