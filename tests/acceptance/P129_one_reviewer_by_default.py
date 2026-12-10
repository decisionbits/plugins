#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 1 (esencial): un revisor con la lente de errores por defecto.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

1. (esencial) Dado un pull request que no toca nada delicado y no cierra una fase (aunque sea una versión), cuando la
   sesión dimensiona la revisión, entonces propone un revisor con la lente de errores, que también pregunta qué sobra
   frente al objetivo.

How (the text of the skill, since what a model does with it is not run here, as P90 and P125): in the section «Step 1»
of `skills/review/SKILL.md`, one paragraph, list item or table row says one reviewer («one»), the errors lens, that it
also asks what is left over («left over» or «sobra»), that this holds for a version too («version»), and that it is the
default or the case that touches nothing delicate and closes no phase.

This file also holds what the other P129_* files share: where the texts are, how a text is cut into units (paragraphs,
list items and table rows) and the grammar of the line «Review:» (scenario 8).
Usage, from the repository root: python3 -I tests/acceptance/P129_one_reviewer_by_default.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SKILL = PLUGIN / "skills" / "review" / "SKILL.md"
TEMPLATE = PLUGIN / "skills" / "development" / "templates" / "claude-md.md"
CLAUDE_MD = REPO / "CLAUDE.md"
CONTRIBUTING = REPO / "CONTRIBUTING.md"
REVIEW_YML = REPO / ".github" / "workflows" / "review.yml"

# what this repository's «Delicado» row lists, exactly (the definitions of the approved scenarios)
DELICATE = ("hooks/", "skills/session/permissions.py", "verify.sh", "skills/development/templates/",
            "lib/context_core/", ".github/workflows/", "tests/acceptance/run.py", "tests/acceptance/flow.py",
            "tests/acceptance/test_control.py", ".claude-plugin/plugin.json")

# «Cierra una fase»: the pull request of the version that resolves the last piece of a phase of the plan
CLOSES = r"clos\w*[^.|]{0,30}\bphase|last piece|phase'?s? last"
THREE = r"\bthree\b|errors, risks\b[^|]{0,80}\bobjective"

# scenario 8: «Review: <model>, <lens>[ (<reason>)]: <N blocked | nothing blocks>; <lens> …[; fixed in <commit>]»
LENS = r"(?:errors|risks|objective|efficiency)(?: \([^()]+\))?: (?:\d+ blocked|nothing blocks)"
REVIEW_LINE = re.compile(rf"Review: [^,;:()]+, {LENS}(?:; {LENS})*(?:; fixed in [0-9a-f]{{7,40}})?")
APPROVED_EXAMPLES = ("Review: Opus 5.5, errors: 1 blocked; risks (hooks/guard.sh): nothing blocks; fixed in 3f2a1c0",
                     "Review: Opus 5.5, errors (nothing delicate, no phase closed): nothing blocks")


def read(p):
    if not p.is_file():
        raise flow.Montaje(f"{p.relative_to(REPO)} is not there")
    return p.read_text(encoding="utf-8")


def section(text, heading):
    """From a line «## <heading>…» to the next «## »; empty if there is none."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*$(.*?)(?=^## |\Z)", text or "", re.M | re.S)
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
    """Whether every pattern appears within «span» characters of one of the first one's matches (as P89's near())."""
    for m in re.finditer(patterns[0], text or "", re.I | re.S):
        w = text[max(0, m.start() - span): m.end() + span]
        if all(re.search(p, w, re.I | re.S) for p in patterns[1:]):
            return True
    return False


def step1():
    s = section(read(SKILL), "Step 1")
    if not s:
        raise flow.Montaje("skills/review/SKILL.md has no section «## Step 1»")
    return s


def row(text, name):
    """The cell of the row «| <name> | … |» of a CLAUDE.md table, or None."""
    m = re.search(rf"^\| {re.escape(name)} \|(.*)\|\s*$", text or "", re.M)
    return m.group(1).strip() if m else None


def says_three_for_a_version(text):
    """The units that still give three lenses (or errors, risks and objective) for a version as such."""
    return [u for u in units(text)
            if re.search(r"\b(for|per|each|every|any) (a )?version\b|\ba version or (a )?phase\b|\bversion or phase\b", u, re.I)
            and re.search(THREE, u, re.I)]


def scenarios(rep):
    s = step1()
    problems = []
    if not some(s, r"\bone\b", r"errors", r"left over|leftover|sobra", r"\bversion",
                r"default|anything else|nothing delicate|not delicate|no phase|not clos\w* a phase|closes no phase"):
        problems.append("no paragraph or row of «Step 1» of skills/review/SKILL.md says that a pull request that touches "
                        "nothing delicate and closes no phase, a version too, gets one reviewer with the errors lens that "
                        "also asks what is left over against the objective")
    rep.escenario("1 · Un revisor con la lente de errores por defecto (esencial)", problems)


if __name__ == "__main__":   # the other P129_* import what they share from here
    flow.principal("P129", scenarios)
