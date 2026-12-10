#!/usr/bin/env python3
"""P90 · El diseño al día · scenarios 12 (esencial), 13 and 14: what the follow-up says of the design.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, todo», decision card of the thread; decisionbits-product/plugin
#2026-12-09-5), for version 2.3.6 (F22), in decisionbits-product/plugin/taller/escenarios-F22.md:

12. El seguimiento avisa de la línea «Design:» que falta (esencial). Dado un repositorio cuyo `CLAUDE.md` lleva la
    frase de la regla 6 con «Design:», y un PR de pieza unido después del último seguimiento guardado, cuando se hace
    el seguimiento, entonces la entrada lleva un bloque «Diseño» con una línea por PR sin esa línea: «#<n> sin línea
    Design:». Una línea mal escrita da «#<n>: línea Design: no se entiende». No avisan los reverts, los PR «Escenarios
    ·» y «Kit ·», ni los de bots. Sin avisos, no hay bloque «Diseño».
13. Un «changed» sin el diseño al día. Dado un PR unido con «Design: <sección> changed, yes of <Nombre>», cuando el
    `actualizado` de `diseno.md` es anterior al día en que se abrió el PR, entonces el bloque lo dice: «#<n> cambió
    <sección> y el diseño no se ha puesto al día». El mismo día cuenta como al día. Con «Diseño: por crear» en
    `proyecto.md`, el bloque dice una línea: falta el diseño.
14. La arquitectura más vieja que el diseño. Cuando el `actualizado` de `arquitectura.md` es anterior al de
    `diseno.md`, el bloque lo dice en una línea, con la frase que se le pide a Claude («genera la arquitectura de
    <proyecto>»), igual que el aviso del tablero. Sin `arquitectura.md`, o con fechas iguales, no hay línea.

How: as P109_verification_of_each_piece.py runs follow_up.py --save over P81's root (project ventas/portal, «Diseño:
ventas/portal/entregables/diseno.md») against P93's fake GitHub, whose repository serves the kit's CLAUDE.md (its rule 6
names «Design: unchanged»). The block is «**Diseño:**», read up to the next «**…**» heading.
- 12: a previous follow-up dated 2026-11-23; merged after it: #81 «P01 · Lista» without the line, #82 «P02 · Precios»
  with «Design: unchanged», #83 «P03 · Pedido» with «Design: tal vez», #84 «Revert "P01 · Lista"», #85 «Escenarios ·
  P04», #86 «Kit · reglas», #87 «P05 · Envío» by «dependabot[bot]», all without the line; merged before it, #80 «P06 ·
  Cupones» without the line. The block has «#81 sin línea Design:» and «#83: línea Design: no se entiende», and names
  none of #80, #82, #84 to #87. With only #82, no block. With a CLAUDE.md whose rule 6 has no «Design:», #81 does not
  warn.
- 13: diseno.md «actualizado: 2026-11-20»; #91 «P01 · Lista» opened 2026-11-24 with «Design: Reglas changed, yes of
  Ana Pérez»: the block says «#91 cambió Reglas y el diseño no se ha puesto al día»; #92, opened 2026-11-20 (the same
  day) with «Design: Reglas changed, yes of Ana Pérez», gives no line. With «Diseño: por crear» in proyecto.md, a line
  with «falta el diseño».
- 14: diseno.md 2026-11-20 and arquitectura.md 2026-11-10 (beside it): a line with «genera la arquitectura de
  ventas/portal»; with arquitectura.md 2026-11-20, or without it, no such line.
Usage, from the repository root: python3 -I tests/acceptance/P90_design_line.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402
import P109_verification_of_each_piece as B  # noqa: E402

BLOCK = "**Diseño:**"
DESIGN = "ventas/portal/entregables/diseno.md"
ARCH = "ventas/portal/entregables/arquitectura.md"
PREVIOUS = ("---\nestado: vigente\nactualizado: 2026-11-23\n---\n\n# Seguimiento\n\n## 2026-11-23\nPidió: Ana Pérez · desde: —\n\n"
            "| Pieza | Estado | Pull request | Versión | Escenarios | Verificación |\n|---|---|---|---|---|---|\n")


def doc(date, title):
    return f"---\nestado: vigente\nactualizado: {date}\n---\n\n# {title}\n"


def pr(n, title, body="", merged="2026-11-24T10:00:00Z", opened=None, bot=False):
    p = B.pull(n, title, body, B.sha(str(n)), merged)
    p["created_at"] = opened or merged
    if bot:
        p["user"] = {"login": "dependabot[bot]", "type": "Bot"}
    return p


def run(pulls, files=None, claude=None, previous=None, project=None):
    routes = B.routes(pulls)
    if claude is not None:
        routes[f"repos/{G.REPOSITORY}/contents/CLAUDE.md"] = K.contents("CLAUDE.md", claude)
    gh = K.KitGitHub(routes)
    extra = {"ventas/portal/entregables/plan.md": B.PLAN, DESIGN: doc("2026-11-20", "Diseño")}
    if project is not None:
        extra["ventas/portal/proyecto.md"] = project
    extra.update(files or {})
    root = G.follow_up_root(previous, extra=extra)
    if not G.FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {G.FOLLOW_UP.relative_to(G.REPO)}")
    rc, out, err, _, _ = G.run([G.FOLLOW_UP, root, G.PORTAL, "--asked-by", "Ana Pérez", "--save"], api=gh.url)
    f = root / G.FOLLOW_UP_PATH
    text = f.read_text(encoding="utf-8") if f.is_file() else None
    return rc, out + err, text, (B.block(text, BLOCK) if text else None)


def has(lines, *parts):
    return any(all(p in l for p in parts) for l in (lines or []))


def names(lines, n):
    import re
    return any(re.search(rf"#{n}(?![0-9])", l) for l in (lines or []))


def scenarios(inf):
    p12 = []
    pulls = [pr(80, "P06 · Cupones", merged="2026-11-20T10:00:00Z"),
             pr(81, "P01 · Lista"), pr(82, "P02 · Precios", "Design: unchanged\n"), pr(83, "P03 · Pedido", "Design: tal vez\n"),
             pr(84, 'Revert "P01 · Lista"'), pr(85, "Escenarios · P04"), pr(86, "Kit · reglas"), pr(87, "P05 · Envío", bot=True)]
    rc, out, text, lines = run(pulls, previous=PREVIOUS)
    if rc != 0:
        p12.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if lines is None:
        p12.append(f"the entry has no block «{BLOCK}»: {G.short(S.newest(text or ''), 300)}")
    else:
        if not has(lines, "#81", "sin línea Design:"):
            p12.append(f"the block does not say «#81 sin línea Design:»: {lines}")
        if not has(lines, "#83", "línea Design: no se entiende"):
            p12.append(f"the block does not say «#83: línea Design: no se entiende»: {lines}")
        for n in (80, 82, 84, 85, 86, 87):
            if names(lines, n):
                p12.append(f"the block names #{n}, which must not warn: {lines}")
    _, _, text2, lines2 = run([pr(82, "P02 · Precios", "Design: unchanged\n")], previous=PREVIOUS)
    if lines2 is not None:
        p12.append(f"with only #82 («Design: unchanged») the entry still has a block «{BLOCK}»: {lines2}")
    old_claude = K.claude_md().replace("«Design: unchanged» or «Design: <section> changed, yes of <Name Surname>»", "its line")
    if old_claude == K.claude_md():
        p12.append("could not take «Design:» out of the kit's CLAUDE.md for the case without it")
    else:
        _, _, _, lines3 = run([pr(81, "P01 · Lista")], claude=old_claude, previous=PREVIOUS)
        if names(lines3, 81):
            p12.append(f"with a CLAUDE.md whose rule 6 has no «Design:», #81 still warns: {lines3}")
    inf.escenario("El seguimiento avisa de la línea «Design:» que falta (esencial)", p12)

    p13 = []
    changed = "Design: Reglas changed, yes of Ana Pérez\n"
    _, out, text, lines = run([pr(91, "P01 · Lista", changed, opened="2026-11-24T09:00:00Z"),
                               pr(92, "P02 · Precios", changed, merged="2026-11-21T10:00:00Z", opened="2026-11-20T09:00:00Z")])
    if not has(lines, "#91", "Reglas", "no se ha puesto al día"):
        p13.append(f"the block does not say «#91 cambió Reglas y el diseño no se ha puesto al día»: {lines}")
    if names(lines, 92):
        p13.append(f"#92, opened the day the design was updated, warns: {lines}")
    project = G.PROJECT.replace("Diseño: ventas/portal/entregables/diseno.md", "Diseño: por crear")
    _, out, text, lines = run([pr(82, "P02 · Precios", "Design: unchanged\n")], project=project)
    if not has(lines, "falta el diseño"):
        p13.append(f"with «Diseño: por crear», the block has no line «falta el diseño»: {lines} {G.short(out, 200)}")
    inf.escenario("Un «changed» sin el diseño al día", p13)

    p14 = []
    ok = [pr(82, "P02 · Precios", "Design: unchanged\n")]
    _, _, _, lines = run(ok, files={ARCH: doc("2026-11-10", "Arquitectura")})
    if not has(lines, "genera la arquitectura de ventas/portal"):
        p14.append(f"with arquitectura.md older than diseno.md, the block has no line with «genera la arquitectura de "
                   f"ventas/portal»: {lines}")
    for what, files in (("the same date", {ARCH: doc("2026-11-20", "Arquitectura")}), ("no arquitectura.md", {})):
        _, _, _, lines = run(ok, files=files)
        if has(lines, "arquitectura"):
            p14.append(f"with {what}, the block speaks of the architecture: {lines}")
    inf.escenario("La arquitectura más vieja que el diseño", p14)


if __name__ == "__main__":
    flow.principal("P90", scenarios)
