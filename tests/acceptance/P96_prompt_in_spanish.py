#!/usr/bin/env python3
"""P96 · The board's task without MODO (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

14. The prompt in Spanish (esencial). Given a board is set up or its task rewritten, when the task is created, then its
    prompt is `task-prompt.md`'s in Spanish, without «(MODO)» in its first line and without the MODO line, with three
    values: ORGANIZACION, RUTA_RAIZ and URL.

How: reading `skills/board/task-prompt.md`: its slots in double braces are exactly ORGANIZACION, RUTA_RAIZ and URL; no
«{{MODO}}», no line «- MODO: …» and no «MODO» in its first line; and it is in Spanish: its first line has none of the
common English words (the, of, and, to, with, in…) and at least one of the Spanish ones, and in the whole text the
common Spanish words (el, la, de, que, con, para…) are more than twice the English ones (the prompt of 2.2.2 is in
English). And `skills/board/SKILL.md`, where it says how the task is created («The button's task and the daily one») and
how it is rewritten («Update»), no longer names «{{MODO}}» among the slots to substitute.
This file also keeps the helpers of P96's other files (the paths, the old prompt, running data.py).

Usage, from the repository root: python3 -I tests/acceptance/P96_prompt_in_spanish.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
BOARD = REPO / "plugins" / "decisionbits-local" / "skills" / "board"
PROMPT, DATA, SKILL = BOARD / "task-prompt.md", BOARD / "data.py", BOARD / "SKILL.md"
BOARD_TASK = REPO / "plugins" / "decisionbits-local" / "skills" / "board-task" / "SKILL.md"
SLOTS = {"ORGANIZACION": "Muestra", "RUTA_RAIZ": "/Users/ana/Library/CloudStorage/GoogleDrive-ana@muestra.mx/Mi unidad/Muestra",
         "URL": "https://claude.ai/artifact/0d5c1c9e-1b2a-4c3d-9e8f-7a6b5c4d3e2f"}
# skills/board/task-prompt.md as it is on main at 19bd2c4 (2.2.2): the prompt of the tasks created until now
OLD_PROMPT = (
    "Update the board ({{MODO}}) of the memory folder of {{ORGANIZACION}}. Work in Spanish.\n"
    "\n"
    "The instructions live in the installed plugin `decisionbits-local`, not in this message, so that each new version "
    "arrives without anyone having to approve anything. Load its skill `board-task` with the Skill tool "
    "(`decisionbits-local:board-task`) and follow it to the letter, with these four values:\n"
    "\n"
    "- ORGANIZACION: {{ORGANIZACION}}\n"
    "- RUTA_RAIZ: {{RUTA_RAIZ}}\n"
    "- URL: {{URL}}\n"
    "- MODO: {{MODO}}\n"
    "\n"
    "If the skill does not load, do not improvise another way: warn once with PushNotification (if it does not exist, "
    "SendUserMessage): «El tablero de {{ORGANIZACION}} no se puso al día: esta cuenta no tiene instalado el plugin "
    "Decisionbits Local» and end.\n")
ES = {"el", "la", "los", "las", "de", "del", "que", "con", "para", "por", "en", "y", "su", "sus", "se", "una", "un", "lo",
      "al", "esta", "este", "sin", "cada", "como", "es"}
EN = {"the", "of", "and", "to", "with", "this", "that", "it", "is", "in", "its", "for", "from", "each", "so", "only",
      "without", "does", "not", "if", "these", "update"}


def read(p):
    if not p.is_file():
        raise flow.Montaje(f"{p.relative_to(REPO)} is not there")
    return p.read_text(encoding="utf-8")


def words(t):
    return re.findall(r"[a-záéíóúñü]+", re.sub(r"\{\{[A-Z_]+\}\}|`[^`]*`", " ", t).lower())


def filled(template, values, modo=None):
    """A task's prompt written from a template: its slots substituted with the values (and MODO, if given)."""
    t = template
    for k, v in values.items():
        t = t.replace("{{" + k + "}}", v)
    if modo is not None:
        t = t.replace("{{MODO}}", modo)
    return t


def compare(live_text, values, template=None):
    """data.py prompt <live> <template> <huecos.json>: (exit code, stdout, stderr)."""
    if not DATA.is_file():
        raise flow.Montaje(f"{DATA.relative_to(REPO)} is not there")
    d = pathlib.Path(__import__("tempfile").mkdtemp(prefix="aceptacion-p96-"))
    __import__("atexit").register(__import__("shutil").rmtree, d, True)
    (d / "prompt-tarea.txt").write_text(live_text, encoding="utf-8")
    (d / "huecos.json").write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(DATA), "prompt", str(d / "prompt-tarea.txt"), str(template or PROMPT),
                        str(d / "huecos.json")], cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True, errors="replace", timeout=60)
    return r.returncode, r.stdout, r.stderr


def section(text, title):
    """A «## title» section of a SKILL.md, up to the next «## »."""
    m = re.search(r"^## " + re.escape(title) + r"\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def scenarios(rep):
    t = read(PROMPT)
    p = []
    slots = set(re.findall(r"\{\{([A-Z_]+)\}\}", t))
    if slots != set(SLOTS):
        p.append(f"task-prompt.md's slots are {sorted(slots)}, not ORGANIZACION, RUTA_RAIZ and URL")
    if re.search(r"^\s*[-*]?\s*MODO\s*:", t, re.M):
        p.append("task-prompt.md still has the line «- MODO: …»")
    first = t.strip().split("\n", 1)[0]
    if "MODO" in first:
        p.append(f"task-prompt.md's first line carries MODO: «{first}»")
    fw = words(first)
    if [w for w in fw if w in EN] or not [w for w in fw if w in ES]:
        p.append(f"task-prompt.md's first line is not in Spanish: «{first}»")
    ws = words(t)
    es, en = sum(w in ES for w in ws), sum(w in EN for w in ws)
    if es <= 2 * en:
        p.append(f"task-prompt.md is not in Spanish: {es} common Spanish words against {en} English ones")
    s = read(SKILL)
    for title in ("The button's task and the daily one", "Update"):
        sec = section(s, title)
        if sec is None:
            p.append(f"board/SKILL.md has no section «## {title}»")
        elif "{{MODO}}" in sec or re.search(r"\bfour slots\b", sec):
            p.append(f"board/SKILL.md, «{title}», still substitutes MODO when creating or rewriting the task")
    rep.escenario("The prompt in Spanish (esencial)", p)


if __name__ == "__main__":
    flow.principal("P96", scenarios)
