#!/usr/bin/env python3
"""P109 · El seguimiento lee la verificación · scenario 10 (esencial): la verificación de cada pieza.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»), for version 2.3.0 (F16):

10. La verificación de cada pieza (esencial). Dado el pull request unido de la columna «Pull request» de una pieza,
    cuando corre `follow_up.py`, entonces lee su línea «Verificación:» (también `**Verificación:**`) y la tabla gana,
    al final, la columna «Verificación»: «verificada», «verificada en otro commit» si el commit no es el último de la
    rama, «no pasa · …», «no se pudo verificar · …», o «sin verificación» cuando no la lleva. Con «P106 + P107 · …», la
    misma línea vale para cada pieza. Una pieza sin pull request unido, o técnica, lleva «—». Más de una línea
    distinta, o un texto que no es de los fijos, da «no se entiende», nunca «verificada». Del cuerpo solo se guarda esa
    línea, recortada a 200 caracteres y con «|» como «/».

How it is called: `follow_up.py <raíz> ventas/portal --asked-by "Ana Pérez" --save`, as P93 and P97 run it, over P81's
sample root with a plan of thirteen pieces, against P93's fake GitHub (contents API), whose pull requests list carries
each one's `body` and `head.sha`, and which serves the kit's CLAUDE.md, the kit's control with `ACEPTACION:
tests/acceptance` and a `tests/acceptance/SUMMARY.md` in the kit's form that gives scenarios to every piece but P10.
The pull requests, all merged unless said (the line's commit is seven characters):
- #21 P01, «Verificación: verificada · <its head's first seven>»: «verificada»;
- #22 P02, «**Verificación:** verificada · <another commit>»: «verificada en otro commit»;
- #23 P03, «Verificación: no pasa · 2, 4»: «no pasa · …» with «2, 4»;
- #24 P04, «Verificación: no se pudo verificar · H1»: «no se pudo verificar · …» with «H1»;
- #25 P05, a body without the line: «sin verificación»;
- #26 «P06 + P07 · 2.3.0», «Verificación: verificada · <its head>»: «verificada» for both;
- #27 P08, open with a «verificada» line: «—» (no merged pull request); P09 has none: «—»;
- #28 P10, without the line, a piece the summary gives no scenario (technical): «—»;
- #29 P11, two different lines: since 2.3.6 (P123) the last one counts, «no pasa · 3» (narrowed with the yes of Juanjo
  Jiménez-Alfaro, 2026-12-10: before, «no se entiende»); #30 P12, «Verificación: verificada por Ana»: «no se entiende»;
- #31 P13, a body with other text («SECRETO-DEL-CUERPO») and a line of 300 characters with a «|»: its cell starts
  «no se pudo verificar · el entorno / de prueba», has at most 200 characters and not the line's end («MARCA-FINAL»),
  and the saved file has nothing else of the body.
The saved entry exits with 0; its table's header is today's five columns with «Verificación» after them, and every
row has its six cells. «Técnica» is read as a piece to which the repository's summary, read in the kit's form, gives
no approved scenario («Escenarios» «—»).

This file also holds what the other P109_* files share: the plan, the pull requests, the fake GitHub's routes, how
follow_up.py is run and how the column and the blocks of the entry are read.
Usage, from the repository root: python3 -I tests/acceptance/P109_verification_of_each_piece.py (0 passes, 1 fails, 2
could not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the sample root, how follow_up.py is run)
import P92_follow_up_writes_version as V  # noqa: E402  (how the pieces' table is read; dev_view inside the test)
import P93_follow_up_reads_rules as K  # noqa: E402  (the fake GitHub with contents, the kit's files)
import P97_finds_the_summary as S  # noqa: E402  (the control with its folder, a summary table, the newest entry)
import P108_the_cited_gap_is_checked as C  # noqa: E402  (the configuration with «Huecos aceptados», the dates)

REPOSITORY = G.REPOSITORY
HEADER = ["Pieza", "Estado", "Pull request", "Versión", "Escenarios", "Verificación"]
NONE = "—"
NAMES = ["Lista", "Precios", "Pedido", "Pago", "Envío", "Cupones", "Favoritos", "Carrito", "Historial", "Ajustes",
         "Reseñas", "Mapa", "Avisos"]
PIECES = [f"P{i:02d}" for i in range(1, 14)]
TECHNICAL = "P10"
PLAN = ("---\nestado: vigente\nactualizado: 2026-11-20\n---\n\n# Plan\n\n## Fases\n"
        "| Fase | Qué podrá hacer quién | Versión | Listo cuando |\n|---|---|---|---|\n"
        "| F1 · Tienda | comprar | 2.3.0 | se compra |\n\n## Piezas\n| Pieza | Fase | Qué entrega |\n|---|---|---|\n"
        + "".join(f"| {p} · {n} | F1 | {n.lower()} |\n" for p, n in zip(PIECES, NAMES)))
SUMMARY = "# Pruebas de aceptación\n\n" + "".join(
    f"## {p} · {n}\n\n" + S.table([f"Se ve {n.lower()} (esencial)", f"{n} sin datos"], "| Título | Situación | Qué pasa |") + "\n"
    for p, n in zip(PIECES, NAMES) if p != TECHNICAL)


def sha(seed):
    return (seed * 40)[:40]


def pull(n, title, body, head, merged="2026-11-24T10:00:00Z", state="closed"):
    """A pull request as GitHub's list gives it, with its body and its branch's last commit."""
    p = G.pr(n, title, merged if state == "closed" else None, state=state)
    p.update(body=body, head={"sha": head, "ref": f"rama-{n}"}, base={"ref": "main"},
             created_at=(merged or "2026-11-24T10:00:00Z") if state == "closed" else "2026-11-26T10:00:00Z")
    return p


LONG = "Verificación: no se pudo verificar · el entorno | de prueba " + "no respondía " * 20 + "MARCA-FINAL"
PULLS = [pull(21, "P01 · Lista · 2.3.0", "Hecho.\n\nVerificación: verificada · aaaaaaa\n", sha("a")),
         pull(22, "P02 · Precios", "Hecho.\r\n**Verificación:** verificada · bbbbbbb\r\n", sha("c")),
         pull(23, "P03 · Pedido", "Verificación: no pasa · 2, 4\n", sha("d")),
         pull(24, "P04 · Pago", "Review: un revisor\nVerificación: no se pudo verificar · H1\n", sha("e")),
         pull(25, "P05 · Envío", "Review: un revisor, sin hallazgos\n", sha("f")),
         pull(26, "P06 + P07 · 2.3.0", "Verificación: verificada · 2626262\n", sha("26")),
         pull(27, "P08 · Cupones", "Verificación: verificada · 2727272\n", sha("27"), state="open"),
         pull(28, "P10 · Ajustes", "Pieza técnica.\n", sha("28")),
         pull(29, "P11 · Reseñas", "Verificación: verificada · 2929292\nVerificación: no pasa · 3\n", sha("29")),
         pull(30, "P12 · Mapa", "Verificación: verificada por Ana\n", sha("30")),
         pull(31, "P13 · Avisos", "Notas internas: SECRETO-DEL-CUERPO\n\n" + LONG + "\n", sha("31"))]


def routes(pulls, summary=SUMMARY):
    """P93's routes of muestra/portal (the kit's CLAUDE.md and control with ACEPTACION: tests/acceptance, the pull
    requests and who merged each) and the summary of its acceptance folder."""
    merged = {p["number"]: "ana" for p in pulls if p.get("merged_at")}
    r = K.repository(REPOSITORY, K.claude_md(), S.control_in("tests/acceptance"), pulls=list(pulls), merged_by=merged)
    if summary is not None:
        r[f"repos/{REPOSITORY}/contents/tests/acceptance/SUMMARY.md"] = K.contents("tests/acceptance/SUMMARY.md", summary)
    return r


def run(pulls=PULLS, config=None, previous=None, save=True, args=(), files=None):
    """follow_up.py over P81's root with this file's plan (and a configuracion.md if given) against P93's fake GitHub.
    Returns (code, stdout + stderr, root, the follow-up file's text or None)."""
    gh = K.KitGitHub(routes(pulls))
    extra = {"ventas/portal/entregables/plan.md": PLAN}
    if config is not None:
        extra[C.CONFIG] = config
    extra.update(files or {})
    root = G.follow_up_root(previous, extra=extra)
    a = [G.FOLLOW_UP, root, G.PORTAL, "--asked-by", "Ana Pérez"] + (["--save"] if save else []) + list(args)
    if not G.FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {G.FOLLOW_UP.relative_to(G.REPO)}")
    rc, out, err, ran, asked = G.run(a, api=gh.url)
    if ran:
        err += f"\n(a `gh` process was started: «{asked[:120]}»)"
    f = root / G.FOLLOW_UP_PATH
    return rc, out + err, root, (f.read_text(encoding="utf-8") if f.is_file() else None)


def column(problems, what, text):
    """{piece: its «Verificación» cell} of the newest entry's table, or None (said in problems)."""
    head, by_id, rows = V.pieces_table(text)
    if head is None:
        problems.append(f"{what}: the entry has no table «| Pieza | …»: {G.short(text, 300)}")
        return None
    if head != HEADER:
        problems.append(f"{what}: the pieces' table header is «| {' | '.join(head)} |», not «| {' | '.join(HEADER)} |»")
        return None
    bad = [r for r in rows if len(r) != len(HEADER)]
    if bad:
        problems.append(f"{what}: {len(bad)} rows do not have {len(HEADER)} cells: «| {' | '.join(bad[0])[:200]} |»")
    return {pid: (row[5] if len(row) > 5 else None) for pid, row in by_id.items()}


def block(text, heading):
    """The lines of a block «heading» of the newest entry (up to the next «**…**», «## » or the end), or None."""
    e = S.newest(text)
    i = e.find(heading)
    if i < 0:
        return None
    out = []
    for l in e[i + len(heading):].split("\n")[1:]:
        if l.startswith("**") or l.startswith("## "):
            break
        if l.strip():
            out.append(l.rstrip())
    return out


def scenarios(inf):
    problems = []
    rc, out, root, text = run()
    if rc != 0:
        problems.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    col = column(problems, "thirteen pieces", text) if text else None
    if text is None:
        problems.append("follow_up.py --save left no seguimiento.md")
    if col is not None:
        exact = {"P01": "verificada", "P02": "verificada en otro commit", "P05": "sin verificación", "P06": "verificada",
                 "P07": "verificada", "P08": NONE, "P09": NONE, "P10": NONE, "P11": "no pasa · 3", "P12": "no se entiende"}
        for pid, want in exact.items():
            if col.get(pid) != want:
                problems.append(f"{pid}'s «Verificación» is «{col.get(pid)}», not «{want}»")
        for pid, start, inside in (("P03", "no pasa · ", "2, 4"), ("P04", "no se pudo verificar · ", "H1")):
            got = col.get(pid) or ""
            if not got.startswith(start) or inside not in got:
                problems.append(f"{pid}'s «Verificación» is «{got}», not «{start}…» with «{inside}»")
        got = col.get("P13") or ""
        if not got.startswith("no se pudo verificar · el entorno / de prueba"):
            problems.append(f"P13's «Verificación» is «{got[:120]}», not «no se pudo verificar · el entorno / de prueba…» "
                            "(the «|» as «/»)")
        if len(got) > 200 or "MARCA-FINAL" in got:
            problems.append(f"P13's «Verificación» has {len(got)} characters{' and the line’s end' if 'MARCA-FINAL' in got else ''}: "
                            "the line is cut at 200")
        for pid in ("P11", "P12"):
            if (col.get(pid) or "").startswith("verificada"):
                problems.append(f"{pid} reads «verificada» from a line that is not understood")
    if text is not None:
        for leak in ("SECRETO-DEL-CUERPO", "Notas internas", "Review: un revisor", "Pieza técnica", "Hecho."):
            if leak in text:
                problems.append(f"the saved follow-up keeps «{leak}», which is in a body but not in its line «Verificación:»")
    inf.escenario("La verificación de cada pieza (esencial)", problems)


if __name__ == "__main__":   # the other P109_* import what they share from here
    flow.principal("P109", scenarios)
