#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 8 (esencial): una sola forma para la línea «Review:».

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

8. (esencial) Dada cualquier revisión de un pull request, cuando la sesión escribe su línea «Review:», entonces sigue una
   sola forma: `Review: <modelo>, <lente>[ (<motivo>)]: <N blocked | nothing blocks>; <lente> …[; fixed in <commit>]`,
   por ejemplo «Review: Opus 5.5, errors: 1 blocked; risks (hooks/guard.sh): nothing blocks; fixed in 3f2a1c0». Con una
   sola lente, el motivo va entre paréntesis tras la lente: «errors (nothing delicate, no phase closed)». `review.yml`
   sigue comprobando solo que la línea esté. Nada la lee con un script: medir de nuevo tras diez versiones lo hace la
   sesión del proyecto, a mano, y se apunta en «Siguientes pasos».

How (the text of the skill, its examples against the grammar, and the workflow): in «Step 4» of
`skills/review/SKILL.md`, from «Where the result goes» to the next section, the form is written with its placeholders
(«Review: <», «blocked», «nothing blocks», «fixed in»); every line that starts with «Review:» there matches the grammar
(REVIEW_LINE of P129_one_reviewer_by_default.py, which the two approved examples match), there are at least two, one with
two or more lenses and one with a single lens and its reason in parentheses. `.github/workflows/review.yml` still asks
only for the line («(review|revisi(ó|o)n)», the same grep as today), and no script of the plugin or of `scripts/`
(.py, .sh, .js, .html) reads «blocked» or «nothing blocks».
Usage, from the repository root: python3 -I tests/acceptance/P129_one_review_line.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402


def scenarios(rep):
    for ex in R.APPROVED_EXAMPLES:   # the grammar itself must take the approved examples
        if not R.REVIEW_LINE.fullmatch(ex):
            raise flow.Montaje(f"the test's grammar does not take the approved example «{ex}»")
    step4 = R.section(R.read(R.SKILL), "Step 4")
    if not step4:
        raise flow.Montaje("skills/review/SKILL.md has no section «## Step 4»")
    problems = []
    i = step4.find("Where the result goes")
    part = step4[i:] if i >= 0 else ""
    if not part:
        problems.append("«Step 4» has no «Where the result goes»")
    if not R.near(part, r"Review: <", r"blocked", r"nothing blocks", r"fixed in"):
        problems.append("«Where the result goes» does not write the form «Review: <model>, <lens>[ (<reason>)]: <N blocked | "
                        "nothing blocks>; …[; fixed in <commit>]»")
    lines = [l.strip().strip("`").strip() for l in part.split("\n") if l.strip().strip("`").startswith("Review: ")]
    examples = [l for l in lines if "<" not in l]
    bad = [l for l in examples if not R.REVIEW_LINE.fullmatch(l)]
    if bad:
        problems.append("these examples do not follow the form: " + " | ".join(bad))
    if len(examples) < 2:
        problems.append(f"«Where the result goes» has {len(examples)} examples of the line, not two or more")
    good = [l for l in examples if R.REVIEW_LINE.fullmatch(l)]
    if not any(l.count(": ") >= 3 for l in good):
        problems.append("no example has two or more lenses")
    if not any(l.count(": ") == 2 and re.search(r", \w+ \([^()]+\): ", l) for l in good):
        problems.append("no example has a single lens with its reason in parentheses after it")
    yml = R.read(R.REVIEW_YML)
    if "(review|revisi(ó|o)n)" not in yml:
        problems.append("review.yml no longer asks for the line with the same grep «(review|revisi(ó|o)n)»")
    readers = []
    for base in (R.PLUGIN, R.REPO / "scripts"):
        for f in sorted(base.rglob("*")):
            if f.suffix in (".py", ".sh", ".js", ".html") and f.is_file():
                if re.search(r"nothing blocks|\\d\+ ?blocked", f.read_text(encoding="utf-8", errors="replace")):
                    readers.append(str(f.relative_to(R.REPO)))
    if readers:
        problems.append("a script reads the line «Review:»: " + ", ".join(readers))
    rep.escenario("8 · Una sola forma para la línea «Review:» (esencial)", problems)

if __name__ == "__main__":
    flow.principal("P129", scenarios)
