#!/usr/bin/env python3
"""P117 · El cierre, partido en dos · scenarios 4 to 6.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

4. Una sola fuente, partida (esencial). `close.md` queda con lo que usa un cierre normal [...]. Lo raro pasa a
   `close-raro.md`: rotación, mover a `_ARCHIVO`, copias en conflicto, cerrar o reabrir el proyecto y el Estatus del
   área. Nada se duplica; un test comprueba que cada sección de hoy está en uno de los dos, y el tamaño de `close.md`.
5. Lo raro se carga cuando toca. Lo que la sesión sabe antes de escribir (cerrar o reabrir el proyecto, «otros», una
   copia en conflicto avisada en la apertura, el Estatus del área pedido) carga `close-raro.md` antes de `close.py`. Lo
   que se sabe al escribir (`rotados`, `mover`) lo carga después de escribir y antes de devolver.
6. La tarjeta del cierre (esencial). Dado un cierre en un hilo, entonces se pone una tarjeta nueva (no la de la apertura)
   con la llamada que sigue al sí, o con la primera si no hay sí: primer paso hecho «Decisionbits · TuOpinas · cerrando
   decisionbits-product/plugin», y «Preparando el registro», «Escribiendo en la carpeta», «Actualizando el seguimiento»
   (solo si toca, P119) y «Listo». «Listo» solo con todo en «written»; con un error de `close.py` (salidas 1 o 6) o un
   rechazo que no se resuelve, el paso queda sin marcar y la respuesta lo dice. Una decisión a media sesión no lleva
   tarjeta.

How: over the two texts. Each section heading close.md had in 2.3.4 (SECTIONS below) is a heading or a bold lead-in of
exactly one of the two files, and the rare ones (RARE) are in close-raro.md and not in close.md (step 7 keeps one sentence in close.md, so the close still has seven steps, P55; its detail is «Rotation, in detail»); no paragraph of 120
characters or more is in both; what a normal close loads weighs at most CAP bytes: in 2.3.4, close.md (40,556) and writing.md (37,240), 77,796; now
close.md alone, which carries what the close needs of writing.md and does not ask to load it, at most half of that. close.md says when close-raro.md is
loaded, and session/SKILL.md names the new annex. The card is text Claude follows: close.md carries its title and steps
word for word and the rules around them.

Usage, from the repository root: python3 -I tests/acceptance/P117_close_split.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402

SESSION = D.SESSION
BEFORE = 40556 + 37240   # what a normal close loaded in 2.3.4: close.md and writing.md (installed plugin 2.3.4)
CAP = BEFORE // 2         # 2.3.5: close.md alone, at most half of it
SECTIONS = ("What is registered as a decision", "A decision, as soon as it is confirmed", "Close the session",
            "Back to the folder", "What I answer at the end", "Close the project", "What I never do at closing",
            "Example of a decision halfway through a session", "Example of a close", "Out of view, after returning",
            "Copies in conflict", "7. Rotation", "Rotation, in detail")
RARE = ("Close the project", "Out of view, after returning", "Copies in conflict", "Rotation, in detail")
STEPS = ("Preparando el registro", "Escribiendo en la carpeta", "Actualizando el seguimiento", "Listo")
TITLE = re.compile(r"Decisionbits · <[^<>]*organi[sz]a[^<>]*> · cerrando <[^<>]*>")


def heads(text):
    return {m.strip() for m in re.findall(r"^#+ (.+)$", text, re.M)} | \
           {m.strip().rstrip(".") for m in re.findall(r"\*\*([^*\n]{3,80})\*\*", text)}


def paragraphs(text):
    return {p.strip() for p in re.split(r"\n\s*\n", text) if len(p.strip()) >= 120}


def scenarios(rep):
    close = D.read(SESSION / "close.md")
    rare_path = SESSION / "close-raro.md"
    rare = rare_path.read_text(encoding="utf-8") if rare_path.is_file() else ""

    p = []
    if not rare:
        p.append("skills/session/close-raro.md does not exist")
    hc, hr = heads(close), heads(rare)
    for s in SECTIONS:
        n = (s in hc) + (s in hr)
        if n != 1:
            p.append(f"«{s}» is {'in neither file' if n == 0 else 'in both files'}")
    for s in RARE:
        if s in hc:
            p.append(f"«{s}» is still in close.md")
    both = paragraphs(close) & paragraphs(rare)
    if both:
        p.append(f"{len(both)} paragraph(s) are in both files, e.g. «{sorted(both)[0][:80]}…»")
    size = len(close.encode("utf-8"))
    if size > CAP:
        p.append(f"close.md weighs {size} bytes, over {CAP} (half of the {BEFORE} a normal close loaded in 2.3.4)")
    if re.search(r"Load the annex `writing\.md`[^.]*first", close):
        p.append("close.md still asks to load writing.md before every close")
    if not re.search(r"(do|does) not load `writing\.md`", close):
        p.append("close.md does not say a close and a decision do not load writing.md")
    if "close-raro.md" not in D.read(SESSION / "SKILL.md"):
        p.append("session/SKILL.md does not name close-raro.md among the annexes")
    rep.escenario("Una sola fuente, partida (esencial)", p)

    p = []
    if not D.near(close, r"close-raro\.md", r"before[^.]{0,40}close\.py", r"(clos|reopen)\w*[^.]{0,30}project",
                  r"«otros»|\botros\b", r"conflict", r"(area's|area) Estatus|estatus_area"):
        p.append("close.md does not say that closing or reopening the project, «otros», a copy in conflict or the area's "
                 "Estatus load close-raro.md before close.py")
    if not D.near(close, r"close-raro\.md", r"rotados", r"mover", r"after[^.]{0,30}(writ|close\.py)",
                  r"before[^.]{0,30}(return|devolver)"):
        p.append("close.md does not say that «rotados» and «mover» load close-raro.md after writing and before returning")
    rep.escenario("Lo raro se carga cuando toca", p)

    p = []
    if not TITLE.search(close):
        p.append("close.md does not carry the card's title «Decisionbits · <organización> · cerrando <área>/<proyecto>»")
    for s in STEPS:
        if f"«{s}»" not in close:
            p.append(f"close.md does not carry «{s}»")
    if not D.near(close, r"cerrando", r"new card|card of its own", r"not (the )?(one )?(of the )?opening"):
        p.append("close.md does not say the close puts a new card, not the opening's")
    if not D.near(close, r"cerrando", r"first step", r"(already )?(marked )?done"):
        p.append("close.md does not say the title goes as the card's first step, already done")
    if not D.near(close, r"cerrando", r"(call|calls) (that )?follows? the yes|after the yes", r"first (call|one)[^.]{0,40}(no|without) yes"):
        p.append("close.md does not say the card goes with the call after the yes, or with the first one without a yes")
    if not D.near(close, r"«Actualizando el seguimiento»", r"only (when|if)"):
        p.append("close.md does not say «Actualizando el seguimiento» goes only when the follow-up runs")
    if not D.near(close, r"«Listo»", r"«written»|written"):
        p.append("close.md does not say «Listo» only with everything in «written»")
    if not D.near(close, r"cerrando|«Listo»", r"(exits?|salidas?)[^.]{0,20}1[^.]{0,10}6|error", r"(unmarked|not marked|sin marcar)", r"(answer|reply)"):
        p.append("close.md does not say that with an error of close.py the step stays unmarked and the answer says so")
    if not D.near(close, r"cerrando|card", r"(halfway|mid-session|mid session|during the session)", r"(no|without)( a)? card|carries no card"):
        p.append("close.md does not say a decision mid-session carries no card")
    rep.escenario("La tarjeta del cierre (esencial)", p)


if __name__ == "__main__":
    flow.principal("P117", scenarios)
