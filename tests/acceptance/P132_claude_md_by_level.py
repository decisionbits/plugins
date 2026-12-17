#!/usr/bin/env python3
"""P132 · El `CLAUDE.md` del kit por nivel · scenarios 1 to 8, against the template's text and the follow-up.

Approved by Juanjo Jiménez-Alfaro on 2026-12-16 with decision decisionbits-product/plugin#2026-12-16, in
decisionbits-product/plugin/taller/escenarios-F26.md. Given `templates/claude-md.md`:

1. (esencial) «How it is tested» says the repository's own CI follows the same levels: in a draft, the cheap checks
   (version, dependency audit, secrets, typecheck and lint); ready and main, everything.
2. (esencial) Before marking ready, the session runs the whole suite and every active piece, and pastes their summary
   lines in the pull request.
3. A piece's tests commit goes alone, so the red shows, and the other pushes are batched.
4. The verification is added as a comment, not by editing the description, because editing it runs «ready» again.
5. (esencial) With main red (the issue open), only a fix or a revert merges, and no deploy is approved until main is
   green again.
6. (esencial) Only a commit whose main run is green is deployed, and a commit another push left without a run gets one
   by re-running its cancelled run.
7. (esencial) An expensive preparation (a database with data, a migrated database) is built once per run and restored
   for each test, with a check after each restore and a switch to turn it off; that narrows a check, so its pull
   request says what guarantee it gave, what gives it now and the gap whoever accepts accepts.
8. When the follow-up compares a repository's `CLAUDE.md`, one without these rules comes out as «anteriores», and the
   development skill proposes updating it in the next pull request, as today with other rules.

How: 1 to 7 read the template's ```markdown block: its paragraph «**Tests by level**» (or «**Pruebas por nivel**», a
Spanish repository's) and its cell «How it is tested», which points to it; each scenario is a set of terms that must
all be in the paragraph, case and accents aside. 8 runs the follow-up's own reading of the rules (follow_up.read_kit,
as P119 loads follow_up.py) on the template's CLAUDE.md with and without that paragraph, against the template's control.
Usage, from the repository root: python3 -I tests/acceptance/P132_claude_md_by_level.py (0 passes, 1 fails, 2 not set
up).
"""
import importlib.util, pathlib, re, sys, unicodedata

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

DEV = flow.RAIZ / "plugins" / "decisionbits-local" / "skills" / "development"
TEMPLATE = DEV / "templates" / "claude-md.md"
FOLLOW_UP = DEV / "follow_up.py"
HEAD = re.compile(r"^\*\*(Tests by level|Pruebas por nivel)\b")


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def block():
    if not TEMPLATE.is_file():
        raise flow.Montaje(f"the CLAUDE.md template is not at {TEMPLATE}")
    m = re.search(r"```markdown\n(.*?)\n```", TEMPLATE.read_text(encoding="utf-8"), re.S)
    if not m:
        raise flow.Montaje("the CLAUDE.md template has no ```markdown block")
    return m.group(1) + "\n"


def paragraph(b):
    """The paragraph «**Tests by level**» with its list, up to the next blank line followed by a non-list line."""
    ls = b.split("\n")
    for i, l in enumerate(ls):
        if HEAD.match(l):
            out = [l]
            for m in ls[i + 1:]:
                if not m.strip() or m.startswith("**") or m.startswith("#"):
                    break
                out.append(m)
            return "\n".join(out)
    return None


def missing(text, *terms):
    """The terms (regexes over the folded text) that are not there."""
    f = fold(text)
    return [t for t in terms if not re.search(t, f)]


def without_paragraph(b):
    ls, out, skip = b.split("\n"), [], False
    for l in ls:
        if HEAD.match(l):
            skip = True
            continue
        if skip and (not l.strip() or l.startswith("**") or l.startswith("#")):
            skip = False
        if not skip:
            out.append(l)
    return "\n".join(out)


def scenarios(inf):
    b = block()
    par = paragraph(b)
    checks = [
        ("1 · The CI follows the levels: cheap in a draft, everything ready and on main (esencial)",
         [r"draft", r"version", r"audit", r"secret", r"typecheck", r"lint", r"ready", r"\bmain\b", r"everything|all of"]),
        ("2 · Before marking ready, the whole suite and every active piece, with their summary lines (esencial)",
         [r"before marking (it )?ready", r"whole suite|entire suite", r"every active piece|all active pieces",
          r"summary lines?"]),
        ("3 · The tests commit goes alone, the other pushes batched",
         [r"tests?['’]? commit|commit (with|of) (a piece's |the )?tests", r"\balone\b", r"batch"]),
        ("4 · The verification as a comment, not editing the description",
         [r"verification", r"comment", r"description", r"\bready\b"]),
        ("5 · Main red: only a fix or a revert merges, no deploy (esencial)",
         [r"\bissue\b", r"fix or a revert|fix or revert", r"no deploy|deploy.*(not|no|never).*approv|approv.*no deploy"]),
        ("6 · Deploy only from a green main run; re-run a cancelled run (esencial)",
         [r"deploy", r"green", r"re-?run", r"cancel"]),
        ("7 · An expensive preparation once per run, restored, checked, with a switch, and its gap said (esencial)",
         [r"once per run|once a run", r"restor", r"check after|checked after|after each restor", r"switch",
          r"guarantee", r"gap"]),
    ]
    tested = None
    for l in b.split("\n"):
        if l.startswith("| How it is tested |"):
            tested = l
    for title, terms in checks:
        p = []
        if par is None:
            p.append("the template has no paragraph «**Tests by level**»")
        else:
            p += [f"the paragraph does not say «{t}»" for t in missing(par, *terms)]
        if title.startswith("1 ") and (tested is None or "level" not in fold(tested)):
            p.append("the cell «How it is tested» does not point to the levels")
        inf.escenario(title, p)

    # 8 · the follow-up reads a CLAUDE.md without these rules as «anteriores»
    p = []
    if not FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {FOLLOW_UP}")
    spec = importlib.util.spec_from_file_location("follow_up_p132", FOLLOW_UP)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    control = flow.YML.read_text(encoding="utf-8")
    with_rules = mod.read_kit(b, control)
    older = mod.read_kit(without_paragraph(b), control)
    spanish = mod.read_kit(without_paragraph(b) + "\n**Pruebas por nivel** (kit 2.4). En borrador, lo barato.\n", control)
    if par is None:
        p.append("the template has no paragraph «**Tests by level**» to compare with")
    elif with_rules != "al día":
        p.append(f"the template's own CLAUDE.md reads «{with_rules}», not «al día»")
    if older != "anteriores":
        p.append(f"a CLAUDE.md without «**Tests by level**» reads «{older}», not «anteriores»")
    if par is not None and spanish != "al día":
        p.append(f"a CLAUDE.md with «**Pruebas por nivel**» reads «{spanish}», not «al día»")
    inf.escenario("8 · The follow-up reads a CLAUDE.md without these rules as «anteriores»", p)


if __name__ == "__main__":
    flow.principal("P132", scenarios)
