#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 9: el resumen de los evals cuenta lo que existe y lo que cuesta.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

9. Dados `SUMMARY.md` y `README.md` de los evals, entonces cuentan los 22 escenarios que existen (23 con el 30), no
   nombran los que no existen (10, 11, 14, 16, 19, 20, 27), dan el coste medido (de 0,46 a 5,16 USD por eval; unos 34 USD
   los 22) y sus filas 03, 15 y 18 dicen lo que el diseño de hoy hace.

How (the texts of `tests/evals/SUMMARY.md` and `README.md`, each, against `tests/evals/scenarios/`): the number of
scenarios that exist (the files «NN-<name>.md», 23 with the 30) is said next to «scenarios» (or «escenarios», «evals»),
and no other count of scenarios; each one that exists has its row («| NN |»); none of 10, 11, 14, 16, 19, 20 and 27 (or
any other number that has no file) is named, alone or inside a range («12 to 15»); the cost measured, 0.46 to 5.16 USD
per eval (or with commas) and about 34 USD for the 22, and no longer «between 0.5 and 1.5 USD»; the row 03 says the
area's status is not written (it names the area with a «not», «no», «unchanged» or «as it was», and no longer «the
status of the project and of the area remain»); the row 15 says the close's box does not mention the board (it names
the board with «nothing», «not» or «no», and no longer «its box says so»); the row 18 gives the steps as its scenario
file does, eight, and not eleven.
Usage, from the repository root: python3 -I tests/acceptance/P130_summary_counts.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402

UNITS = r"(?:USD|KB|MB|seconds|segundos|minutes|minutos|hours|horas|days|días|lines|líneas|turns|turnos|calls|llamadas|files|archivos|steps|pasos)"
# a measure, alone or as a range («30 to 90 seconds», «between 0.5 and 1.5 USD»): not a scenario's number
MEASURE = r"\b\d+(?:[.,]\d+)?(?:\s*(?:to|and|a|y|-|–)\s*\d+(?:[.,]\d+)?)?\s*" + UNITS + r"\b"
WORDS = {"eight": 8, "ocho": 8, "eleven": 11, "once": 11, "ten": 10, "diez": 10, "nine": 9, "nueve": 9}
# what is not a scenario's number: dates, versions, money, sizes, times, issue and decision numbers
NOT_A_SCENARIO = r"(?<![\d.\-:/#])(?<!\d,)(\d\d)(?![\d.\-:/%])(?!,\d)(?!\s*(USD|KB|MB|seconds|segundos|minutes|minutos|hours|horas|days|días|lines|líneas|turns|turnos|calls|llamadas|files|archivos)\b)"


def rows(text):
    """{«NN»: row text} of every table row whose first cell is a two-digit number."""
    out = {}
    for l in (text or "").splitlines():
        m = re.match(r"^\s*\|\s*(\d\d)\s*\|", l)
        if m:
            out.setdefault(m.group(1), l)
    return out


def named_numbers(text):
    """Every two-digit number that reads as a scenario's (alone, in a list or as either end of a range), and the numbers
    a range «NN to MM» covers."""
    found = {m.group(1) for m in re.finditer(NOT_A_SCENARIO, text or "")}
    for a, b in re.findall(r"(?<![\d.\-])(\d\d) (?:to|a|al|-|–) (\d\d)(?![\d.])", text or ""):
        found |= {f"{n:02d}" for n in range(int(a), int(b) + 1)}
    return found


def scenarios(rep):
    files = S.eval_files()
    numbers = {n[:2] for n in files}
    count = len(files)
    problems = []
    for name, p in (("SUMMARY.md", S.EVALS_SUMMARY), ("README.md", S.EVALS_README)):
        t = S.read(p)
        said = re.findall(r"\b(\d{1,3}) (?:scenarios|escenarios|evals)\b", t)
        if str(count) not in said:
            problems.append(f"{name} does not say the {count} scenarios that exist («{count} scenarios»)")
        wrong = sorted({n for n in said if n != str(count) and n != "22"})
        if wrong:
            problems.append(f"{name} counts scenarios that are not {count}: {wrong}")
        r = rows(t)
        missing = sorted(numbers - set(r))
        if missing:
            problems.append(f"{name} has no row for the scenarios {missing}")
        prose = re.sub(MEASURE, "", t)
        ghosts = sorted(named_numbers(prose) - numbers)
        ghosts = [g for g in ghosts if 1 <= int(g) <= 39]
        if ghosts:
            problems.append(f"{name} names scenarios that do not exist: {ghosts}")
        if not (re.search(r"0[.,]46", t) and re.search(r"5[.,]16", t) and S.near(t, r"0[.,]46", r"5[.,]16", r"USD")):
            problems.append(f"{name} does not give the cost measured per eval, 0.46 to 5.16 USD")
        if not S.near(t, r"\b34\b", r"USD", r"\b22\b"):
            problems.append(f"{name} does not give the cost of the 22, about 34 USD")
        if re.search(r"0[.,]5 (and|to|y|a) 1[.,]5 USD", t):
            problems.append(f"{name} still gives the old cost, 0.5 to 1.5 USD per scenario")
        # rows 03, 15 and 18, what today's design does
        r03, r15, r18 = r.get("03", ""), r.get("15", ""), r.get("18", "")
        if not r03:
            problems.append(f"{name} has no row 03")
        else:
            if re.search(r"status of the project and of the area remain|the area's `?Estatus`?[^|]{0,20}(rewritten|written)", r03, re.I) \
                    and not re.search(r"\bnot\b|\bno\b|unchanged|as it was|untouched", r03, re.I):
                problems.append(f"the row 03 of {name} still says the area's status is written at the close")
            if not re.search(r"area[^|]{0,80}(\bnot\b|\bno\b|unchanged|as it was|untouched|stays)|(\bnot\b|\bno\b|unchanged|untouched)[^|]{0,80}area", r03, re.I):
                problems.append(f"the row 03 of {name} does not say the area's status is not written at the close")
        if not r15:
            problems.append(f"{name} has no row 15")
        else:
            if re.search(r"its box says so|tells the board", r15, re.I):
                problems.append(f"the row 15 of {name} still says the close tells the board in its box")
            if not re.search(r"board[^|]{0,80}(\bnot\b|\bno\b|nothing)|(\bnot\b|\bno\b|nothing)[^|]{0,80}board", r15, re.I):
                problems.append(f"the row 15 of {name} does not say the close's box does not mention the board")
        if not r18:
            problems.append(f"{name} has no row 18")
        else:
            steps = [WORDS.get(w.lower(), None) if not w.isdigit() else int(w)
                     for w in re.findall(r"\b(\d+|[a-zñ]+) (?:pending )?(?:steps|pasos)\b", r18, re.I)]
            steps = [s for s in steps if s is not None]
            if 8 not in steps or 11 in steps:
                problems.append(f"the row 18 of {name} does not give the eight steps its scenario file says: «{r18.strip()[:160]}»")
    rep.escenario("9 · El resumen de los evals cuenta lo que existe y lo que cuesta", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
