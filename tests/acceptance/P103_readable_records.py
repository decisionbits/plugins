#!/usr/bin/env python3
"""P103 · Decisions and sessions readable at a glance (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-08, card
«Sí, ambos», in decisionbits-product/plugin/taller/escenarios-P103-P104.md; version 2.2.9).

1. (esencial) Each field of a decision, in its paragraph. Given a decision with «Decidió», «Por qué», «Descartado»,
   «Reemplaza» and «Afecta a», when close.py writes it, then a blank line goes between each field, even if the session
   gave them on consecutive lines. A «Por qué» of several paragraphs keeps them.
2. (esencial) Each field of a session, in its paragraph, and the progress in bullets. Given an entry with «Tema»,
   «Avances», «Escribió», «Publicó» and «Sesión de», when close.py writes it, then a blank line goes between each field.
   An «Avances» with several points goes as a list, one bullet («- ») per point, under «Avances:». One of a single point
   stays on the same line.
3. (esencial) What reads the records understands both forms. Given entries in the old form and in the new one in the
   same file, the opening (warnings, decisions, «Sesión de»), the close («ajenos», «Reemplaza», whether a decision was
   already there or is there with another text), the maintenance, the board, verify.sh and the usage counter give the
   same as today. A decision in the old form and the same one in the new form count as equal.
4. What is written is not touched. Earlier entries stay as they are, their identifier does not change and the rotation
   archives the same. The instructions (writing.md) show the new form.

How: a sample root (as P55/P66 build it) with ventas/campana and ventas/otro; close.py run with «python3 -I» as P102
runs it, with --cualquier-fecha and the dates counted back from today. «Old form»: each field on its own line, no blank
line. «New form» (composed by hand, as the approved scenarios describe it): one blank line between fields, a «Por qué»'s
paragraphs separated by one blank line, a multi-point «Avances» as «Avances:» and one «- » line per point. Two roots
are compared, one all in the old form and one mixing both; what a reader prints verbatim (open.py's DECISIONS and
SESSIONS) is compared without blank lines and with each «Avances» point as its text (see SUMMARY.md).

Usage, from the repository root: python3 -I tests/acceptance/P103_readable_records.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
LIB = PLUGIN / "lib"
SESSION = PLUGIN / "skills" / "session"
CLOSE, OPEN, MAINT = SESSION / "close.py", SESSION / "open.py", SESSION / "maintenance.py"
BOARD = PLUGIN / "skills" / "board" / "build_view.py"
VERIFY = PLUGIN / "verify.sh"
WRITING = PLUGIN / "skills" / "conventions" / "writing.md"
PROJECT = "ventas/campana"
ANA = "ana@muestra.mx"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
DEC_FIELDS = ("Decidió", "Por qué", "Descartado", "Reemplaza", "Afecta a")
SES_FIELDS = ("Tema", "Avances", "Escribió", "Publicó", "Sesión de")
OLD_TIME = time.mktime((2026, 9, 1, 12, 0, 0, 0, 0, -1))


# ---------- dates ----------
def today():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/Mexico_City")).date()
    except Exception:
        return datetime.date.today()


def day(n=0):
    """The day n days before today, as close.py and open.py date it."""
    return (today() - datetime.timedelta(days=n)).isoformat()


# ---------- the sample entries, each in its two forms ----------
def dec(head, fields, form):
    """A decision entry. fields: [(label, [paragraph, …])]. Old form: one line per field, its paragraphs on the lines
    that follow; new form: a blank line between fields and between a field's paragraphs."""
    sep = "\n\n" if form == "new" else "\n"
    return f"## {head}\n" + sep.join(f"{k}: " + sep.join(v) for k, v in fields)


def ses(head, topic, points, by, wrote=None, form="old"):
    """A session entry. Old form: «Avances: first» and the other points on the lines below; new form: blank lines
    between fields and, with several points, «Avances:» and one «- » per point."""
    if form == "new":
        av = "Avances: " + points[0] if len(points) == 1 else "Avances:\n" + "\n".join("- " + p for p in points)
        parts = [f"Tema: {topic}", av] + ([f"Escribió: {wrote}"] if wrote else []) + [f"Sesión de: {by}"]
        return f"## {head}\n" + "\n\n".join(parts)
    parts = [f"Tema: {topic}", "Avances: " + "\n".join(points)] + ([f"Escribió: {wrote}"] if wrote else []) + [f"Sesión de: {by}"]
    return f"## {head}\n" + "\n".join(parts)


def campana_decisions(form_of):
    """The project's decisions, newest first; form_of(i) gives the form of the i-th."""
    d1, d2, d3 = day(20), day(25), day(30)
    return [
        dec(f"{d1} · El presupuesto de la campaña se revisa cada mes",
            [("Decidió", ["Ana Pérez"]), ("Por qué", ["finanzas lo pidió."]),
             ("Reemplaza", [f"#{d3} · El presupuesto de la campaña es fijo"])], form_of(0)),
        dec(f"{d2} · La campaña sale en diciembre",
            [("Decidió", ["Ana Pérez"]), ("Por qué", ["porque llega la temporada.", "y la imprenta lo puede hacer."]),
             ("Descartado", ["salir en enero."]), ("Afecta a", ["ventas/otro (cambia su fecha)"])], form_of(1)),
        dec(f"{d3} · El presupuesto de la campaña es fijo",
            [("Decidió", ["Ana Pérez"]), ("Por qué", ["lo pidió finanzas."]), ("Descartado", ["un presupuesto abierto."])],
            form_of(2)),
    ]


def campana_sessions(form_of):
    return [
        ses(day(20), "el presupuesto.", ["revisamos el presupuesto.", "cerramos la cifra con finanzas."],
            "Ana Pérez · plugin 2.2.8 · nube", form=form_of(0)),
        ses(day(25), "la fecha.", ["elegimos diciembre."], "Ana Pérez · plugin 2.2.8", wrote="entregables/plan.md",
            form=form_of(1)),
        ses(day(30), "el arranque.", ["abrimos el proyecto.", "fijamos el presupuesto."], "Ana Pérez · plugin 2.2.7",
            form=form_of(2)),
    ]


def otro_decisions(form):
    return [dec(f"{day(15)} · Otro se coordina con la campaña",
                [("Decidió", ["Beto Ruiz"]), ("Por qué", ["las dos salen a la vez."]),
                 ("Afecta a", ["ventas/campana (cambia la fecha de salida)"])], form)]


def log(title, entries):
    return HEADER + f"# {title}\n\n" + "\n\n".join(entries) + "\n"


# ---------- the sample root ----------
def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix)).resolve()
    atexit.register(shutil.rmtree, d, True)
    return d


def new_root(mixed=False, sessions_text=None):
    """A sample root. mixed: the logs mix both forms (newest and oldest in the new one, the middle one in the old);
    otherwise all in the old form. Every file dated 2026-09-01, so no date tells two roots apart."""
    for f in (CLOSE, OPEN, MAINT, BOARD, VERIFY):
        if not f.is_file():
            raise flow.Montaje(f"{f} is missing")
    root = tmp("aceptacion-p103-") / "Muestra"
    form_of = (lambda i: "old" if i == 1 else "new") if mixed else (lambda i: "old")
    project = (HEADER + "# {t}\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n## Objetivo\nLanzar {t}.\n\n"
               "## Siguientes pasos\n- Escribir el plan.\n\n## Quién participa\nResponsable: Ana Pérez\n")
    files = {
        "guia.md": HEADER + "# Muestra\n\nUna organización de muestra que vende por campañas.\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n- Beto Ruiz · beto@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n"
                          "- `otro/` — otra campaña\n",
        f"{PROJECT}/proyecto.md": project.format(t="la campaña"),
        f"{PROJECT}/sesiones.md": sessions_text or log("Sesiones", campana_sessions(form_of)),
        f"{PROJECT}/decisiones.md": log("Decisiones", campana_decisions(form_of)),
        f"{PROJECT}/entregables/plan.md": HEADER + "# Plan\n\nEl plan de la campaña.\n",
        f"{PROJECT}/taller/nota.md": HEADER + "# Nota\n\nUna nota.\n",
        "ventas/otro/proyecto.md": project.format(t="otra campaña"),
        "ventas/otro/sesiones.md": log("Sesiones", [ses(day(40), "x.", ["y."], "Beto Ruiz · plugin 2.2.8")]),
        "ventas/otro/decisiones.md": log("Decisiones", otro_decisions("new" if mixed else "old")),
    }
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    for f in [root] + list(root.rglob("*")):
        os.utime(f, (OLD_TIME, OLD_TIME))
    return root


def read(p):
    try:
        return pathlib.Path(p).read_text(encoding="utf-8")
    except OSError as ex:
        raise flow.Montaje(f"{p} cannot be read: {ex}")


# ---------- running the plugin ----------
def run(*args, env=None):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env=env, timeout=180)
    return r.returncode, r.stdout


def close(root, changes, *extra):
    """close.py over the root: (exit, output, last JSON)."""
    f = tmp("aceptacion-p103-cambios-") / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", *extra)
    data = {}
    for line in reversed(out.strip().splitlines()):
        try:
            data = json.loads(line)
            break
        except ValueError:
            continue
    return rc, out, data if isinstance(data, dict) else {}


def said(rc, out):
    return f"exited with {rc}: " + " | ".join(out.strip().splitlines()[-3:])[:300]


def context_core():
    """The plugin's own context_core (parse, write, usage), imported here and not at the top of the file."""
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    try:
        from context_core import parse, write, usage
    except Exception as ex:
        raise flow.Montaje(f"context_core cannot be imported from {LIB}: {type(ex).__name__}: {ex}")
    return parse, write, usage


# ---------- reading the written entries ----------
def top_entry(text):
    """The first «## » entry of a log, without its trailing blank lines."""
    m = re.search(r"^## .*?(?=^## |\Z)", text, re.M | re.S)
    return m.group(0).rstrip("\n") if m else ""


def entry_with(text, mark):
    for e in re.findall(r"^## .*?(?=^## |\Z)", text, re.M | re.S):
        if mark in e.split("\n", 1)[0]:
            return e.rstrip("\n")
    return ""


def field_spacing(entry, labels):
    """What is wrong with the spacing between the entry's fields: each field after the first goes after exactly one
    blank line, and after something that is not blank."""
    lines = entry.split("\n")
    rx = re.compile(r"^(" + "|".join(re.escape(l) for l in labels) + r")\s*:")
    idx = [i for i, l in enumerate(lines) if rx.match(l)]
    bad = []
    for i in idx[1:]:
        label = rx.match(lines[i]).group(1)
        if lines[i - 1].strip() != "":
            bad.append(f"«{label}» goes right after «{lines[i - 1][:50]}», with no blank line")
        elif i >= 2 and lines[i - 2].strip() == "":
            bad.append(f"«{label}» goes after more than one blank line")
    return idx, bad


def points(s):
    """An «Avances» as its points: each non-blank line, without a leading «- » or «* »."""
    return [re.sub(r"^[-*]\s+", "", x.strip()) for x in (s or "").split("\n") if x.strip()]


def canon(block):
    """A block printed verbatim, without blank lines, without the «- » of an «Avances» point and with «Avances:» alone
    joined to its first point: the same for both forms of the same entry."""
    out, in_progress = [], False
    for l in block.split("\n"):
        s = l.strip()
        if not s:
            continue
        if re.match(r"^(Tema|Avances|Escribió|Publicó|Sesión de|Decidió|Por qué|Descartado|Reemplaza|Afecta a)\s*:|^## |^=== ", s):
            in_progress = s.startswith("Avances")
        elif in_progress:
            s = re.sub(r"^[-*]\s+", "", s)
        if out and out[-1] == "Avances:":
            out[-1] = "Avances: " + s
            continue
        out.append(s)
    return out


def block(out, name):
    m = re.search(r"^=== " + re.escape(name) + r"\b.*?(?=^=== |\Z)", out, re.M | re.S)
    return m.group(0) if m else ""


def dec_view(d):
    v = {k: (repr(x) if not isinstance(x, (str, bool, int, type(None))) else x) for k, x in vars(d).items()}
    return v


def ses_view(e):
    v = {k: (list(x) if isinstance(x, (list, tuple)) else x) for k, x in vars(e).items()}
    v["progress"] = points(v.get("progress"))
    return v


# ---------- scenario 1 ----------
def decision_given(d, title, why2=True):
    """A decision as the session gives it: every field on consecutive lines, «Por qué» with two paragraphs."""
    why = "porque el cliente lo pidió en la reunión." + ("\n\nY además la imprenta cierra en diciembre." if why2 else "")
    return (f"## {d} · {title}\nDecidió: Ana Pérez\nPor qué: {why}\nDescartado: esperar a enero.\n"
            f"Reemplaza: #{day(30)} · El presupuesto de la campaña es fijo\nAfecta a: ventas/otro (cambia su fecha)")


def scenario_1(rep):
    p = []
    root = new_root()
    d = day(0)
    given = decision_given(d, "DECISION-P103 la campaña se imprime fuera")
    already_new = (f"## {d} · DECISION-P103B la campaña lleva dos carteles\nDecidió: Ana Pérez\n\nPor qué: caben dos.\n\n"
                   "Descartado: un solo cartel.\n\nAfecta a: ventas/otro")
    rc, out, data = close(root, {"decisiones": [given, already_new]}, "--sin-rotar")
    if rc != 0:
        p.append(f"close.py with two decisions {said(rc, out)}")
    else:
        text = read(root / PROJECT / "decisiones.md")
        for mark, labels in (("DECISION-P103 ", DEC_FIELDS), ("DECISION-P103B", ("Decidió", "Por qué", "Descartado", "Afecta a"))):
            e = entry_with(text, mark)
            if not e:
                p.append(f"close.py did not write the decision {mark.strip()}")
                continue
            idx, bad = field_spacing(e, labels)
            if len(idx) != len(labels):
                p.append(f"the decision {mark.strip()} as written has {len(idx)} of its {len(labels)} fields at the start of a line")
            p += [f"{mark.strip()}: {b}" for b in bad]
        e = entry_with(text, "DECISION-P103 ")
        if e and not re.search(r"^Por qué: porque el cliente lo pidió en la reunión\.\n\nY además la imprenta cierra en diciembre\.\n\nDescartado:", e, re.M):
            p.append("the «Por qué» of two paragraphs does not keep them, each in its own paragraph, before «Descartado»: "
                     + repr(e[e.find("Por qué"):e.find("Por qué") + 140]))
    rep.escenario("Cada campo de una decisión, en su párrafo (esencial)", p)


# ---------- scenario 2 ----------
def scenario_2(rep):
    p = []
    root = new_root()
    d = day(0)
    given = (f"## {d}\nTema: SESION-P103 el plan de la campaña.\nAvances: escribimos el plan.\n- revisamos el presupuesto.\n"
             f"cerramos la fecha con la imprenta.\nSesión de: Ana Pérez · plugin 2.2.8")
    rc, out, data = close(root, {"sesion": given, "escribio": ["taller/nota.md"], "publico": ["entregables/plan.md"]},
                          "--sin-rotar")
    if rc != 0:
        p.append(f"close.py with a session of three points {said(rc, out)}")
    else:
        e = top_entry(read(root / PROJECT / "sesiones.md"))
        if "SESION-P103" not in e:
            p.append("close.py did not write the session's entry on top of sesiones.md")
        else:
            idx, bad = field_spacing(e, SES_FIELDS)
            if len(idx) != len(SES_FIELDS):
                p.append(f"the entry as written has {len(idx)} of its {len(SES_FIELDS)} fields (Tema, Avances, Escribió, Publicó, Sesión de)")
            p += bad
            m = re.search(r"^Avances:(.*?)(?=^(?:Escribió|Publicó|Sesión de)\s*:|\Z)", e, re.M | re.S)
            want = ["escribimos el plan.", "revisamos el presupuesto.", "cerramos la fecha con la imprenta."]
            if not m:
                p.append("the entry as written has no «Avances:»")
            else:
                first, rest = m.group(1).split("\n", 1) if "\n" in m.group(1) else (m.group(1), "")
                lines = [l for l in rest.split("\n") if l.strip()]
                if first.strip():
                    p.append(f"«Avances:» of three points keeps text on its own line: «Avances:{first}»")
                if lines != ["- " + w for w in want]:
                    p.append(f"the three points do not go under «Avances:» as one «- » bullet each: {lines}")
    root = new_root()
    one = f"## {d}\nTema: SESION-P103 un punto.\nAvances: un solo avance.\nSesión de: Ana Pérez · plugin 2.2.8"
    rc, out, data = close(root, {"sesion": one}, "--sin-rotar")
    if rc != 0:
        p.append(f"close.py with a session of one point {said(rc, out)}")
    else:
        e = top_entry(read(root / PROJECT / "sesiones.md"))
        if not re.search(r"^Avances: un solo avance\.$", e, re.M):
            p.append("«Avances» of a single point does not stay on the «Avances:» line")
        if re.search(r"^- un solo avance", e, re.M):
            p.append("«Avances» of a single point went as a bullet")
        p += ["one point: " + b for b in field_spacing(e, ("Tema", "Avances", "Sesión de"))[1]]
    rep.escenario("Cada campo de una sesión, en su párrafo, y los avances en viñetas (esencial)", p)


# ---------- scenario 3 ----------
def opening(root):
    rc, out = run(OPEN, root, PROJECT, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        raise flow.Montaje(f"open.py {said(rc, out)}")
    return out.replace(str(root), "<raiz>")


def board(root):
    outdir = tmp("aceptacion-p103-tablero-") / "vista"
    rc, out = run(BOARD, root, outdir)
    if rc != 0:
        raise flow.Montaje(f"build_view.py {said(rc, out)}")
    d = json.loads(read(outdir / "proyectos" / "ventas--campana.json"))
    view = {}
    for k in ("decisiones_total", "decisiones", "sesiones_total", "sesiones", "sesiones_recientes", "ultima_sesion",
              "ultima_por_persona"):
        v = d.get(k)
        if isinstance(v, list):
            v = [dict(x, **({"avances": points(x.get("avances"))} if isinstance(x, dict) and "avances" in x else {}),
                      **({"porque": points(x.get("porque"))} if isinstance(x, dict) and "porque" in x else {}))
                 if isinstance(x, dict) else x for x in v]
        view[k] = v
    return view


def maintenance(root):
    rc, out = run(MAINT, root, "--cuenta", ANA, "--hoy", day(0))
    if rc not in (0, 1):
        raise flow.Montaje(f"maintenance.py {said(rc, out)}")
    return out.replace(str(root), "<raiz>")


def verify(root):
    r = subprocess.run(["bash", str(VERIFY), str(root)], cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    if r.returncode not in (0, 1):
        raise flow.Montaje(f"verify.sh {said(r.returncode, r.stdout)}")
    return r.returncode, r.stdout.replace(str(root), "<raiz>")


def scenario_3(rep):
    p = []
    parse, write, usage = context_core()
    old, mix = new_root(), new_root(mixed=True)

    # the opening: warnings («Afecta a»), NAME, decisions and sessions
    o, m = opening(old), opening(mix)
    if block(o, "WARNINGS") != block(m, "WARNINGS"):
        p.append(f"open.py's WARNINGS differ: old form {block(o, 'WARNINGS').strip()!r}; mixed {block(m, 'WARNINGS').strip()!r}")
    if "Le afecta una decisión de ventas/otro" not in block(m, "WARNINGS"):
        p.append("open.py does not warn of ventas/otro's decision whose «Afecta a» (new form) names the project")
    names = lambda t: [l for l in t.splitlines() if l.startswith("NAME ")]
    if names(o) != names(m):
        p.append(f"open.py's NAME line differs: {names(o)} / {names(m)}")
    for b in ("DECISIONS", "SESSIONS"):
        if canon(block(o, b)) != canon(block(m, b)):
            p.append(f"open.py's {b} read differently in the mixed log: {canon(block(o, b))} / {canon(block(m, b))}")

    # parse.py
    for name, fn, view in (("decisiones.md", parse.decisions, dec_view), ("sesiones.md", parse.sessions, ses_view)):
        a = [view(x) for x in fn(read(old / PROJECT / name))]
        b = [view(x) for x in fn(read(mix / PROJECT / name))]
        if a != b:
            p.append(f"context_core.parse reads {name} differently in the mixed log: {a} / {b}")

    # the board
    bo, bm = board(old), board(mix)
    for k in bo:
        if bo[k] != bm[k]:
            p.append(f"the board's «{k}» differs in the mixed log: {bo[k]} / {bm[k]}")

    # the maintenance (it reads «Sesión de»)
    mo, mm = maintenance(old), maintenance(mix)
    if mo != mm:
        p.append(f"maintenance.py says something different over the mixed logs:\n{mo}\n---\n{mm}")
    if "Ana Pérez" not in block(mm, "ADOPTION"):
        p.append("maintenance.py's ADOPTION does not find Ana Pérez's last session in the mixed log")

    # verify.sh
    vo, vm = verify(old), verify(mix)
    if vo != vm:
        p.append(f"verify.sh gives other findings over the mixed logs: {vo} / {vm}")

    # the usage counter: the surface, once, on the «Sesión de:» line of an entry in the new form
    entry = ses(day(0), "x.", ["a.", "b."], "Ana Pérez · plugin 2.2.8", form="new")
    w = usage.with_surface(entry)
    sl = [l for l in w.split("\n") if l.startswith("Sesión de:")]
    if len(sl) != 1 or len(re.findall(r" · (?:nube|escritorio|desconocida)\b", sl[0])) != 1 \
            or w.replace(sl[0], "Sesión de: Ana Pérez · plugin 2.2.8") != entry:
        p.append(f"usage.with_surface does not put the surface once on «Sesión de:» of an entry in the new form: {w!r}")
    if usage.with_surface(w) != w:
        p.append("usage.with_surface adds the surface again to an entry in the new form that already carries it")

    # the close: «ya_estaban», «distintas», «Reemplaza», «ajenos»
    opened = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).replace(microsecond=0).isoformat()
    olds = campana_decisions(lambda i: "old")
    news = campana_decisions(lambda i: "new")
    for root, sent, what in ((mix, olds[0], "in the old form one registered in the new form"),
                             (old, news[1], "in the new form one registered in the old form")):
        before = read(root / PROJECT / "decisiones.md")
        rc, out, data = close(root, {"decisiones": [sent]}, "--sin-rotar", "--abierto", opened)
        if rc != 0:
            p.append(f"close.py sending again {what} {said(rc, out)}")
            continue
        if not data.get("ya_estaban") or data.get("distintas"):
            p.append(f"close.py sending again {what} does not count it in «ya_estaban»: ya_estaban "
                     f"{data.get('ya_estaban')}, distintas {data.get('distintas')}")
        if read(root / PROJECT / "decisiones.md") != before:
            p.append(f"close.py sending again {what} wrote it again")
        if data.get("ajenos"):
            p.append(f"close.py reports «ajenos» over files nobody touched since --abierto: {data.get('ajenos')}")
    changed = olds[1].replace("porque llega la temporada.", "porque lo dijo el cliente.")
    for root, form in ((old, "old"), (mix, "mixed")):
        rc, out, data = close(root, {"decisiones": [changed]}, "--sin-rotar")
        if rc != 0 or not data.get("distintas"):
            p.append(f"close.py over the {form} log does not put in «distintas» a decision with the same heading and "
                     f"another text: {said(rc, out) if rc else data.get('distintas')}")
    similar = f"## {day(0)} · El presupuesto de la campaña se fija por trimestre\nDecidió: Ana Pérez\nPor qué: x."
    par = {}
    for root, form in ((new_root(), "old"), (new_root(mixed=True), "mixed")):
        rc, out, data = close(root, {"decisiones": [similar]}, "--sin-rotar", "--comprobar")
        if rc != 0:
            p.append(f"close.py --comprobar over the {form} log {said(rc, out)}")
        par[form] = data.get("parecidas")
    if par.get("old") != par.get("mixed"):
        p.append(f"close.py's «parecidas» (which leave out what a «Reemplaza» already replaced) differ: {par}")
    if f"#{day(30)}" in json.dumps(par.get("mixed"), ensure_ascii=False):
        p.append("close.py offers as similar a decision that a «Reemplaza» in the new form already replaced")

    # the round trip: close.py writes the new form, and the readers read it back the same as what was given
    root = new_root()
    given_d = decision_given(day(0), "DECISION-P103 vuelta la campaña se imprime fuera")
    given_s = (f"## {day(0)}\nTema: SESION-P103 la vuelta.\nAvances: escribimos el plan.\n- revisamos el presupuesto.\n"
               f"Sesión de: Ana Pérez · plugin 2.2.8")
    rc, out, data = close(root, {"decisiones": [given_d], "sesion": given_s}, "--sin-rotar")
    if rc != 0:
        p.append(f"close.py for the round trip {said(rc, out)}")
    else:
        de, se = entry_with(read(root / PROJECT / "decisiones.md"), "vuelta"), top_entry(read(root / PROJECT / "sesiones.md"))
        if field_spacing(de, DEC_FIELDS)[1] or field_spacing(se, ("Tema", "Avances", "Sesión de"))[1] \
                or not re.search(r"^Avances:\n- escribimos el plan\.\n- revisamos el presupuesto\.$", se, re.M):
            p.append("round trip: close.py does not write the decision and the session in the new form (blank lines between "
                     "fields, «Avances» in bullets)")
        a, b = parse.decisions(de)[:1], parse.decisions(given_d)[:1]
        if [dec_view(x) for x in a] != [dec_view(x) for x in b]:
            p.append(f"round trip: parse.decisions reads the written decision differently from the one given: {a} / {b}")
        a, b = parse.sessions(se)[:1], parse.sessions(given_s)[:1]
        va, vb = [ses_view(x) for x in a], [ses_view(x) for x in b]
        if [v["progress"] for v in va] != [v["progress"] for v in vb] or [v["topic"] for v in va] != [v["topic"] for v in vb]:
            p.append(f"round trip: parse.sessions reads the written session differently from the one given: {va} / {vb}")
        rc, out, data = close(root, {"decisiones": [given_d]}, "--sin-rotar")
        if rc != 0 or not data.get("ya_estaban") or data.get("distintas"):
            p.append("round trip: the decision sent again as the session gave it does not count as already there against "
                     f"the one written: ya_estaban {data.get('ya_estaban')}, distintas {data.get('distintas')}")
    rep.escenario("Lo que lee los registros entiende las dos formas (esencial)", p)


# ---------- scenario 4 ----------
def big_sessions():
    """A sesiones.md over 100 KB (and under 1,500 lines), mixing both forms."""
    filler = "se habló de la campaña y de lo que falta por hacer con la imprenta y con finanzas " * 7
    entries = [ses(day(10 + i // 20), f"el tema {i}.", [f"avance {i}: {filler}", f"otro avance {i}."],
                   "Ana Pérez · plugin 2.2.8", form="new" if i % 2 else "old") for i in range(160)]
    text = log("Sesiones", entries)
    if not (len(text.encode("utf-8")) > 100_000 and text.count("\n") < 1500):
        raise flow.Montaje(f"the big sesiones.md has {len(text.encode('utf-8'))} bytes and {text.count(chr(10))} lines")
    return text


def scenario_4(rep):
    p = []
    parse, write, usage = context_core()
    root = new_root(mixed=True)
    pd = root / PROJECT
    before = {n: read(pd / n) for n in ("decisiones.md", "sesiones.md")}
    ids = [d.id for d in parse.decisions(before["decisiones.md"])]
    d = day(0)
    rc, out, data = close(root, {"sesion": f"## {d}\nTema: SESION-P103 algo.\nAvances: uno.\ndos.\nSesión de: Ana Pérez · plugin 2.2.8",
                                 "decisiones": [decision_given(d, "DECISION-P103 otra cosa")]}, "--sin-rotar")
    if rc != 0:
        p.append(f"close.py over the mixed logs {said(rc, out)}")
    else:
        for n, t in before.items():
            old_part = t[t.index("\n## ") + 1:]
            if not read(pd / n).endswith(old_part):
                p.append(f"the earlier entries of {n} did not stay byte for byte as they were after the close")
        after_ids = [x.id for x in parse.decisions(read(pd / "decisiones.md")) if "DECISION-P103" not in x.title]
        if after_ids != ids:
            p.append(f"the identifiers of the earlier decisions changed: {ids} → {after_ids}")

    # the rotation: a sesiones.md over 100 KB archives whole, as the package plans it
    text = big_sessions()
    root = new_root(mixed=True, sessions_text=text)
    pd = root / PROJECT
    names = [x.name for x in pd.iterdir()]
    plan = write.plan_rotation(text, "sesiones", d, names, lambda n: read(pd / n) if (pd / n).is_file() else None)
    if plan is None or plan.reason != "bytes" or plan.archive_text != text:
        raise flow.Montaje(f"the package does not plan to archive the big sesiones.md whole by its size: {plan and plan.reason}")
    rc, out, data = close(root, {"sesion": f"## {d}\nTema: SESION-P103 rotación.\nAvances: uno.\ndos.\n"
                                           "Sesión de: Ana Pérez · plugin 2.2.8"})
    if rc != 0:
        p.append(f"close.py over a sesiones.md over 100 KB {said(rc, out)}")
    else:
        rot = [r for r in data.get("rotados") or [] if isinstance(r, dict) and "sesiones" in str(r.get("de"))]
        arch = pd / plan.archive
        if not rot:
            p.append(f"close.py did not archive the sesiones.md over 100 KB: rotados {data.get('rotados')}")
        elif not arch.is_file() or read(arch) != plan.archive_text:
            p.append(f"the archive {plan.archive} is not the log whole, as the package plans it")
        live = read(pd / "sesiones.md")
        if "SESION-P103 rotación" not in live or "el tema 0." in live:
            p.append("the live sesiones.md after the rotation does not carry only the new entry")

    # writing.md shows the new form
    w = read(WRITING)
    if not re.search(r"^Decidió:[^\n]*\n\nPor qué:[^`]*?[^\n]\n\nDescartado:[^\n]*\n\nReemplaza:[^\n]*\n\nAfecta a:", w, re.M):
        p.append("writing.md's format of decisiones.md does not show a blank line between each field")
    if not re.search(r"^Tema:[^\n]*\n\nAvances:\s*\n(?:- [^\n]+\n){2,}\n(?:Escribió:[^\n]*\n\n)?(?:Publicó:[^\n]*\n\n)?Sesión de:", w, re.M):
        p.append("writing.md's format of sesiones.md does not show a blank line between each field and «Avances» in bullets")
    rep.escenario("Lo escrito no se toca", p)


def scenarios(rep):
    scenario_1(rep)
    scenario_2(rep)
    scenario_3(rep)
    scenario_4(rep)


if __name__ == "__main__":
    flow.principal("P103", scenarios)
