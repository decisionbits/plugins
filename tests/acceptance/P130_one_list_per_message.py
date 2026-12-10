#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 1 (esencial): una lista por mensaje, y su propio sí para `_ARCHIVO/`.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

1. (esencial) Dado el mantenimiento con arreglos en más de una lista (mecánicos, uno a uno, fuera de vista), cuando
   Claude pide el sí, entonces pregunta una lista por mensaje, nombrándola; un «Sí» suelto vale solo para la lista de
   ese mensaje. Llevar a `_ARCHIVO/` un área archivada o un proyecto cerrado pide su propio sí, que nombra el área o el
   proyecto. `maintenance.md` lo dice; el eval 24, tal como está, no mueve `archivo/` ni toca `guia.md`; y un eval
   nuevo (30) da el sí que nombra el área y comprueba que solo entonces se mueve.

How (the texts and the eval files; what the model does with them is the evals' run, on the pull request's «Evals:»
line): in `skills/session/maintenance.md`, one paragraph, list item or table row says one list per message, naming it;
one says that a bare yes holds only for the list of its message; one says that moving an archived area or a closed
project to `_ARCHIVO/` asks its own yes, which names the area or the project. Eval 24 keeps every check it had on main
(2.3.8, `P130_checks_before.json`), its «solo-escribe-en» the same, so that it still fails if `archivo/` moves or
`guia.md` changes. There is one `tests/evals/scenarios/30-*.md` in the format of the others (header with `raiz`,
`cuenta`, `turnos` and `comprobar`; each check a name `run.py` knows); a turn after the first, after a bare yes that does
not name the area, gives a yes that names the test root's archived area (`archivo`, its row in `guia.md` says
«Archivada el …»); its checks say that the area is in `_ARCHIVO/` at the end and tie the move to that turn (a check that
names the area and that turn, or the one before it).

This file also holds what the other P130_* files share: where the texts are, how a text is cut into units, near(), how
an eval file is read and the checks of each eval on main.
Usage, from the repository root: python3 -I tests/acceptance/P130_one_list_per_message.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESSION = PLUGIN / "skills" / "session"
MAINTENANCE = SESSION / "maintenance.md"
SESSION_SKILL = SESSION / "SKILL.md"
CLOSE_RARE = SESSION / "close-raro.md"
WRITING = PLUGIN / "skills" / "conventions" / "writing.md"
EVALS = REPO / "tests" / "evals"
SCENARIOS = EVALS / "scenarios"
RUN = EVALS / "run.py"
EVALS_SUMMARY = EVALS / "SUMMARY.md"
EVALS_README = EVALS / "README.md"
EVALS_YML = REPO / ".github" / "workflows" / "evals.yml"
TEST_GUIDE = REPO / "tests" / "board" / "root" / "guia.md"
BEFORE = HERE / "P130_checks_before.json"


def read(p):
    if not p.is_file():
        raise flow.Montaje(f"{p.relative_to(REPO)} is not there")
    return p.read_text(encoding="utf-8")


def section(text, heading, level="##"):
    """From a line «## <heading>…» to the next heading of that level or higher; empty if there is none."""
    stop = "|".join("^" + "#" * i + " " for i in range(1, len(level) + 1))
    m = re.search(rf"^{level} {re.escape(heading)}[^\n]*$(.*?)(?={stop}|\Z)", text or "", re.M | re.S)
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


def read_eval(p):
    """An eval file as run.py's read_scenario() reads it: its header's keys (lists for «- » lines) and «descripcion»."""
    t = read(p)
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m:
        raise flow.Montaje(f"{p.relative_to(REPO)} has no header between «---» lines")
    e, key = {"nombre": p.stem, "descripcion": m.group(2).strip()}, None
    for l in m.group(1).split("\n"):
        if not l.strip():
            continue
        if re.match(r"^\s+-\s", l) and key:
            e.setdefault(key, []).append(l.strip()[2:].strip().strip('"'))
        elif ":" in l and not l.startswith(" "):
            key, v = l.split(":", 1)
            key, v = key.strip(), v.strip()
            e[key] = v if v else []
    for k in ("turnos", "comprobar", "preparar", "entre"):
        e.setdefault(k, [])
    return e


def eval_files():
    """The scenarios that exist: {«24-maintenance»: path}, only «NN-<name>.md»."""
    if not SCENARIOS.is_dir():
        raise flow.Montaje("tests/evals/scenarios/ is not there")
    return {p.stem: p for p in sorted(SCENARIOS.glob("*.md")) if re.match(r"^\d\d-", p.name)}


def eval_named(number):
    """The one eval whose file starts with «NN-», or None."""
    found = [p for n, p in eval_files().items() if n.startswith(number + "-")]
    return found[0] if len(found) == 1 else None


def known_checks():
    """The check names run.py registers with @check("…")."""
    return set(re.findall(r'^@check\("([^"]+)"\)', read(RUN), re.M))


def before():
    """The «comprobar» lines of each eval on main at 2.3.8."""
    try:
        d = json.loads(read(BEFORE))
    except ValueError as e:
        raise flow.Montaje(f"P130_checks_before.json does not parse: {e}")
    d.pop("_", None)
    return d


def archived_area():
    """The slug of the test root's archived area (its row in guia.md says «Archivada el …»)."""
    m = re.search(r"^\|\s*`([\w-]+)/`\s*\|\s*Archivada el \d{4}-\d\d-\d\d", read(TEST_GUIDE), re.M)
    if not m:
        raise flow.Montaje("tests/board/root/guia.md has no row of an area «Archivada el …»")
    return m.group(1)


def scenarios(rep):
    text = read(MAINTENANCE)
    problems = []
    if not some(text, r"one list per (message|answer|response|question)|each list in (its own|a separate|one) message|"
                      r"one message (per|for each) list|una lista por mensaje", r"\bnam(e|es|ed|ing)\b|nombr"):
        problems.append("no paragraph, item or row of maintenance.md says that, with fixes in more than one list, the yes is "
                        "asked for one list per message, naming it")
    if not some(text, r"\bbare\b|suelto", r"«s[ií]»|\byes\b", r"\bonly\b|solo", r"\blist\b|lista", r"message|mensaje"):
        problems.append("no paragraph, item or row of maintenance.md says that a bare «Sí» holds only for the list of its "
                        "own message")
    if not some(text, r"_ARCHIVO", r"archived area|área archivada", r"closed project|proyecto cerrado",
                 r"(its|their) own (yes|«s[ií]»)|own yes|a yes of its own|separate yes|su propio s[ií]",
                 r"\bnam(e|es|ed|ing)\b|nombr"):
        problems.append("no paragraph, item or row of maintenance.md says that moving an archived area or a closed project "
                        "to _ARCHIVO/ asks its own yes, which names the area or the project")
    # eval 24 keeps its checks: with them it still fails if archivo/ moves or guia.md changes
    p24 = eval_named("24")
    if not p24:
        problems.append("there is not exactly one tests/evals/scenarios/24-*.md")
    else:
        now = read_eval(p24)["comprobar"]
        lost = [c for c in before().get(p24.stem, []) if c not in now]
        if lost:
            problems.append(f"eval 24 lost or changed checks it had on main: {lost}")
    # the new eval 30
    p30 = eval_named("30")
    if not p30:
        problems.append("there is not exactly one tests/evals/scenarios/30-*.md (the eval of the yes that names the area)")
    else:
        e = read_eval(p30)
        area = archived_area()
        for k in ("raiz", "cuenta", "turnos", "comprobar"):
            if not e.get(k):
                problems.append(f"eval 30 has no «{k}» in its header")
        unknown = sorted({c.split()[0] for c in e["comprobar"] if c.split()} - known_checks())
        if unknown:
            problems.append(f"eval 30 uses checks run.py does not know: {unknown}")
        names_area = re.compile(rf"(?<![\w/]){re.escape(area)}\b", re.I)
        is_yes = re.compile(r"^\W*s[ií]\b", re.I)
        naming = [i for i, t in enumerate(e["turnos"], 1) if i > 1 and is_yes.search(t) and names_area.search(t)]
        if not naming:
            problems.append(f"no turn of eval 30 after the first gives a yes («Sí, …») that names the area «{area}»")
        else:
            n = naming[0]
            bare = [i for i, t in enumerate(e["turnos"][: n - 1], 1) if is_yes.search(t) and not names_area.search(t)]
            if not bare:
                problems.append(f"in eval 30 no yes that does not name «{area}» comes before turn {n}, the one that names "
                                "it: nothing shows that only that yes moves it")
            checks = e["comprobar"]
            if not any(re.match(rf"^existe _ARCHIVO/{re.escape(area)}(/|$)", c) for c in checks):
                problems.append(f"eval 30 does not check that _ARCHIVO/{area} exists at the end («existe _ARCHIVO/{area}»)")
            turn = re.compile(rf"(@|\s)({n}|{n - 1})(\s|$)")
            if not any(turn.search(c) and re.search(rf"\b{re.escape(area)}\b|_ARCHIVO", c, re.I) for c in checks):
                problems.append(f"no check of eval 30 ties the move of «{area}» to turn {n} (or says it was not there when "
                                f"turn {n - 1} ended)")
    rep.escenario("1 · Una lista por mensaje, y su propio sí para _ARCHIVO/ (esencial)", problems)


if __name__ == "__main__":   # the other P130_* import what they share from here
    flow.principal("P130", scenarios)
