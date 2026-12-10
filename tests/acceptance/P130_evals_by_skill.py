#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 7: la línea «Evals:» nombra los evals de las skills que cambian.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

7. Dada una versión, entonces su línea «Evals:» nombra los evals de las skills que cambia, según una tabla skill → evals
   de `tests/evals/README.md`; un eval que falla bloquea solo por lo que la versión cambia (#2026-12-09-6). Una versión
   que no cambia ninguna skill con evals dice «Evals: ninguno».

How (the text of `tests/evals/README.md`): it has a table whose header's first cell is the skill and another names the
evals; each skill of its first column is a folder of `plugins/decisionbits-local/skills/`, each eval it names exists
(by its number, «NN», or its name, «NN-<name>») and each eval that exists is named in some row. The text says that the
version's «Evals:» line names the evals of the skills it changes, from that table; that a failing eval blocks only if
it fails because of what the version changes, citing #2026-12-09-6; and that a version that changes no skill with evals
says «Evals: ninguno».
Usage, from the repository root: python3 -I tests/acceptance/P130_evals_by_skill.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def skill_table(text):
    """The rows (skill, evals cell) of the first table whose header starts with «Skill» and has a cell with «Eval»."""
    lines = (text or "").splitlines()
    for i, l in enumerate(lines[:-1]):
        if l.lstrip().startswith("|") and re.match(r"^\s*\|[-| :]+\|\s*$", lines[i + 1]):
            head = cells(l)
            if re.search(r"skill", head[0], re.I) and any(re.search(r"eval", h, re.I) for h in head[1:]):
                col = next(j for j, h in enumerate(head) if j and re.search(r"eval", h, re.I))
                rows = []
                for r in lines[i + 2:]:
                    if not r.lstrip().startswith("|"):
                        break
                    c = cells(r)
                    rows.append((c[0].strip("`* "), c[col] if col < len(c) else ""))
                return rows
    return None


def scenarios(rep):
    t = S.read(S.EVALS_README)
    problems = []
    rows = skill_table(t)
    if not rows:
        problems.append("tests/evals/README.md has no table whose header is «Skill | … Evals …»")
    else:
        skills = {p.name for p in (S.PLUGIN / "skills").iterdir() if p.is_dir()}
        files = S.eval_files()
        numbers = {n[:2] for n in files}
        named = set()
        for skill, evals in rows:
            first = (re.findall(r"[\w-]+", skill) or [""])[0].lower()
            if first not in skills:
                problems.append(f"the table names a skill the plugin does not have: «{skill}»")
            for n in re.findall(r"(?<![\d.\-])(\d\d)(?![\d.])", evals):
                named.add(n)
                if n not in numbers:
                    problems.append(f"the row of «{skill}» names eval {n}, which does not exist")
        missing = sorted(numbers - named)
        if missing:
            problems.append(f"the table does not name these evals in any row: {missing}")
    if not S.near(t, r"Evals:", r"skill", r"chang", r"table|tabla"):
        problems.append("README.md does not say that a version's «Evals:» line names the evals of the skills it changes, "
                        "from the table")
    if not S.near(t, r"block", r"\bonly\b", r"(version|it) changes", r"2026-12-09-6"):
        problems.append("README.md no longer says that a failing eval blocks only for what the version changes (#2026-12-09-6)")
    if not S.near(t, r"Evals: ninguno", r"no skill|changes no skill|does not change any skill|ninguna skill|without evals|with no evals"):
        problems.append("README.md does not say that a version that changes no skill with evals says «Evals: ninguno»")
    rep.escenario("7 · La línea «Evals:» nombra los evals de las skills que cambian", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
