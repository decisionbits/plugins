#!/usr/bin/env python3
"""P129 · La revisión, según lo que toca el cambio · scenario 10: la prueba de P114, estrechada.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-4, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (7 objections applied):

10. Dada la prueba de P114, que comprueba que `templates/claude-md.md` es byte a byte el de 2.3.1, entonces se estrecha
    en vez de quitarse, como P111 y P112: devuelve la fila «How it is reviewed» a la de 2.3.1 y compara con su huella,
    de modo que sigue probando que nada más cambió. Se muestra a quien acepta el antes y el después del escenario, del
    docstring y de `SUMMARY.md`.

How: `P114_version_absorbs_them.py` keeps 2.3.1's SHA-256 and has `as_2_3_1(text)`, which puts the row «How it is
reviewed» back as 2.3.1 had it and takes the row «Delicado» out. On 2.3.1's template with a new row «How it is reviewed»
and a row «Delicado», it gives back 2.3.1's bytes; with any other line changed too, it does not. And the template today
is not 2.3.1's byte for byte (its row changed, scenario 9) while `as_2_3_1` of it is: nothing else changed.
Narrowed by P132 (2.4.0, decisionbits-product/plugin#2026-12-16), with the yes of Juanjo Jiménez-Alfaro asked in the
version's pull request: «today» is the template after P114's before_2_4_0() takes out P132's paragraph «**Tests by
level**» and its pointer in «How it is tested»; and a change to another row is still not hidden by as_2_3_1().
Usage, from the repository root: python3 -I tests/acceptance/P129_p114_narrowed.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P129_one_reviewer_by_default as R  # noqa: E402
import re  # noqa: E402

SHA_2_3_1 = "4f568e970e807c24514bfd4cfda1553c1e35ca33d760cf4333b02de24bc1378b"   # templates/claude-md.md at v2.3.1


def scenarios(rep):
    import hashlib
    problems = []
    try:
        import P114_version_absorbs_them as P114
    except Exception as e:   # a test of the folder: if it does not load, this scenario is not met
        P114 = None
        problems.append(f"P114_version_absorbs_them.py does not load: {e!r}")
    narrow = getattr(P114, "as_2_3_1", None)
    old_row = getattr(P114, "ROW_2_3_1", "")
    if P114 is not None and getattr(P114, "TEMPLATE_2_3_1", "") != SHA_2_3_1:
        problems.append("P114 no longer compares with 2.3.1's SHA-256")
    if narrow is None or not old_row.startswith("| How it is reviewed |"):
        problems.append("P114 has no as_2_3_1() nor 2.3.1's row «How it is reviewed» (ROW_2_3_1): it is not narrowed")
    else:
        today = R.read(R.TEMPLATE)
        before = getattr(P114, "before_2_4_0", None)   # 2.4.0, P132: its paragraph and pointer out first
        if before is None:
            problems.append("P114 has no before_2_4_0(): P132's paragraph «**Tests by level**» is not taken out")
        else:
            today = before(today)
        old = re.sub(r"^\| How it is reviewed \|.*$", lambda m: old_row, today, flags=re.M)
        old = re.sub(r"^\| Delicado \|.*\n", "", old, flags=re.M)
        if hashlib.sha256(today.encode("utf-8")).hexdigest() == SHA_2_3_1:
            problems.append("templates/claude-md.md is still 2.3.1's byte for byte: its row «How it is reviewed» has not "
                            "changed to the new rule")
        if hashlib.sha256(old.encode("utf-8")).hexdigest() != SHA_2_3_1:
            problems.append("templates/claude-md.md, with P114's row «How it is reviewed» of 2.3.1 put back and «Delicado» "
                            "taken out, is not 2.3.1's: something else changed, or ROW_2_3_1 is not 2.3.1's row")
        else:   # on 2.3.1's own text: a new row and a «Delicado» row are taken back; any other change is not
            new = re.sub(r"^\| How it is reviewed \|.*$", "| How it is reviewed | By what the change touches. |", old,
                         flags=re.M)
            new = new.replace("| Accepts |", "| Delicado | [paths] |\n| Accepts |", 1)
            if hashlib.sha256(narrow(new).encode("utf-8")).hexdigest() != SHA_2_3_1:
                problems.append("P114's as_2_3_1() does not give back 2.3.1's template from one with a new «How it is "
                                "reviewed» row and a «Delicado» row")
            other = new.replace("| Accepts | [Name Surname] |", "| Accepts | [Name] |", 1)
            if other == new or hashlib.sha256(narrow(other).encode("utf-8")).hexdigest() == SHA_2_3_1:
                problems.append("P114's as_2_3_1() also hides a change to another row: it no longer proves nothing else "
                                "changed")
    rep.escenario("10 · La prueba de P114, estrechada", problems)


if __name__ == "__main__":
    flow.principal("P129", scenarios)
