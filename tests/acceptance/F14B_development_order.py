#!/usr/bin/env python3
"""F14B · The development section's order (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- The development section's order: 1 «Qué es», 2 «Cómo funciona y reglas», and the group «Base del desarrollo» with
  3 «Alcance», 4 «Prototipos», shown even when empty, with «Sin prototipos todavía», 5 «Diseño técnico», shown always,
  6 «Plan». «Alcance» falls back to the project's scope, without a note, when the design has none, and says so when neither
  has it. «Diseño técnico» has the design's line with «Abrir», the architecture's line, «generada del diseño», with
  «Abrir», and the drawings; what is missing it says, with the sentence to ask Claude for it. No link to the plan file.

Through paginaProyecto(D, "ventas--portal", {}) of the «paginas» block of view.html, run with node (as P59 and P61 do),
over P61's «D» with the development data written by hand here (P61's, with the drawings and the plan's fields F14B
reads) and with what the generator really leaves (P61's sample root with drawings.py run over it). «Lo que está
abierto» is not an <h3> and is not placed by these tests. This file keeps dv_full() and DRAWINGS_BY_HAND, which the
other F14B_* of the development page import.
Usage, from the repository root: python3 -I tests/acceptance/F14B_development_order.py (0 passes, 1 fails, 2 could not
be set up).

Changed in 2.0.1 with Juanjo Jiménez-Alfaro's yes of 2026-12-05: before, the order was «Qué es» (with the design's
line), «Alcance», «Cómo funciona», «Reglas», «Prototipos», «Dibujos del diseño técnico» (only with drawings) and «Plan».
Changed in 2.0.2 with Juanjo Jiménez-Alfaro's yes of 2026-12-05: «Alcance» from the project no longer carries the note
«del proyecto; el diseño no tiene Alcance», and the test checks it is gone.
Changed in 2.2.4 with Juanjo Jiménez-Alfaro's yes of 2026-12-06 (P93, decisionbits-product/plugin#2026-12-06-7): the group
holds five, «Protecciones del repositorio» between «Diseño técnico» and «Plan»; the rest of the order is the same.
Changed in 2.2.5 with Juanjo Jiménez-Alfaro's yes of 2026-12-07 (P97, scenario 8, «Sí, los 12»): the group holds six,
«Escenarios de prueba» between «Protecciones del repositorio» and «Plan»; the rest of the order is the same.
Changed in 2.3.0 with Juanjo Jiménez-Alfaro's yes of 2026-12-08 (P110, scenario 8, and the changes to P93 and P97): the
group holds five again, numbered by their step: «1 · Alcance», «2 · Prototipos», «2 · Diseño técnico», «3 · Plan» and
«4 · Escenarios de prueba»; «Protecciones del repositorio» leaves the group (its lines go to «Cómo se trabaja»). A
heading of the group is read with its step's number or without it (P59.unnumbered); the rest is checked as before.
Changed in 2.3.3 (P111, scenario 10, approved by Juanjo Jiménez-Alfaro on 2026-12-09): «2 · Prototipos» and «2 · Diseño
técnico» are one section, «2 · Diseño»; what this file read in either is read there, the same checks.
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares: P05, P59, root, drawings, the «D»)
from F14B_area_status import inner  # noqa: E402
import copy, json, re  # noqa: E402

H_DEV_F14B = ["Qué es", "Cómo funciona y reglas", "Alcance", "Diseño", "Plan"]   # 2.3.3 (P111); 2.0.1: … "Alcance", "Prototipos", "Diseño técnico", "Plan"
H_DEV_NO_DRAWINGS = H_DEV_F14B   # 2.0.1: «Diseño técnico» is always there
TECH = "Diseño"   # 2.3.3 (P111): «2 · Diseño» holds the design, the prototypes and the technical design
ARCH_TEXT = "## Componentes\n| Componente | Qué hace |\n|---|---|\n| Tienda web | Muestra el catálogo |\n"
ASK = "genera la arquitectura de"
DRAWING_NAMES = ["Modelo de datos", "Arquitectura"]
DRAWINGS_BY_HAND = [
    {"nombre": "Modelo de datos", "ruta": DATA_PAGE,
     "html": '<!DOCTYPE html><html><head><title>Modelo de datos</title></head><body><h1>Modelo "de" datos</h1>'
             '<p>cliente &amp; pedido</p></body></html>'},
    {"nombre": "Arquitectura", "ruta": ARCH_PAGE,
     "html": "<!DOCTYPE html><html><head><title>Arquitectura</title></head><body><h1>Arquitectura</h1>"
             "<p>Tienda web → API</p></body></html>"},
]
DESIGN_TEXT = ("## Objetivo\nQue los clientes hagan sus pedidos en línea.\n\n## Alcance\n- Pedir en línea\n- Pagar en línea\n\n"
               "No entra: **la facturación**.\n")
PROJECT_SCOPE_IN, PROJECT_SCOPE_OUT = "Pedidos de mayoreo en línea.", "La facturación del mes."
PROJECT_NOTE = "el diseño no tiene Alcance"   # 2.0.2: the note is gone; the page must not carry it


def dv_full():
    """P61's development data by hand, with the drawings embedded, the design's markdown, and the plan's fields of the
    cards: F3 (in progress) with objective, version, hours and pieces done; F4 with no objective in plain words."""
    dv = dev_by_hand()
    dv["dibujos"] = copy.deepcopy(DRAWINGS_BY_HAND)
    dv["diseno_texto"] = DESIGN_TEXT
    dv.setdefault("fuentes", {})["arquitectura"] = {"ruta": ARCHITECTURE, "actualizado": "2026-11-30"}
    dv["arquitectura_texto"] = ARCH_TEXT
    phases = {f["id"]: f for f in dv["plan"]["fases"]}
    phases["F3"].update({"en_llano": "El cliente arma su carrito y lo paga en línea.", "listo_cuando": "P03 y P04 pasan",
                         "que_podra": "El cliente pide y paga", "version": "2.0.0", "horas_total": 10, "horas_faltan": 6,
                         "piezas_total": 2, "piezas_hechas": 1})
    phases["F4"].update({"en_llano": "", "listo_cuando": "P05 pasa", "que_podra": "El cliente sabe cuándo llega",
                         "version": "2.1.0", "horas_total": 4, "horas_faltan": 4, "piezas_total": 1, "piezas_hechas": 0})
    for f in dv["plan"]["fases"]:
        f.setdefault("en_llano", ""), f.setdefault("listo_cuando", ""), f.setdefault("horas_total", None)
    pieces = {z["id"]: z for z in dv["plan"]["piezas"]}
    pieces["P03"].update({"entrega": "El carrito guarda lo que el cliente elige", "horas": 4, "para_antes": "",
                          "pr": "https://github.com/muestra/portal/pull/7"})
    pieces["P04"].update({"entrega": "El cliente paga con tarjeta", "horas": 6,
                          "para_antes": "Si el envío se cobra aparte", "pr": "https://example.test/pr/9"})
    pieces["P05"].update({"entrega": "El cliente recibe un correo cuando sale su pedido", "horas": 4, "para_antes": ""})
    for z in dv["plan"]["piezas"]:
        z.setdefault("entrega", ""), z.setdefault("horas", None), z.setdefault("para_antes", "")
    return dv


def page(dv, problems, alcance=None, ver=None):
    D = d_with_development(dv)
    if alcance is not None:
        D["proyectos"][-1]["alcance"] = alcance
    return P59.html_of("paginaProyecto", [D, PORTAL_ID, {"tab": "desarrollo", **(ver or {})}], problems)   # the tab «Desarrollo»


def missing_says(problems, h, what, key, *texts):
    """«Diseño técnico» says what is missing (data-dtec-falta=key) with those texts."""
    xs = [(a.get("data-dtec-falta"), t) for a, t in P59.elements(P59.section(h, TECH), "data-dtec-falta")]
    if [k for k, _ in xs] != [key]:
        problems.append(f"{what}: «{TECH}» has {[k for k, _ in xs]} as data-dtec-falta, not «{key}»")
    else:
        for t in texts:
            if t not in xs[0][1]:
                problems.append(f"{what}: «{TECH}» does not say «{t}»: «{xs[0][1][:160]}»")


def real_data(problems, with_drawings=True, changes=()):
    """What the generator leaves for ventas--portal over P61's sample root (with drawings.py run over it first)."""
    r = root(list(DESIGN_CHANGES) + list(changes), DESIGN_FILES)
    if with_drawings and has_drawings(problems):
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"drawings.py over the sample exited with {rc}: {last_lines(out + err)}")
    return r, development_data(*generate_in(r), problems)


def no_drawings_as_prototypes(problems, h, what):
    for _, a, _ in with_tag(h, "data-proto"):
        if a.get("data-proto") in DRAWING_NAMES:
            problems.append(f"{what} lists the drawing «{a.get('data-proto')}» among the prototypes")


def scenarios(inf):
    problems = []
    h = page(dv_full(), problems, ver={"funciona": True})
    if h is not None:
        what = "the page of ventas--portal"
        P59.check_order(problems, what, h, H_DEV_F14B)
        # «Alcance» from the design: «Entra» and «No entra»
        al = [(a, t) for a, t in P59.elements(h, "data-alcance")]
        if len(al) != 1 or al[0][0].get("data-alcance") != "diseno":
            problems.append(f"the page has {[a.get('data-alcance') for a, _ in al]} as data-alcance, not one «diseno»")
        else:
            for t in ["Entra", "No entra", OUT_OF_SCOPE] + SCOPE:
                if t not in al[0][1]:
                    problems.append(f"«Alcance» (from the design) does not bring «{t}»")
        items = lis(P59.section(h, "Alcance"))
        for t in SCOPE:
            if not any(t in i for i in items):
                problems.append(f"«Alcance» does not bring the point «{t}» as an <li>")
        for t in P05.PASOS + [r["regla"] for r in P05.REGLAS]:
            if t not in P59.text_of(P59.section(h, "Cómo funciona y reglas")):
                problems.append(f"«Cómo funciona y reglas» does not bring «{t}»")
        # the group «Base del desarrollo»: from «Alcance» to «Plan», inside one element with its label
        g = re.search(r"""<div\b[^>]*\bclass\s*=\s*["']base["'][^>]*>""", h)
        if not g or "Base del desarrollo" not in h[g.end():g.end() + 200]:
            problems.append("the page has no group «Base del desarrollo» (div.base with its label)")
        elif [P59.unnumbered(t) for t, s0, _ in P59.headings(h) if s0 > g.end()][:4] != ["Alcance", TECH, "Plan", "Escenarios de prueba"]:
            problems.append(f"«Base del desarrollo» does not hold «Alcance», «{TECH}», «Plan» and «Escenarios de prueba» in that order")
        # «Diseño técnico»: the design's line and the architecture's, with «Abrir», and the drawings; nothing missing
        q = P59.section(h, TECH)
        for key, words in (("diseno", ("Diseño", "Abrir")), ("arquitectura", ("Arquitectura", "generada del diseño", "Abrir"))):
            ds = inner(q, "data-doc-dev", key)
            if len(ds) != 1:
                problems.append(f"«{TECH}» has {len(ds)} elements data-doc-dev=\"{key}\" (it must have one)")
            elif any(w not in P59.text_of(ds[0]) for w in words) or not re.search(r"""<button\b[^>]*\bdata-abrir\s*=\s*["']""" + key + r"""["']""", ds[0]):
                problems.append(f"the line {key} has no {words} with a button data-abrir=\"{key}\": «{P59.text_of(ds[0])[:120]}»")
        if inner(P59.section(h, "Qué es"), "data-doc-dev", "diseno"):
            problems.append("«Qué es» still carries the design's line")
        if [a.get("data-dibujo") for _, a, _ in with_tag(q, "data-dibujo")] != DRAWING_NAMES:
            problems.append(f"«{TECH}» does not bring the drawings {DRAWING_NAMES} as buttons data-dibujo")
        if P59.elements(q, "data-dtec-falta"):
            problems.append(f"with the design, the architecture and the drawings, «{TECH}» says something is missing")
        m = P59.html_of("modalArquitectura", [dv_full()], problems)
        if m is not None and ("Tienda web" not in P59.text_of(m) or "Arquitectura del 30 nov" not in P59.text_of(m)):
            problems.append(f"modalArquitectura does not bring the architecture's text and date: «{P59.text_of(m)[:160]}»")
        if inner(h, "data-doc-dev", "plan"):
            problems.append("the page still carries the plan's line (data-doc-dev=\"plan\")")
        for path in (P05.PLAN, "plan.md"):
            if path in h:
                problems.append(f"the page carries the plan's path «{path}»")
                break
    # «Alcance» falls back to the project's scope, without a note (2.0.2)
    dv = dv_full()
    dv["diseno"]["alcance"], dv["diseno"]["no_entra"], dv["diseno"]["faltan"] = [], "", ["Alcance"]
    h = page(dv, problems, alcance=f"Entra: {PROJECT_SCOPE_IN}\nNo entra: {PROJECT_SCOPE_OUT}")
    if h is not None:
        al = P59.elements(h, "data-alcance")
        if len(al) != 1 or al[0][0].get("data-alcance") != "proyecto":
            problems.append(f"with a design without «Alcance», data-alcance is {[a.get('data-alcance') for a, _ in al]}, not one «proyecto»")
        else:
            for t in (PROJECT_SCOPE_IN, PROJECT_SCOPE_OUT):
                if t not in al[0][1]:
                    problems.append(f"«Alcance» from the project does not bring «{t}»: «{al[0][1][:160]}»")
            if PROJECT_NOTE in al[0][1]:
                problems.append(f"«Alcance» from the project still carries the note «{PROJECT_NOTE}»")
    # «Alcance» when neither the design nor the project has it
    dv = dv_full()
    dv["diseno"]["alcance"], dv["diseno"]["no_entra"] = [], ""
    h = page(dv, problems, alcance="")
    if h is not None and "Ni el diseño ni el proyecto dicen su alcance" not in P59.text_of(P59.section(h, "Alcance")):
        problems.append(f"with no scope anywhere, «Alcance» does not say so: «{P59.text_of(P59.section(h, 'Alcance'))[:120]}»")
    # «Diseño técnico» always: what is missing, and how to ask for it
    dv = dv_full()
    dv["dibujos"], dv["fuentes"]["arquitectura"] = [], None
    dv.pop("arquitectura_texto")
    h = page(dv, problems)
    if h is not None:
        P59.check_order(problems, "the page without architecture", h, H_DEV_F14B)
        missing_says(problems, h, "without architecture", "arquitectura", "Sin arquitectura todavía", "Pídeselo a Claude",
                     f"{ASK} Portal")
    dv = dv_full()
    dv["dibujos"] = []
    h = page(dv, problems)
    if h is not None:
        missing_says(problems, h, "with the architecture and without drawings", "dibujos", "Faltan los diagramas", ASK)
    dv = dv_full()
    dv["dibujos"] = [x for x in dv["dibujos"] if x["nombre"] == "Modelo de datos"]
    h = page(dv, problems)
    if h is not None:
        missing_says(problems, h, "with only the data model", "dibujos", "Falta el diagrama «Arquitectura»", ASK)
    dv = dv_full()
    dv["diseno"], dv["fuentes"]["diseno"], dv["fuentes"]["arquitectura"], dv["dibujos"] = None, None, None, []
    h = page(dv, problems)
    if h is not None:
        missing_says(problems, h, "without design", "diseno", "primero, el diseño")
        if ASK in P59.text_of(P59.section(h, TECH)):
            problems.append("without design, «Diseño técnico» asks for the architecture")
    # «Prototipos» even when empty
    dv = dv_full()
    dv["prototipos"] = []
    h = page(dv, problems)
    if h is not None:
        if TECH not in [P59.unnumbered(t) for t, _, _ in P59.headings(h)]:
            problems.append("with no prototypes, the page has no <h3> «2 · Diseño»")
        elif "Sin prototipos todavía" not in P59.text_of(P59.section(h, TECH)):
            problems.append(f"with no prototypes, «Prototipos» does not say «Sin prototipos todavía»: «{P59.text_of(P59.section(h, TECH))[:120]}»")
    # what the generator really leaves: the same order, and the drawings are not prototypes
    _, d = real_data(problems)
    if d is not None:
        h = page(d, problems)
        if h is not None:
            P59.check_order(problems, "the page of ventas--portal (from the generator)", h, H_DEV_F14B)
            no_drawings_as_prototypes(problems, h, "the page of ventas--portal (from the generator)")
            protos = [a.get("data-proto") for _, a, _ in with_tag(P59.section(h, TECH), "data-proto")]
            for p in (PROTO_URL, PROTO_PATH):
                if p["nombre"] not in protos:
                    problems.append(f"(from the generator) «Prototipos» does not list «{p['nombre']}»: {protos}")
    # 2.0.1: the generator carries the architecture (its path, date and text) when arquitectura.md is in the folder
    d = development_data(*generate_in(root(list(DESIGN_CHANGES), {**DESIGN_FILES, ARCHITECTURE: architecture_md()})), problems)
    if d is not None:
        fa = (d.get("fuentes") or {}).get("arquitectura")
        if not isinstance(fa, dict) or fa.get("ruta") != ARCHITECTURE:
            problems.append(f"with arquitectura.md, fuentes.arquitectura is {json.dumps(fa, ensure_ascii=False)[:120]}")
        if d.get("arquitectura_texto") != architecture_md():
            problems.append("with arquitectura.md, arquitectura_texto is not its text")
        h = page(d, problems)
        if h is not None:
            if not inner(P59.section(h, TECH), "data-doc-dev", "arquitectura"):
                problems.append(f"(from the generator, with arquitectura.md) «{TECH}» has no line of the architecture")
            missing_says(problems, h, "(from the generator, with arquitectura.md and without drawings)", "dibujos", ASK)
    _, d = real_data(problems)
    if d is not None and (d.get("fuentes") or {}).get("arquitectura") is not None:
        problems.append("without arquitectura.md, fuentes.arquitectura is not null")
    inf.escenario("The development section's order", problems)


if __name__ == "__main__":   # the other F14B_* of the development page import dv_full() from here
    flow.principal("F14B", scenarios)
