#!/usr/bin/env python3
"""P135 · El kit trabaja un proyecto servido · scenario 1 (esencial): carpeta o servidor.

Approved by Juanjo Jiménez-Alfaro on 2026-12-20 with decision decisionbits-product/plugin#2026-12-20, in F27's scenarios
(escenarios-F27.md), for version 2.5.0, reviewed by Fable 5.2 with the errors lens:

1. **(esencial) Carpeta o servidor.** Dada una petición del kit, cuando la sesión decide dónde trabaja, entonces:
   - con una raíz conectada y sin el conector, o con el conector y una organización que no está en el servidor, trabaja la carpeta como hoy;
   - sin raíz y con el conector que abre el proyecto, trabaja el proyecto servido;
   - con una raíz conectada y el conector que abre el mismo `área/proyecto` en la misma organización (la organización ya se mudó, como Familia el 13 de diciembre), trabaja el servidor, no escribe en la carpeta y lo dice en una línea;
   - si el conector falla con otra cosa que «no está» (sesión vencida, error, `choose_organization`), para y lo dice; nunca cae en la carpeta por ese fallo;
   - con una cuenta en varias organizaciones, pasa `organization` en cada llamada, la que nombró la persona o confirmó; el kit nunca la elige;
   - organización servida y proyecto que no está en el registro: lo dice y no trabaja;
   - sin raíz y sin conector: dice en una línea que no puede abrir la memoria, pide conectar una de las dos y no trabaja.

Definitions approved with the scenarios: «Proyecto servido»: el de una organización que vive en el servidor de
Decisionbits, que el conector Decisionbits abre con `open_session(project)`. «Carpeta»: una raíz conectada con `guia.md`
y `metodo.md`, como hoy. Los identificadores de otro proyecto llevan su dueño.

Diseño de P135: cambia «Cómo funciona», punto 7 (el kit trabaja una carpeta o un proyecto servido por el conector Decisionbits, y en un proyecto servido no escribe dibujos), sí de Juanjo Jiménez-Alfaro al aprobar.

Revisión de P135: Fable 5.2 con la lente de errores, «aprobar con cambios», 13 objeciones, todas aplicadas. Bloqueaban: el escenario de guardar contradecía a `save` (un vigente lo reescribe con `save` quien responde; `document publish` es solo para un borrador); las esenciales de «las otras piezas» metían piezas no activas (ahora `--activas`, y los bordes del script fijados); faltaban el conector que falla con una raíz congelada, el proyecto que no está en el registro y varias organizaciones; la skill `session` mandaba la apertura a `no-folder.md` (ahora escenario 2 y `no-folder.md` entra en la pieza); y una respuesta partida de P70 podía dar un hueco por ausente (ahora se lee entera). También: cómo se lee el seguimiento y qué pasa sin entrada, un servidor sin P70 dicho sin ambigüedad, papeles del servidor en lugar de cuentas, quién corre qué en la verificación, la auditoría sin afirmar una pasada que quizá no hubo, los identificadores de platform con su dueño, el escenario 15 comprobable con una lista cerrada, y los encargos de los revisores con el texto copiado.

How (the texts, since what a model does with them is not run here, as P90, P125 and P129): the section «## A served
project» of `skills/development/SKILL.md` (found by its heading), cut into units (paragraphs, list items and table rows,
as P129 does); each case of the scenario is one unit that holds its key words, case ignored, so the wording is free:
- a root and no connector, or an organization not on the server: the folder, as today;
- no root and the connector that opens the project: the served project;
- a root and the connector opening the same project of the same organization: the server, nothing written in the folder,
  said in one line;
- the connector failing with something other than «not there» (an expired session, an error, `choose_organization`):
  it stops and says so, and never falls back to the folder;
- several organizations: `organization` in every call, the one the person named or confirmed; the kit never picks it;
- a served organization whose project is not in the record: it says so and does not work;
- neither root nor connector: one line, asks to connect one of the two, and does not work.

This file also holds what the other P135_* files share: where the texts are, how a text is cut into units, how a
platform identifier is checked to carry its owner, and how other pieces' tests are run.
Usage, from the repository root: python3 -I tests/acceptance/P135_folder_or_server.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, re, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SKILL = PLUGIN / "skills" / "development" / "SKILL.md"
VERIFIER = PLUGIN / "agents" / "verifier.md"
SCENARIOS_AGENT = PLUGIN / "agents" / "scenarios.md"
BRIEF = PLUGIN / "skills" / "development" / "templates" / "scenarios-brief.md"
NO_FOLDER = PLUGIN / "skills" / "session" / "no-folder.md"
FOLLOW_UP = PLUGIN / "skills" / "development" / "follow_up.py"
HEADING = "A served project"

NOT = r"\b(not|never|no|nor|none|neither|without|instead)\b|n't\b"


def read(p):
    """The text of p, or "" when it is not there (a missing text is the piece's failure, not the test's)."""
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def section(text, heading):
    """From a line «## <heading>…» to the next «## »; empty if there is none."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*$(.*?)(?=^## |\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def served():
    """The section «## A served project» of the development skill, or ""."""
    return section(read(SKILL), HEADING)


def missing_section(problems):
    """Says once that the section is not there; True if it is missing."""
    if not served().strip():
        problems.append(f"skills/development/SKILL.md has no section «## {HEADING}»")
        return True
    return False


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text or "", re.S)
    return m.group(1) if m else ""


def units(text):
    """Paragraphs, their list items, and each row of a table (a table as a whole is not a unit)."""
    out = []
    for p in re.split(r"\n\s*\n", text or ""):
        if not p.strip():
            continue
        lines = p.strip().split("\n")
        if all(l.lstrip().startswith("|") for l in lines):
            out.extend(l for l in lines if not re.match(r"^\s*\|[-| :]+\|\s*$", l))
            continue
        out.append(p)
        out.extend(re.split(r"\n(?=\s*[-*] |\s*\d+\. )", p)[1:])
    return out


def some(text, *patterns):
    """Whether one unit of the text matches every pattern (case ignored)."""
    return any(all(re.search(c, u, re.I | re.S) for c in patterns) for u in units(text))


def near(text, *patterns, span=600):
    """Whether every pattern appears within «span» characters of one of the first one's matches."""
    for m in re.finditer(patterns[0], text or "", re.I | re.S):
        w = text[max(0, m.start() - span): m.end() + span]
        if all(re.search(p, w, re.I | re.S) for p in patterns[1:]):
            return True
    return False


def check(problems, text, what, *patterns):
    """Appends «what» to problems when no unit of the text holds every pattern."""
    if not some(text, *patterns):
        problems.append(what)


def owned(text, ident):
    """The occurrences of a platform identifier (P70, P70-13, F5…) in the text that do not carry their owner («P70 of
    platform», «platform's P70»): the plugin's plan has its own P52, P53, P65, P70, P71 and F5."""
    bad = []
    for m in re.finditer(rf"(?<![\w-]){re.escape(ident)}(?:-\d+)?(?![\w])", text or ""):
        after = text[m.end(): m.end() + 30]
        before = text[max(0, m.start() - 14): m.start()]
        if not (re.match(r"(?:\s+and\s+P\d+(?:-\d+)?)?\s+of\s+(?:the\s+)?platform\b", after, re.I)
                or re.search(r"platform'?s\s+$", before, re.I)):
            bad.append(text[max(0, m.start() - 30): m.end() + 30].replace("\n", " "))
    return bad


def check_owner(problems, text, ident, where="the section «A served project»"):
    """The identifier is named, and every time with its owner."""
    if not re.search(rf"(?<![\w-]){re.escape(ident)}(?![\w])", text or ""):
        problems.append(f"{where} does not name {ident} of platform")
        return
    for b in owned(text, ident):
        problems.append(f"{where} names {ident} without its owner («{ident} of platform»): «…{b}…»")


def run_pieces(*pieces):
    """Runs other pieces' acceptance tests with the repository's runner. Returns (exit code, its last lines)."""
    try:
        p = subprocess.run([sys.executable, "-I", str(REPO / "tests" / "acceptance" / "run.py"), *pieces], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=280, env=_env())
    except subprocess.TimeoutExpired:
        return None, "took more than 280 seconds"
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    return p.returncode, " | ".join(lines[-3:])


def _env():
    import os
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR", "SYSTEMROOT") or k.startswith("LC_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def regression(problems, *pieces):
    rc, last = run_pieces(*pieces)
    if rc != 0:
        problems.append(f"the active tests of {', '.join(pieces)} no longer pass (run.py exited with {rc}): «{last}»")


def scenarios(rep):
    problems = []
    if not missing_section(problems):
        s = served()
        check(problems, s, "no unit says that with a root and no connector, or with an organization not on the server, "
              "the kit works the folder as today",
              r"\broot\b|folder", r"no connector|without the connector|connector is not|not on the server|isn't on the server|not served",
              r"as today")
        check(problems, s, "no unit says that with no root and the connector that opens the project, the kit works the "
              "served project", r"no root|without a root|without root|no folder", r"connector", r"served")
        check(problems, s, "no unit says that with a root and the connector opening the same project of the same "
              "organization, the kit works the server, writes nothing in the folder and says so in one line",
              r"\broot\b|folder", r"same", r"organi[sz]ation", r"server", r"\bwrit", NOT, r"one line")
        check(problems, s, "no unit says that a connector failing with something other than «not there» (an expired "
              "session, an error, choose_organization) stops the kit, said, and never falls back to the folder",
              r"expired", r"choose_organization", r"\bstop", r"never|not|no\b", r"fall\w*\s+back|folder")
        check(problems, s, "no unit says that with several organizations `organization` goes in every call, the one the "
              "person named or confirmed, and that the kit never picks it",
              r"(several|more than one|multiple|many) organi[sz]ations", r"organization", r"every call|each call",
              r"named|confirm", r"never|not")
        check(problems, s, "no unit says that a served organization whose project is not in the record is said and not "
              "worked", r"not in the record|isn't in the record|not on the record", r"\bsay|\btell",
              r"(not|never|n't)\s+work|stops")
        check(problems, s, "no unit says that with neither root nor connector the kit says in one line it cannot open the "
              "memory, asks to connect one of the two, and does not work",
              r"neither|no root and no connector|without (a )?root (and|or|nor) (without )?(the |a )?connector|no root nor",
              r"one line", r"connect", r"(not|never|n't)\s+work|stops")
    rep.escenario("1 · Carpeta o servidor (esencial)", problems)


if __name__ == "__main__":   # the other P135_* import what they share from here
    flow.principal("P135", scenarios)
