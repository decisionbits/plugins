#!/usr/bin/env python3
"""P93 · The two lines (esencial) (scenarios 21 to 23 of `taller/escenarios-P92-P93.md`, with the row «Al unir» of the
kit's template, approved by Juanjo Jiménez-Alfaro on 2026-12-06 after consulting Fable (decisionbits-product/plugin#2026-12-06-8)).

21. The two lines (esencial). The section «Protecciones del repositorio» opens, before the repositories, with «Antes de
    tu sí se prueba en: …» (row «Dónde corre») and «Cuando aceptas: …» (row «Al unir»). They are read only from the
    table «Verificación» of `configuracion.md`, by their exact name, and shown as written, as text.

From three places:
- the reader, pure Python: context_core.dev_view.configuration_verification(text) over the kit's template with both rows
  filled gives {"donde_corre": <the cell>, "al_unir": <the cell>}; a row «Dónde corre» in another section of the file is
  not read;
- the board's generator over P61's sample root, with «Configuración de repositorios» pointing at that file: in
  desarrollo/ventas--portal.json, «verificacion» carries the same;
- the page, as P93_board_shows_protections.py runs it, with «verificacion» given: the section has an element
  data-linea="prueba" and one data-linea="al-unir", both before the first data-repo, which say «Antes de tu sí se prueba
  en: <the cell>» and «Cuando aceptas: <the cell>», without data-aviso; a cell with «<script>» or a link is escaped.
Changed in 2.3.0 (P110, approved by Juanjo Jiménez-Alfaro on 2026-12-08 with the table of changes to P93): before, the
two lines opened «Protecciones del repositorio», before the repositories, as data-linea="prueba" and "al-unir"; after,
they come out in «Cómo se hace» (data-col="como") of step 5 and step 6 of «Cómo se trabaja», each with its label and
the cell as written, without data-aviso and escaped. The reader and the generator are checked as before.
Usage, from the repository root: python3 -I tests/acceptance/P93_verification_lines.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import P93_board_reads_configuration as C  # noqa: E402  (the configuration made from the template)
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section)
import json, re  # noqa: E402

WHERE = "La candidata instalada en una raíz de prueba"
ON_MERGE = "Se publica sola: al unir la versión, el plugin llega a todos los que lo usan"
WANT = {"donde_corre": WHERE, "al_unir": ON_MERGE}
LINES = (("prueba", "Antes de tu sí se prueba en:"), ("al-unir", "Cuando aceptas:"))


def with_rows(text, where=WHERE, on_merge=ON_MERGE):
    """The configuration with the rows «Dónde corre» and «Al unir» of «Verificación» filled in; «Al unir» is added after
    «Dónde corre» when the template does not have it."""
    out, seen = [], False
    for l in text.split("\n"):
        if l.startswith("| Dónde corre |"):
            l = f"| Dónde corre | {where} |"
            out.append(l)
            if "| Al unir |" not in text:
                out.append(f"| Al unir | {on_merge} |")
            seen = True
            continue
        if l.startswith("| Al unir |"):
            l = f"| Al unir | {on_merge} |"
        out.append(l)
    if not seen:
        raise flow.Montaje("the configuration template has no row «Dónde corre» in «Verificación»")
    return "\n".join(out)


def dv_with_verification(v):
    dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": "al día"}],
                   config={"muestra/portal": S.CONFIG["muestra/portal"]})
    dv["verificacion"] = v
    return dv


STEP_OF = {"prueba": "5", "al-unir": "6"}   # 2.3.0 (P110): each line is in «Cómo se hace» of its step


def lines_of(sec, problems):
    """{key: (the element's HTML, where it starts)} of the two lines, with what is missing in problems."""
    out = {}
    for key, _ in LINES:
        row, at = S.element(sec, "data-paso", STEP_OF[key])
        el, at2 = S.element(row, "data-col", "como") if at >= 0 else ("", -1)
        if at2 < 0:
            problems.append(f"«{S.STEPS}» has no «Cómo se hace» (data-col=\"como\") in step {STEP_OF[key]}")
        else:
            out[key] = (el, at + at2)
    return out


def scenarios(inf):
    problems = []
    text = with_rows(C.configuration())
    # a row «Dónde corre» outside «Verificación», which must not be read
    decoy = text.replace("## Plataforma", "## Notas\n\n| | |\n|---|---|\n| Dónde corre | otro sitio |\n\n## Plataforma", 1)
    f = V.reader("configuration_verification", problems)
    if f is not None:
        for what, t in (("the file", text), ("the file with a decoy row before «Verificación»", decoy)):
            got = V.call(f, [t], problems, f"configuration_verification({what})")
            if got is not None and got != WANT:
                problems.append(f"configuration_verification({what}) gives {json.dumps(got, ensure_ascii=False, default=str)[:240]}, not {json.dumps(WANT, ensure_ascii=False)}")
    r = P61.root([(P05.PROYECTO_MD, "Configuración de repositorios: por crear", f"Configuración de repositorios: {C.CONFIG_PATH}")],
                 files={C.CONFIG_PATH: text})
    d = P61.development_data(*P61.generate_in(r), problems)
    if d is not None and d.get("verificacion") != WANT:
        problems.append(f"the generator's verificacion is {json.dumps(d.get('verificacion'), ensure_ascii=False)[:240]}, not {json.dumps(WANT, ensure_ascii=False)}")
    h, sec = S.section(dv_with_verification(dict(WANT)), problems)
    if sec is not None:
        got = lines_of(sec, problems)
        for (key, label), value in zip(LINES, (WHERE, ON_MERGE)):
            if key not in got:
                continue
            el, at = got[key]
            t = re.sub(r"\s+", " ", P59.text_of(el))
            if f"{label} {value}" not in t:
                problems.append(f"the line {key} does not say «{label} {value}»: «{t[:200]}»")
            if S.warned(el):
                problems.append(f"the line {key}, written, is marked as a warning")
    bad = {"donde_corre": "<script>alert(1)</script>", "al_unir": '<a href="https://malo.test/">se publica</a>'}
    h, sec = S.section(dv_with_verification(bad), problems)
    if sec is not None:
        for b, what in (("<script", "a <script>"), ('<a href="https://malo.test', "a link")):
            if b in sec:
                problems.append(f"«{S.STEPS}» carries {what} from «Verificación», not escaped")
    inf.escenario("The two lines (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
