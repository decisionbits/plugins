#!/usr/bin/env python3
"""P81 · The button brings the tab up to date (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

1. (esencial) The button brings the tab up to date. Given a development project whose follow-up is from 4 December and
   whoever set up the board opens its «Desarrollo» tab, when they press «Actualizar desarrollo», then the board's task
   runs the follow-up of that project only, saves `seguimiento.md` and regenerates, and the plan shows each piece's state
   and the new date.

From three sides (decided in the scenarios' brief):
- the page: the new pure function botonDesarrollo(x) of the «paginas» block of view.html, run with node as P59 does,
  with x = {proyecto, falta: "", error: ""}, gives the label «Actualizar desarrollo»; view.html has the button
  data-accion="actualizar-desarrollo", and its action calls MCP.callTool("Claude Code Remote", "fire_trigger",
  {trigger_id: META.tarea, text: "Actualizar desarrollo de <area>/<proyecto>"});
- the board task: plugins/decisionbits-local/skills/board-task/SKILL.md, as text, names the sentence «Actualizar
  desarrollo de <…>» and, in the same section, follow_up.py with --save and build_view.py (it regenerates);
- what the task runs, over the sample root of P05 (as P61 writes it) with its follow-up replaced by one dated
  2026-12-04: follow_up.py ventas/portal --save against the fake GitHub of P81_never_gh.py (a public repository), then
  build_view.py: the project's development JSON carries the new entry's date in fuentes.seguimiento.fecha and each
  piece's state from it.

This file also keeps what P81's page tests share (how botonDesarrollo is run and how the board task's text is read): the
other P81_* import it. That the button really launches the task and the tab comes back up to date is left to the
verification on screen: SUMMARY.md says so.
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
BUTTON = "Actualizar desarrollo"
COPY = "Copiar la frase"
SENTENCE = f"haz el seguimiento de {PROJECT}"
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


def x(falta="", error="", proyecto=PROJECT):
    return {"proyecto": proyecto, "falta": falta, "error": error}


def copy_problems(what, r, why, problems):
    """What a button that cannot launch the task must give: «Copiar la frase», the sentence, and one line with why."""
    if r.get("etiqueta") != COPY:
        problems.append(f"{what}: the label is {json.dumps(r.get('etiqueta'), ensure_ascii=False)}, not «{COPY}»")
    if r.get("frase") != SENTENCE:
        problems.append(f"{what}: the sentence is {json.dumps(r.get('frase'), ensure_ascii=False)}, not «{SENTENCE}»")
    linea = r.get("linea")
    if not isinstance(linea, str) or why not in linea:
        problems.append(f"{what}: the line is {json.dumps(linea, ensure_ascii=False)}, it does not say why («{why}»)")
    elif "\n" in linea.strip():
        problems.append(f"{what}: the line is more than one line: {json.dumps(linea, ensure_ascii=False)}")


def update_call(problems):
    """The position in view.html of the fire_trigger call that sends «Actualizar desarrollo de …», or None."""
    t = P59.page_text()
    for m in re.finditer(r"""["']fire_trigger["']""", t):
        after = t[m.end():m.end() + 400]
        if TRIGGER_TEXT in after:
            return t, m.start()
    problems.append(f"view.html has no MCP.callTool(\"Claude Code Remote\", \"fire_trigger\", …) whose arguments send "
                    f"«{TRIGGER_TEXT} <area>/<proyecto>»")
    return t, None


# ---------- the board task's text ----------
def task_section(problems, needle=TRIGGER_TEXT):
    """The section of board-task/SKILL.md (from the heading above to the next heading) that names needle, or ''."""
    if not G.BOARD_TASK.is_file():
        problems.append(f"{G.BOARD_TASK.relative_to(G.REPO)} does not exist")
        return ""
    lines = G.BOARD_TASK.read_text(encoding="utf-8").splitlines()
    i = next((n for n, l in enumerate(lines) if needle in l), None)
    if i is None:
        problems.append(f"board-task/SKILL.md does not name «{needle}»")
        return ""
    start = max([n for n in range(i + 1) if lines[n].startswith("#")] or [0])
    end = next((n for n in range(i + 1, len(lines)) if lines[n].startswith("#")), len(lines))
    return "\n".join(lines[start:end])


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


def scenarios(inf):
    problems = []
    # the page: the button, and what it launches
    r = boton(x(), problems)
    if r is not None and r.get("etiqueta") != BUTTON:
        problems.append(f"botonDesarrollo with nothing missing gives the label {json.dumps(r.get('etiqueta'), ensure_ascii=False)}, "
                        f"not «{BUTTON}»")
    t = P59.page_text()
    if not re.search(r"""data-accion=\\?["']actualizar-desarrollo\\?["']""", t):
        problems.append("view.html has no button data-accion=\"actualizar-desarrollo\"")
    t, at = update_call(problems)
    if at is not None:
        call = t[max(0, at - 120):at + 500]
        if not re.search(r"""callTool\(\s*["']Claude Code Remote["']\s*,\s*["']fire_trigger["']""", call):
            problems.append("the call that sends «Actualizar desarrollo de …» is not MCP.callTool(\"Claude Code Remote\", "
                            "\"fire_trigger\", …)")
        if not re.search(r"trigger_id\s*:\s*META\.tarea", call):
            problems.append("the call that sends «Actualizar desarrollo de …» does not pass trigger_id: META.tarea")
        if not re.search(r"\btext\s*:", call):
            problems.append("the call that sends «Actualizar desarrollo de …» does not pass it as text:")
    # the board task: the sentence, the follow-up of that project with --save, and regenerating
    sec = task_section(problems)
    if sec:
        for needed in ("follow_up.py", "--save", "build_view.py"):
            if needed not in sec:
                problems.append(f"the section of board-task/SKILL.md that names «{TRIGGER_TEXT}» does not name «{needed}»")
    # what the task runs: follow_up.py --save over a follow-up of the 4th, then the generator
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
    inf.escenario("The button brings the tab up to date (esencial)", problems)


if __name__ == "__main__":   # the other P81_* import what they share from here
    flow.principal("P81", scenarios)
