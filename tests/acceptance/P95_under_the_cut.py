#!/usr/bin/env python3
"""P95 · The opening under the 40 KB cut (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

12. Under the cut (esencial). Given the TuOpinas root as it was on 6 December 2026 (or a test root of the same size),
    when `decisionbits-product/plugin` is opened, then `open.py` prints less than 38 KB.

How: a heavy test root generated here, shaped like TuOpinas: eight areas in guia.md and twelve people; the area
`decisionbits-product` with twelve projects, each with eight deliverable lines in area.md; its project `plugin` with a
long proyecto.md (a long scope, twenty-five next steps, a long Estatus), forty long decisions, twelve sessions, twelve
deliverables with their header; the other areas with five projects each, some of whose decisions name
`decisionbits-product/plugin` in «Afecta a:». open.py `decisionbits-product/plugin --cuenta … --sin-fechas` prints
less than 38,000 bytes (UTF-8) to stdout. With open.py of 2.2.2 (main at 19bd2c4) the same root printed 46,229 bytes,
over the 40 KB cut, 16,456 of them the other projects' deliverable lines (measured when this test was written;
SUMMARY.md says it). A sample lighter than that is not this test: it does not set up (exit 2).

Usage, from the repository root: python3 -I tests/acceptance/P95_under_the_cut.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P95_what_matters_first as W  # noqa: E402  (writing a root and running open.py)

LIMIT = 38000
H = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
PEOPLE = ["Juanjo Jiménez-Alfaro", "Ana Pérez", "Pedro Gil", "Rosa Díaz", "Luis Mora", "Carmen Ruiz", "Diego Sanz",
          "Elena Vidal", "Jorge Lara", "Marta Soto", "Pablo Núñez", "Sara Gómez"]
AREAS = ["decisionbits-product", "ventas", "operacion", "finanzas", "marketing", "personas", "legal", "tecnologia"]
ACTIVE = "decisionbits-product/plugin"
ACCOUNT = "juanjo@tuopinas.mx"
WORDS = ("el plugin lee la carpeta compartida y deja en cada sesión lo que se decidió, por qué y qué se descartó, "
         "para que la siguiente persona que abra el proyecto no tenga que preguntar lo que ya está escrito")


def para(n, seed=""):
    """About n characters of plain Spanish prose."""
    t = (seed + " " + WORDS + ". ") * (n // (len(WORDS) + len(seed) + 3) + 1)
    return t[:n].rsplit(" ", 1)[0] + "."


def email(name):
    return name.split()[0].lower().replace("é", "e").replace("í", "i") + "@tuopinas.mx"


def heavy():
    f = {}
    rows = "".join(f"| {a} | {para(110, 'Lleva ' + a)} | {PEOPLE[i % len(PEOPLE)]} | {PEOPLE[(i + 1) % len(PEOPLE)]} | todos | Abierta |\n"
                   for i, a in enumerate(AREAS))
    f["guia.md"] = (H + "# TuOpinas · la memoria de trabajo\n\n## Qué es\n" + para(1400) + "\n\n## Áreas\n"
                    "| Área | Qué lleva | Responsable | Colabora | Quién lee | Acceso |\n|---|---|---|---|---|---|\n" + rows +
                    "\n## Quién responde por qué\n- Contexto común: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx).\n"
                    "- Administra: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx).\n\n## Cómo trabajamos\n" + para(1500) +
                    "\n\n## Quién es quién\n" + "".join(f"- {n} · {email(n)}\n" for n in PEOPLE) +
                    "\nZona horaria: America/Mexico_City\n\n## Cómo conectarte\n" + para(1200) + "\n")
    f["metodo.md"] = "# Método de trabajo · versión 2.2.2 · huella 0123456789ab\n"
    f["base/contexto.md"] = H + "# Contexto\n" + para(800) + "\n"
    for ai, a in enumerate(AREAS):
        slugs = (["plugin"] + [f"pieza{i:02d}" for i in range(1, 12)]) if a == "decisionbits-product" else [f"{a[:4]}{i}" for i in range(1, 6)]
        lines = []
        for si, s in enumerate(slugs):
            lines.append(f"- `{s}/` — {para(160, 'El proyecto ' + s)}")
            if a == "decisionbits-product":
                lines += [f"  - doc{k} — {para(150, 'El documento ' + str(k) + ' de ' + s)} · actualizado 2026-11-{10 + k:02d}"
                          for k in range(1, 9)]
            path = f"{a}/{s}"
            if path == ACTIVE:
                continue
            f[f"{path}/proyecto.md"] = H + f"# {s}\n\n## Estatus\n2026-11-20 · **En marcha.** {para(200)}\n\n## Objetivo\n{para(300)}\n"
            names = "decisionbits-product/plugin" if si % 2 == 0 else f"{a}/otro"
            f[f"{path}/decisiones.md"] = "# Decisiones\n\n" + "\n\n".join(
                f"## 2026-11-{10 + k:02d} · Decisión {k} de {s}\nDecidió: {PEOPLE[k % 12]}\nPor qué: {para(250)}\nAfecta a: {names}"
                for k in range(3, 0, -1)) + "\n"
            f[f"{path}/sesiones.md"] = "# Sesiones\n\n## 2026-11-20\nTema: avance\nSesión de: Ana Pérez\n"
        f[f"{a}/area.md"] = (H + f"# {a}\n\n## Estatus\n2026-11-20 · **En marcha.** {para(600)}\n\n## Proyectos\n" +
                             "\n".join(lines) + "\n")
    steps = "".join(f"- {para(140, 'Paso ' + str(k))}\n" for k in range(1, 26))
    f[f"{ACTIVE}/proyecto.md"] = (H + "# Decisionbits Local, el plugin\n\n## Estatus\n2026-12-06 · **Versión 2.2.2 publicada.** "
                                  + para(900) + "\n\n## Objetivo\n" + para(900) + "\n\n## Alcance\n" +
                                  "".join(f"{k}. {para(260, 'Punto ' + str(k))}\n" for k in range(1, 15)) +
                                  "\n## Siguientes pasos\n" + steps + "\n## Quién participa\nResponsable: Juanjo Jiménez-Alfaro\n"
                                  "Colabora: Ana Pérez (ana@tuopinas.mx)\n\n## Notas\n" + para(1500) + "\n")
    f[f"{ACTIVE}/decisiones.md"] = "# Decisiones\n\n" + "\n\n".join(
        f"## 2026-11-{(k % 28) + 1:02d} · Decisión {k} del plugin\nDecidió: Juanjo Jiménez-Alfaro\nPor qué: {para(700)}\n"
        f"Descartado: {para(350)}\nAfecta a: decisionbits-product/pieza01" for k in range(40, 0, -1)) + "\n"
    f[f"{ACTIVE}/sesiones.md"] = "# Sesiones\n\n" + "\n\n".join(
        f"## 2026-12-{k:02d}\nTema: {para(120)}\nAvances: {para(500)}\nSesión de: Juanjo Jiménez-Alfaro · plugin 2.2.2"
        for k in range(6, 0, -1)) + "\n"
    for k in range(1, 13):
        f[f"{ACTIVE}/entregables/doc{k}.md"] = (f"---\nestado: vigente\nactualizado: 2026-11-{10 + k:02d}\n"
                                               f"aportacion: {para(220, 'El documento ' + str(k))}\nbasado_en: []\n---\n# Documento {k}\n\n{para(3000)}\n")
    return f


def scenarios(rep):
    files = heavy()
    if len(files["decisionbits-product/area.md"].encode("utf-8")) < 20000 or len(files[f"{ACTIVE}/decisiones.md"]) < 40000:
        raise flow.Montaje("the heavy root is not heavy: its area.md or its decisiones.md shrank")
    root = W.write_root(files)
    rc, out, size = W.opening(root, ACTIVE, "--cuenta", ACCOUNT, "--sin-fechas")
    p = []
    if rc != 0:
        p.append(f"open.py exited with {rc}: {out.strip()[-300:]}")
    elif "=== DECISIONS" not in out or "=== WARNINGS" not in out or "=== RESPONSE" not in out:
        p.append("the opening is not complete: it lacks DECISIONS, WARNINGS or RESPONSE")
    elif size >= LIMIT:
        p.append(f"open.py printed {size:,} bytes opening {ACTIVE}, not less than {LIMIT:,}")
    rep.escenario("Under the cut (esencial)", p)


if __name__ == "__main__":
    flow.principal("P95", scenarios)
