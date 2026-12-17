#!/usr/bin/env python3
"""The configuration audit, on request: it proposes, with its evidence, the state of what GitHub lets one see.

With what `collect_github.py --auditoria` read from each repository, it proposes the state of R1 (without a pull request
nothing reaches the default branch, squash only and nobody bypasses the rule), R2 (the check «pruebas de aceptación» is
required), R3 (the secrets control is required), R6 (each pull request merged since the last audit starts with its piece,
«Escenarios · », «Kit · », is a revert or a bot's), PL1 (the organization requires two-step verification and has a
paid plan) and PL2 (two people administer it), next to the state each row has now, and lists what the API does not see,
for whoever administers. What it cannot read it says as «sin comprobar», with the reason: it never guesses it; nor what
depends on the branch's classic protection when that could not be read, unless the rulesets or its required checks,
which are read apart, already prove it. It writes
nothing without --escribir, which is the yes of whoever accepts: then it changes those rows in the file of «Configuración de
plataforma» and of «Configuración de repositorios» with today's date, in a single write per file, without touching the
others nor those that say «excepción» or «no aplica», and names what it could not write. The sections «Cómo se trabaja» and «Huecos aceptados»
(P106) are the project's: it never reads a row there as a PL or R row nor writes in them, and it says when a gap's
identifier is not H1, H2…. Without those files it proposes
anyway; only --escribir needs them. Python 3.9, no dependencies.

Use:  audit.py <raíz> <área/proyecto> --datos <json> [--datos <json> …] [--json] [--escribir]

  --json      instead of the text, {"filas": {"R1": {"estado", "evidencia", "actual"}, …}, "sin_api": ["PL3", …],
              "escrita", "sin_tocar", "no_escritas", "huecos_no_validos"} (#2026-11-27-15; the last, P106); with several repositories, the repository rows
              go as «R1 · owner/repo»

Exits with 0, with 3 if some row stays «sin comprobar» and with 2 if it cannot read the root or the data, or if with
--escribir there is no configuration to write in.
"""
import argparse, json, pathlib, re, sys

sys.path.append(str(pathlib.Path(__file__).resolve().parent))   # follow_up.py and collect_github.py, beside it
import follow_up as S  # noqa: E402  (the same reading of the memory)
from collect_github import (CONTROL, control, is_kit, in_acceptance, harness, pieces_in_title, piece, reverted,  # noqa: E402
                            ID)

MEETS, FAILS, UNCHECKED = "cumple", "no cumple", "sin comprobar"
PLATFORM_ROWS, REPOSITORY_ROWS = ("PL1", "PL2"), ("R1", "R2", "R3", "R6")
NO_API = ("PL3", "PL4", "PL5", "PL6", "PL7", "R4", "R5", "R7")   # the template's, with no file to read
ROW = re.compile(r"^\s*\|\s*((?:PL|R)\d+)\s*\|")
# The sections the project fills for the kit since 2.3.0 (P106): never read as PL or R rows, and never written.
KIT_SECTIONS, GAPS = ("como se trabaja", "huecos aceptados"), "huecos aceptados"
GAP_ID = re.compile(r"H\d+")
SECRETS = re.compile(r"\w*(?:secret|gitleaks|trufflehog)\w*", re.I)
UNTOUCHABLE = ("excepcion", "no aplica")


# ---------- the pull requests (from follow_up.py until 1.32.5: the short follow-up of 2.0.0 does not use them) ----------
def is_bot(pr):
    return str(pr.get("user") or "").endswith("[bot]")


def control_of(data):
    return control(data.get("control"))


def pr_template(file):
    """GitHub's pull request template, which a «Kit · » may bring (2.3.8, P128): «pull_request_template.md» in the root,
    .github/ or docs/, whatever its case, or a file of .github/PULL_REQUEST_TEMPLATE/. Only for that rule: is_kit does
    not change."""
    a = (file or "").lower()
    return bool(re.match(r"^(\.github/|docs/)?pull_request_template\.md$", a)) or a.startswith(".github/pull_request_template/")


def classify(pr, plan_ids, c):
    """What a merged pull request is: ("pieza", [ids]), ("reversion", [ids]), ("escenarios", [ids]), ("kit", []),
    ("bot", []) or ("fuera", [reason])."""
    title, files = pr.get("title") or "", pr.get("files") or []
    only_workflows = bool(files) and all(a.startswith(".github/workflows/") for a in files)
    n, inner = reverted(title)
    if n:
        ids = pieces_in_title(inner)
        outside = [i for i in ids if i not in plan_ids]
        if outside:
            return ("fuera", [f"{'revierte' if n % 2 else 'devuelve'} {', '.join(outside)}, que el plan no tiene"])
        return ("reversion", ids) if n % 2 else ("pieza", ids)
    m = re.match(r"^\s*Escenarios\s*·\s*(.*)$", title)
    if m:
        ids = [piece(x) for x in re.findall(ID, m.group(1).split("·")[0])]
        foreign = [a for a in files if not in_acceptance(a, c) and a != c.get("ACTIVAS")]
        if foreign:
            return ("fuera", [f"«Escenarios · » que toca fuera de las pruebas de aceptación ({', '.join(foreign[:3])})"])
        return ("escenarios", ids)
    if re.match(r"^\s*Kit\s*·", title):
        foreign = [a for a in files if not is_kit(a, c) and a not in (c.get("ACTIVAS"), c.get("CONFIG"))
                  and not harness(a, c) and not pr_template(a)]
        if foreign:
            return ("fuera", [f"«Kit · » que cambia código ({', '.join(foreign[:3])})"])
        return ("kit", [])
    if only_workflows:
        return ("kit", [])
    ids = pieces_in_title(title)
    if ids:
        foreign = [i for i in ids if i not in plan_ids]
        return ("fuera", [f"nombra {', '.join(foreign)}, que el plan no tiene"]) if foreign else ("pieza", ids)
    if is_bot(pr):
        return ("bot", [])
    return ("fuera", ["sin pieza"])


def load_data(paths):
    out = []
    for r in paths:
        try:
            d = json.loads(pathlib.Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise S.Failure(f"cannot read the data of {r}: {e}")
        for x in (d if isinstance(d, list) else [d]):
            if not isinstance(x, dict) or not x.get("repo"):
                raise S.Failure(f"{r} is not the output of collect_github.py")
            out.append(x)
    return out


def rule(rules, kind):
    return next((r for r in rules or [] if isinstance(r, dict) and r.get("type") == kind), None)


def checks(rules):
    r = [x for x in rules or [] if isinstance(x, dict) and x.get("type") == "required_status_checks"]
    return [c.get("context") if isinstance(c, dict) else c for x in r
            for c in (x.get("parameters") or {}).get("required_status_checks") or []]


def without_classic(d, what, checks=False):
    """If the classic protection could not be read, what the rulesets do not prove stays «sin comprobar»: it may be the one
    that meets it. None if it was read (or there is none), and with checks, also if its required checks were read."""
    if d.get("clasica") not in ("sin leer", "solo checks") or (checks and d.get("clasica") == "solo checks"):
        return None
    return UNCHECKED, f"{what}; {d.get('clasica_motivo') or 'la protección clásica no se pudo leer'}, y puede que ella lo exija"


def r1(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    branch = d.get("rama") or "la rama principal"
    pr = rule(d["reglas"], "pull_request")
    if pr is None:
        return without_classic(d, f"los rulesets de {branch} no exigen pull request") or \
            (FAILS, f"la regla de {branch} no exige pull request")
    methods = (pr.get("parameters") or {}).get("allowed_merge_methods")
    aj = d.get("ajustes") or {}
    if methods != ["squash"] and any(aj.get(k) is None for k in ("allow_merge_commit", "allow_squash_merge", "allow_rebase_merge")):
        return UNCHECKED, ("no se leyeron los métodos de unión del repositorio: GitHub los da solo con permiso de escritura en el "
                     "contenido")
    only_squash = methods == ["squash"] or (aj.get("allow_squash_merge") and aj.get("allow_merge_commit") is False
                                            and aj.get("allow_rebase_merge") is False)
    if not only_squash:   # the classic protection does not choose the merge method: no need to read it
        return FAILS, (f"la regla de {branch} exige pull request pero deja unir con "
                           f"{', '.join(methods or ['cualquier método'])} y el repositorio no admite solo squash")
    if d.get("bypass") is None:
        return UNCHECKED, f"la regla de {branch} exige pull request y solo squash; quién se la puede saltar: {d.get('bypass_motivo') or 'sin leer'}"
    if d["bypass"]:
        who = ", ".join(str(b.get("actor_type") or "") + (f" {b.get('actor_id')}" if b.get("actor_id") else "")
                          for b in d["bypass"] if isinstance(b, dict))
        return without_classic(d, f"los rulesets de {branch} se los pueden saltar: {who}") or \
            (FAILS, f"la regla de {branch} exige pull request y solo squash, pero se la pueden saltar: {who}")
    return MEETS, f"la regla de {branch} exige pull request, solo squash, y nadie se la puede saltar"


ONLY_THE_CHECK = "se mira solo que el check sea obligatorio en la regla; que las pruebas pasen lo ven el check y quien une"


def r2(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    branch = d.get("rama") or "la rama principal"
    cs = checks(d["reglas"])
    if any(S.fold(c) == S.fold(S.CHECK) for c in cs):
        return MEETS, f"la regla de {branch} exige los checks: {', '.join(cs)} ({ONLY_THE_CHECK})"
    missing = f"la regla de {branch} exige {('los checks: ' + ', '.join(cs)) if cs else 'ningún check'}; falta «{S.CHECK}»"
    return without_classic(d, missing, checks=True) or (FAILS, f"{missing} ({ONLY_THE_CHECK})")


def r3(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    cs = checks(d["reglas"])
    s = [c for c in cs if SECRETS.search(S.fold(c))]
    if s:
        return MEETS, f"el control de secretos es obligatorio: {', '.join(s)}"
    missing = f"ningún check obligatorio es de secretos ({', '.join(cs) or 'no hay checks obligatorios'})"
    m = SECRETS.search(S.fold(d.get("como_se_prueba") or ""))
    if cs and m:   # «Cómo se prueba» names the secrets, and no check carries that name: they may run inside another
        return UNCHECKED, f"{missing}; «Cómo se prueba» del CLAUDE.md dice «{m.group(0)}», y puede que corra dentro de otro check"
    no_claude = d.get("como_se_prueba_motivo") or ""
    if cs and d.get("como_se_prueba") is None and no_claude and no_claude != "el repositorio no tiene CLAUDE.md":
        return UNCHECKED, f"{missing}; {no_claude}, que diría si corren dentro de otro check"
    return without_classic(d, missing, checks=True) or (FAILS, missing)


def r6(d, ids):
    since = d.get("desde") or "la última auditoría"
    if not (d.get("completo") or {}).get("prs"):
        m = (d.get("completo_motivo") or {}).get("prs") or "no se leyó entera"
        return UNCHECKED, f"la lista de pull requests desde {since} {m}: puede faltar alguno"
    c = control_of(d)
    bad = []
    for p in d.get("prs") or []:
        if not p.get("merged_at"):
            continue
        kind, what = classify(p, ids, c)
        if kind == "fuera" and (what[0] == "sin pieza" or what[0].startswith("«Kit · »")):
            bad.append(f"#{p['number']} «{p.get('title')}» ({what[0]})")
    if bad:
        return FAILS, f"unidos desde {since} sin el identificador de su pieza: {'; '.join(bad)}"
    return MEETS, f"todos los pull requests unidos desde {since} empiezan por su pieza, «Escenarios · » o «Kit · », son reversiones o de bots"


def pl1(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (FAILS if "cuenta personal" in m else UNCHECKED), m
    if o.get("dos_pasos") is None:
        return UNCHECKED, (f"la organización {o.get('login')} no deja ver si pide verificación en dos pasos: hace falta "
                     "el token de quien la administra")
    if o.get("dos_pasos") is False:
        return FAILS, f"la organización {o.get('login')} no pide verificación en dos pasos"
    plan = o.get("plan")
    if not plan:
        return UNCHECKED, f"la organización {o.get('login')} pide verificación en dos pasos; su plan no se deja ver"
    if S.fold(plan) == "free":
        return FAILS, f"la organización {o.get('login')} pide verificación en dos pasos, pero su plan (free) no permite reglas en repositorios privados"
    return MEETS, f"la organización {o.get('login')} pide verificación en dos pasos y su plan es {plan}"


def pl2(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (FAILS if "cuenta personal" in m else UNCHECKED), m
    ps = [p for p in o.get("propietarios") or [] if p]
    if len(ps) >= 2:
        return MEETS, f"administran la organización {o.get('login')}: {', '.join(ps)}"
    if not o.get("propietarios_completo", True):
        return UNCHECKED, f"la lista de propietarios de {o.get('login')} llegó al límite"
    if o.get("dos_pasos") is None:   # without the owner's data, GitHub may not show the hidden owners
        return UNCHECKED, (f"se ven como propietarios de {o.get('login')} solo {', '.join(ps) or 'nadie'}, y puede haber ocultos: "
                     "hace falta el token de quien la administra")
    return FAILS, f"administra la organización {o.get('login')} solo {', '.join(ps) or 'nadie que se vea'}"


# ---------- the configuration ----------
def sections_of(text):
    """Each line's «## » section, folded ("" before the first)."""
    out, now = [], ""
    for l in text.split("\n"):
        if l.startswith("## "):
            now = S.fold(l[3:].strip())
        out.append(now)
    return out


def config_lines(text):
    """The file's lines, with those of the kit's sections («Cómo se trabaja», «Huecos aceptados») blank, so that a row
    there is never taken for a PL or R row and line numbers stay those of the file (P106)."""
    return [("" if sec in KIT_SECTIONS else l) for l, sec in zip(text.split("\n"), sections_of(text))]


def invalid_gaps(texts):
    """[(path, id)] of the rows of «Huecos aceptados» whose identifier is not H1, H2… (the example row, in brackets,
    is no gap)."""
    out = []
    for rel, text in texts.items():
        lines, secs = text.split("\n"), sections_of(text)
        for n, l in enumerate(lines):
            if secs[n] != GAPS or not l.strip().startswith("|"):
                continue
            first = cells(l)[0]
            if first in ("#", "") or set(first) <= set("-: ") or first.startswith("["):
                continue
            if not GAP_ID.fullmatch(first):
                out.append((rel, first))
    return out


def tables(text):
    """[(header line, [line number of each PL*/R* row])] of the file's tables, outside the kit's sections."""
    out, lines = [], config_lines(text)
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            rows = [n for n in range(i + 2, j) if ROW.match(lines[n])]
            if rows:
                out.append((i, rows))
            i = j
        else:
            i += 1
    return out


def cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def column(headers, repo, n_repos):
    """A repository's column in the repositories table: the one that names it; with only one, the last."""
    c = [S.fold(t.strip("`[] ")) for t in headers]
    if S.fold(repo) in c:
        return c.index(S.fold(repo))
    return len(headers) - 1 if n_repos == 1 and len(headers) > 3 else None


def propose(root, project, data):
    sec = S.section(root, project)
    try:
        plan, _ = S.load_plan(root, sec)
        ids = [p["id"] for p in plan["piezas"]]
    except S.Failure:
        ids = []
    repos = sec.repositories or [d.get("repo") for d in data]
    by_repo = {str(d.get("repo") or "").lower(): d for d in data}
    several = len(repos) > 1
    rows = {}   # name in the JSON: (row, repo or None, state, evidence)
    for repo in repos:
        d = by_repo.get(str(repo).lower())
        for f, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R6", lambda x: r6(x, ids))):
            if d is None:
                e = (UNCHECKED, "no se recogió con collect_github.py --auditoria")
            elif not d.get("acceso"):
                e = (UNCHECKED, d.get("motivo") or "sin acceso al repositorio")
            else:
                e = fn(d)
            rows[f"{f} · {repo}" if several else f] = (f, repo, e[0], e[1])
    org = next((d for d in data if d.get("acceso") and (d.get("organizacion") or "cuenta personal" in (d.get("organizacion_motivo") or ""))), None) \
        or next((d for d in data if d.get("acceso")), None)
    for f, fn in (("PL1", pl1), ("PL2", pl2)):
        if org is None:
            e = (UNCHECKED, "no se pudo leer ningún repositorio")
        elif "organizacion" not in org:
            e = (UNCHECKED, "los datos no son de collect_github.py --auditoria")
        else:
            e = fn(org)
        rows[f] = (f, None, e[0], e[1])
    return sec, rows, repos


def config_files(sec):
    """[(what, path)] of the section's lines that have one, and [key] of those that do not."""
    out, missing_keys = [], []
    for k, what in ((S.PLATFORM, "plataforma"), (S.REPOSITORY_CONFIG, "repositorios")):
        r = S.section_path(sec, k)
        (out.append((what, r)) if r else missing_keys.append(k))
    return out, missing_keys


def read_config(root, sec):
    """{path: text} of the configuration files that can be read, and [(path, why)] of those that cannot."""
    texts, bad = {}, []
    for _, rel in config_files(sec)[0]:
        if rel in texts:
            continue
        try:
            t = S.read(S.in_root(root, rel))
        except S.Failure as e:
            t, why = None, str(e)
        else:
            why = "no se puede leer"
        if t is None:
            bad.append((rel, why))
        else:
            texts[rel] = t
    return texts, bad


def locate(sec, texts, rows, repos):
    """Where each proposed row goes: {name: (path, line number, column, current cell)}, and {name: why not}."""
    whats = {}
    for what, rel in config_files(sec)[0]:
        whats.setdefault(rel, set()).add(what)
    where, reason = {}, {}
    for rel, text in texts.items():
        lines = text.split("\n")
        for i_head, ns in tables(text):
            headers = cells(lines[i_head])
            for n in ns:
                c = cells(lines[n])
                for k, (row, repo, _, _) in rows.items():
                    if c[0] != row or k in where:
                        continue
                    if row.startswith("PL") and "plataforma" in whats[rel]:
                        where[k] = (rel, n, len(c) - 1, c[-1])
                    elif row.startswith("R") and "repositorios" in whats[rel]:
                        col = column(headers, repo, len(repos))
                        if col is not None and col < len(c):
                            where[k] = (rel, n, col, c[col])
                        else:
                            reason[k] = f"la tabla de {rel} no tiene la columna de {repo}"
    for k, (row, _, _, _) in rows.items():
        if k not in where and k not in reason:
            reason[k] = (f"{', '.join(texts)} no {'tienen' if len(texts) > 1 else 'tiene'} la fila {row}" if texts
                         else "no hay archivo de configuración que leer")
    return where, reason


def without_api(texts, proposed):
    seen, out = set(), []
    for text in texts.values():
        for l in config_lines(text):
            m = ROW.match(l)
            if m and m.group(1) not in proposed and m.group(1) not in seen:
                seen.add(m.group(1))
                out.append(m.group(1))
    return out if texts else list(NO_API)


def untouchable(cell):
    return any(S.fold(cell).startswith(x) for x in UNTOUCHABLE)


def write(root, rows, where, today_):
    """Puts «<estado> · today» in the proposed rows that can be written (not the «sin comprobar» ones nor those that say
    «excepción» or «no aplica») and «actualizado:» to today, one write per file. Returns the rows written."""
    written, by_file = [], {}
    for k, (row, repo, state, _) in rows.items():
        if k not in where or state == UNCHECKED or untouchable(where[k][3]):
            continue
        rel, n, col, _ = where[k]
        by_file.setdefault(rel, []).append((n, col, f"{state} · {today_}", k))
    for rel, changes in by_file.items():
        p = S.in_root(root, rel)
        text = S.read(p)
        lines = text.split("\n")
        for n, col, value, k in changes:
            c = cells(lines[n])
            c[col] = value
            lines[n] = "| " + " | ".join(c) + " |"
            written.append(k)
        out = "\n".join(lines)
        if out.startswith("---"):
            out = re.sub(r"^(actualizado:\s*).*$", lambda m: m.group(1) + today_, out, count=1, flags=re.M)
        if out != text:
            tmp = p.with_name(p.name + ".tmp")
            tmp.write_text(out, encoding="utf-8")
            tmp.replace(p)
    return written


# ---------- what blocks, besides the rows (2.3.0, P107) ----------
# Nothing of this is written in the configuration: the CI budget is a warning, Claude Approvals is judged against what
# step 5 of «Cómo se trabaja» declares, and R5, R10 and R11, on which step 6 rests, are shown as checked by hand.
BUDGET, SAMPLE_SIZE, ACTIONS = 600, 10, "github-actions"
BY_HAND = ("R5", "R10", "R11")
RECOLLECT = "sin comprobar: hay que recoger de nuevo con collect_github.py --auditoria"
WHEN = re.compile(r"^(no cumple|cumple)\s*·\s*(\d{4}-\d{2}-\d{2})(?:\s*·\s*(.+?))?\s*$", re.I)


def seconds(iso):
    import datetime
    try:
        return datetime.datetime.strptime(str(iso)[:19], "%Y-%m-%dT%H:%M:%S").timestamp()
    except (TypeError, ValueError):
        return None


def minutes(secs):
    return int(-(-secs // 60))


def budget(repo, d, limit=BUDGET, by_wait=frozenset()):
    """(lines, json) of the time each sampled pull request's GitHub Actions checks took, by suite. Since 2.4.0 (P134)
    it is the fallback: a pull request whose wait from ready to green is known (by_wait) is warned about there, against
    the row «Presupuesto de pruebas» (limit, in seconds), and not here."""
    head = (f"Presupuesto de la CI de {repo} (diez minutos por tanda de checks)" if limit == BUDGET else
            f"Presupuesto de la CI de {repo} ({minutes(limit)} minutos por tanda de checks, de «Presupuesto de pruebas»)")
    if d is None or not d.get("acceso"):
        why = "no se recogió" if d is None else (d.get("motivo") or "sin acceso")
        return [f"{head}: sin comprobar ({why})."], {"estado": UNCHECKED, "motivo": why}
    merged = [p for p in d.get("prs") or [] if isinstance(p, dict) and p.get("merged_at")]
    if any("checks" not in p for p in merged):
        return [f"{head}: {RECOLLECT}; los datos no traen los checks."], {"estado": UNCHECKED, "motivo": RECOLLECT}
    L, j = [], {"miro": 0, "de": len(merged), "avisos": [], "sin_tiempo": [], "sin_checks": [], "no_leidos": {},
                "mas_lento": None}
    if not (d.get("completo") or {}).get("prs", True):
        L.append(f"{head}: la lista de pull requests no se leyó entera ({(d.get('completo_motivo') or {}).get('prs') or 'sin motivo'}).")
    if not merged:
        L.append(f"{head}: ningún pull request que medir desde {d.get('desde') or 'la última auditoría'}.")
        j["estado"] = "nada que medir"
        return L, j
    sampled = [p for p in merged if p.get("checks_motivo") != "fuera de la muestra"]
    j["miro"] = len(sampled)
    waited = [p for p in sampled if p.get("number") in by_wait]
    L.append(f"{head}: miré {len(sampled)} de {len(merged)} pull requests unidos, los más recientes"
             + (f"; {len(waited)} se miden por su espera de listo a verde, en «Minutos de pruebas»." if waited else "."))
    j["por_espera"] = [p.get("number") for p in waited]
    sampled = [p for p in sampled if p.get("number") not in by_wait]
    slowest = None
    for p in sorted(sampled, key=lambda x: x.get("merged_at") or "", reverse=True):
        n = p.get("number")
        if p.get("checks") is None:
            why = p.get("checks_motivo") or "sin motivo"
            L.append(f"- #{n}: no se pudo leer cuánto tardaron ({why}).")
            j["no_leidos"][str(n)] = why
            continue
        actions = [c for c in p["checks"] if isinstance(c, dict) and c.get("app") == ACTIONS]
        timed, suites = [], {}
        for c in actions:
            a, b = seconds(c.get("started_at")), seconds(c.get("completed_at"))
            if a is None or b is None:
                L.append(f"- #{n}: sin tiempo: {c.get('name') or 'un check sin nombre'}.")
                j["sin_tiempo"].append({"pr": n, "check": c.get("name")})
                continue
            timed.append(c)
            suites.setdefault(c.get("suite"), []).append((a, b, c.get("name") or ""))
        if not suites:
            L.append(f"- #{n}: sin checks que medir.")
            j["sin_checks"].append(n)
            continue
        worst = None
        for runs in suites.values():
            took = max(b for _, b, _ in runs) - min(a for a, _, _ in runs)
            name = max(runs, key=lambda r: r[1] - r[0])[2]
            if worst is None or took > worst[0]:
                worst = (took, name)
        if slowest is None or worst[0] > slowest[1]:
            slowest = (n, worst[0], worst[1])
        if worst[0] > limit:
            L.append(f"- #{n}: sus checks tardaron {minutes(worst[0])} min; el más lento, «{worst[1]}». "
                     "Pasa del presupuesto: es un aviso, no cambia ninguna fila.")
            j["avisos"].append({"pr": n, "minutos": minutes(worst[0]), "check": worst[1]})
    if slowest:
        j["mas_lento"] = {"pr": slowest[0], "minutos": minutes(slowest[1]), "check": slowest[2]}
    if slowest and not j["avisos"]:
        L.append(f"- Dentro del presupuesto: el más lento, #{slowest[0]}, {minutes(slowest[1])} min.")
    j["estado"] = "avisa" if j["avisos"] else ("dentro del presupuesto" if slowest else
                                               "medido por la espera" if waited else "sin checks que medir")
    return L, j


# ---------- what the tests cost (2.4.0, P134) ----------
# Against the row «Presupuesto de pruebas» of the configuration, or the template's values. A warning and a proposal,
# never a block, and nothing is written.
LIMITS = {"borrador": 4, "listo": 10, "unido": 60}
LIMIT_TERMS = {"borrador": r"borrador\D{0,40}?(\d+)\s*min", "listo": r"listo a verde\D{0,40}?(\d+)\s*min",
               "unido": r"(\d+)\s*min\w*\s+por\s+pull request unido"}
WINDOW_DAYS, AT_LEAST = 14, 5


def limits(texts):
    """({borrador, listo, unido} in minutes, where they come from): the configuration's row, or the template's."""
    for rel, text in texts.items():
        for l in text.split("\n"):
            c = cells(l) if l.strip().startswith("|") else []
            if len(c) >= 2 and S.fold(c[0]) == "presupuesto de pruebas":
                got, unread = {}, []
                for k, rx in LIMIT_TERMS.items():
                    m = re.search(rx, S.fold(c[1]))
                    got[k] = int(m.group(1)) if m else LIMITS[k]
                    if not m:
                        unread.append(k)
                return got, f"la fila «Presupuesto de pruebas» de {rel}" + (
                    f" (sin leer en ella, de la plantilla: {', '.join(unread)})" if unread else "")
    return dict(LIMITS), "la plantilla del kit (la configuración no tiene la fila «Presupuesto de pruebas»)"


def job_minutes(j):
    """A job's minutes as GitHub bills a standard Linux runner: rounded up to the minute; a self-hosted one, zero. None
    without its times."""
    if j.get("propio"):
        return 0
    a, b = seconds(j.get("started_at")), seconds(j.get("completed_at"))
    return None if a is None or b is None else minutes(max(0, b - a))


def run_minutes(r):
    """(minutes, jobs without time) of a run, every attempt's jobs added."""
    ms = [job_minutes(j) for j in r.get("trabajos") or [] if isinstance(j, dict)]
    return sum(m for m in ms if m is not None), sum(1 for m in ms if m is None)


def wait_of(p):
    """(minutes, workflows left out) from the last «ready» until every workflow is green on the merged commit: per
    workflow, its first green run at or after «ready», and the wait is the latest of them (a re-run after it, as an
    edit of the description makes, does not stretch it). None if the control has no green after «ready»; a workflow
    with no green after it is left out and named."""
    ready = seconds(p.get("listo_en"))
    if ready is None:
        return None, []
    runs = [r for r in p.get("corridas") or [] if isinstance(r, dict) and r.get("head_sha") == p.get("head_sha")]
    first, seen = {}, set()
    for r in runs:
        seen.add(r.get("workflow"))
        t = seconds(r.get("actualizada"))
        if r.get("conclusion") == "success" and t is not None and t >= ready:
            first[r.get("workflow")] = min(t, first.get(r.get("workflow"), t))
    if CONTROL not in first:
        return None, []
    return minutes(max(first.values()) - ready), sorted(w for w in seen if w and w not in first)


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    k = len(xs) // 2
    return xs[k] if len(xs) % 2 else (xs[k - 1] + xs[k]) / 2


def show(x):
    return "—" if x is None else (str(int(x)) if float(x).is_integer() else f"{x:.1f}")


def measured(d):
    """(measured pull requests with their measure, unchecked [(number, why)]) of a repository's data."""
    ok, unchecked = [], []
    for p in sorted([p for p in d.get("prs") or [] if isinstance(p, dict) and p.get("merged_at") and "corridas" in p],
                    key=lambda x: x.get("merged_at") or "", reverse=True):
        why = p.get("corridas_motivo") or ""
        if why == "fuera de la muestra":
            continue
        if p.get("corridas") is None:
            unchecked.append((p.get("number"), why or "sin corridas"))
            continue
        if not p.get("corridas_completo"):
            unchecked.append((p.get("number"), "su lista de corridas no se leyó entera" + (f" ({why})" if why else "")))
            continue
        runs = [r for r in p["corridas"] if isinstance(r, dict)]
        total, untimed = 0, 0
        for r in runs:
            m, u = run_minutes(r)
            total, untimed = total + m, untimed + u
        drafts = [run_minutes(r)[0] for r in runs if r.get("nivel") == "borrador"]
        ok.append({"pr": p.get("number"), "unido": p.get("merged_at"), "minutos": total, "sin_tiempo": untimed,
                   "borrador": drafts, "espera": wait_of(p)[0], "fuera": wait_of(p)[1], "trivial": bool(p.get("trivial")),
                   "con_nivel": any(r.get("nivel") for r in runs), "main": p.get("main"),
                   "main_motivo": p.get("main_motivo") or ""})
    return ok, unchecked


def tests_minutes(repo, d, lim, source, today):
    """(lines, json, numbers of the pull requests whose wait is known) of what the tests cost (P134)."""
    head = f"Minutos de pruebas de {repo}"
    if d is None or not d.get("acceso"):
        return [], {"estado": UNCHECKED}, set()
    ok, unchecked = measured(d)
    if not ok and not unchecked:
        return [], {"estado": "sin datos de corridas"}, set()
    L = ["", f"{head} (estimados como los cobra GitHub: cada trabajo redondeado al minuto, uno propio a cero):"]
    L.append(f"- Presupuesto, de {source}: borrador {lim['borrador']} min por corrida; de listo a verde {lim['listo']} min; "
             f"{lim['unido']} min por pull request unido, sin la corrida de main de su unión, que se mide aparte.")
    levels = any(x["con_nivel"] for x in ok)
    j = {"presupuesto": lim, "fuente": source, "prs": [], "sin_comprobar": {str(n): w for n, w in unchecked},
         "avisos": [], "propuestas": [], "triviales": {}, "con_nivel": levels}
    for x in ok:
        parts = [f"{x['minutos']} min estimados"]
        if x["borrador"]:
            parts.append(f"borrador {show(median(x['borrador']))} min por corrida (mediana de {len(x['borrador'])})")
        parts.append((f"de listo a verde {x['espera']} min" + (f" (sin verde tras «listo», fuera: {', '.join(x['fuera'])})"
                                                                  if x["fuera"] else ""))
                     if x["espera"] is not None
                     else "de listo a verde sin medir (no se sabe cuándo se marcó listo o no hay verde del control)")
        if isinstance(x["main"], dict) and x["main"].get("sin_corrida"):
            parts.append(f"main sin corrida propia: {x['main']['sin_corrida']}")
        elif isinstance(x["main"], dict):
            parts.append(f"main {x['main'].get('conclusion') or 'sin terminar'}")
        if x["sin_tiempo"]:
            parts.append(f"{x['sin_tiempo']} trabajos sin tiempo, a cero")
        L.append(f"- #{x['pr']}: " + "; ".join(parts) + ".")
        j["prs"].append({k: x[k] for k in ("pr", "minutos", "borrador", "espera", "trivial")})
    for n, why in unchecked:
        L.append(f"- #{n}: sin comprobar ({why}); no cuenta en las medianas.")
    meds = {"unido": median([x["minutos"] for x in ok]), "borrador": median([m for x in ok for m in x["borrador"]]),
            "listo": median([x["espera"] for x in ok if x["espera"] is not None])}
    j["medianas"] = meds
    if ok:
        L.append(f"- Medianas de {len(ok)} pull requests: {show(meds['unido'])} min por pull request unido; "
                 + (f"borrador {show(meds['borrador'])} min por corrida; " if levels else "")
                 + f"de listo a verde {show(meds['listo'])} min.")
    if ok and not levels:
        L.append("- Las corridas de borrador no se pueden separar: sus corridas no traen el nivel (un control anterior al "
                 "kit 2.4); los minutos y la espera se miden igual.")
    for x in ok:
        if x["espera"] is not None and x["espera"] > lim["listo"]:
            L.append(f"- #{x['pr']}: de listo a verde tardó {x['espera']} min y pasa del presupuesto de {lim['listo']} min. "
                     "Es un aviso, no cambia ninguna fila.")
            j["avisos"].append({"pr": x["pr"], "espera": x["espera"]})
    triv = [x for x in ok if x["trivial"]]
    if triv:
        tm = sum(x["minutos"] for x in triv)
        L.append(f"- Pull requests triviales (solo Markdown, o solo la versión): {len(triv)}, con {tm} min. Cuentan como "
                 "los demás: no se les exime de nada.")
        j["triviales"] = {"cuantos": len(triv), "minutos": tm}
    # The last two weeks: with at least five measured, a median over its budget asks for a change, in order.
    since = today_minus(today, WINDOW_DAYS)
    window = [x for x in ok if (x["unido"] or "")[:10] >= since]
    if len(window) >= AT_LEAST:
        wm = {"unido": median([x["minutos"] for x in window]),
              "borrador": median([m for x in window for m in x["borrador"]]),
              "listo": median([x["espera"] for x in window if x["espera"] is not None])}
        names = {"unido": "por pull request unido", "borrador": "por corrida en borrador", "listo": "de listo a verde"}
        over = [f"{names[k]}: mediana {show(wm[k])} min, presupuesto {lim[k]}" for k in ("unido", "borrador", "listo")
                if wm[k] is not None and wm[k] > lim[k]]
        if over:
            measure = "; ".join(over)
            L.append(f"- En las dos últimas semanas ({len(window)} pull requests unidos) pasa del presupuesto: {measure}. "
                     "Se propone, en este orden, cada uno solo si el anterior no basta:")
            L.append(f"  1. Una pieza técnica que abarate las pruebas (fixtures, caché, lo que más tarda), con su medida: {measure}.")
            L.append("  2. Repartir las pruebas en fragmentos en paralelo, si la espera sigue alta.")
            L.append("  3. Solo entonces, el modo escala, con una decisión que cambie «Modo de pruebas».")
            j["propuestas"] = ["pieza técnica", "fragmentos", "modo escala"]
            j["medida"] = measure
    return L, j, {x["pr"] for x in ok if x["espera"] is not None}


def today_minus(today, days):
    import datetime
    try:
        return (datetime.date.fromisoformat(today) - datetime.timedelta(days=days)).isoformat()
    except (TypeError, ValueError):
        return ""


def step5(texts):
    """What step 5 of «Cómo se trabaja» declares: ("solo comenta" | "no se usa", None) or (None, why it is not judged)."""
    found = {}
    for rel, text in texts.items():
        secs = sections_of(text)
        for l, sec in zip(text.split("\n"), secs):
            if sec == "como se trabaja" and l.strip().startswith("|"):
                c = cells(l)
                if c and c[0] == "5" and len(c) >= 6:
                    found[rel] = (c[4], c[5])
    if not found:
        return None, "paso 5 sin declarar: la configuración no tiene la sección «Cómo se trabaja»"
    if len(set(found.values())) > 1:
        return None, ("el paso 5 no dice lo mismo en " + " y en ".join(sorted(found)) + ": no se juzga Claude Ship")
    how, state = next(iter(found.values()))
    if S.fold(state).startswith("no aplica"):
        return None, f"el paso 5 está en «{state}»: no se juzga Claude Ship"
    if how.startswith("[") or not how:
        return None, "paso 5 sin declarar: «Cómo se hace» sigue entre corchetes"
    parts = [x.strip() for x in how.split(";") if x.strip()]
    # 2.3.1 (P112, #2026-12-09-3): after the two fixed values, an optional third «Evals: <texto>», which is not judged;
    # its text may carry «;» itself, so everything after it is its text unless another value starts there
    if len(parts) >= 3 and S.fold(parts[2]).startswith("evals:") and parts[2].split(":", 1)[1].strip() \
            and not any(S.fold(x).startswith(("evals:", "revisa:", "approve:")) for x in parts[3:]):
        parts = parts[:2]
    review = [x for x in parts if S.fold(x).startswith("revisa:")]
    approve = [x for x in parts if S.fold(x).startswith("approve:")]
    values = (S.fold(review[0].split(":", 1)[1].strip()) if len(review) == 1 else None,
              S.fold(approve[0].split(":", 1)[1].strip()) if len(approve) == 1 else None)
    if len(parts) != 2 or values[0] not in ("el kit", "claude ship") or values[1] not in ("no se usa", "solo comenta"):
        return None, f"el paso 5 dice «{how}», que no son sus dos valores fijos: no lo juzga"
    return values[1], None


def strip_yaml(text):
    """The policy's lines without comments and with each purpose's text blanked, and whether its brackets and quotes
    close (a file that does not is not read as a policy)."""
    out, depth, ok = [], 0, True
    for raw in text.split("\n"):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            ok = False
        line, q, buf = raw, None, []
        for i, ch in enumerate(line):
            if q:
                buf.append(ch)
                if ch == q:
                    q = None
                continue
            if ch == "#" and (i == 0 or line[i - 1] in " \t"):
                break
            if ch in "\"'":
                q = ch
            elif ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
                ok = ok and depth >= 0
            buf.append(ch)
        if q:
            ok = False
        line = re.sub(r"""(\bpurpose\s*:\s*)("[^"]*"|'[^']*'|[^,}\]]*)""", r"\1""", "".join(buf))
        out.append(line)
    return out, ok and depth == 0


APPROVES = re.compile(r"""(?<![\w/-])["']?claude["']?\s*:\s*["']?approves\b""")


def rule_purpose(raw, start, indent):
    """The `purpose` of the rule that starts at line `start` (a «- » at `indent`), up to the next rule."""
    for k in range(start, len(raw)):
        if k > start and re.match(r"^\s{0,%d}-\s" % indent, raw[k]):
            return None
        m = re.search(r"""\bpurpose\s*:\s*(?:"([^"]*)"|'([^']*)'|(.*?))\s*$""", raw[k])
        if m:
            return next(g for g in m.groups() if g is not None)
    return None


def approvals_in(text):
    """[where] of each `claude: approves` of a policy («en locals», or the purpose of its rule), whether a `mode:
    observe` is there, and whether it reads as a policy."""
    lines, ok = strip_yaml(text)
    raw = text.split("\n")
    top, where, observe = "", [], False
    rule_indent, rule_start = None, None
    for n, l in enumerate(lines):
        if re.match(r"^\s*-?\s*mode\s*:\s*[\"']?observe", l):
            observe = True
        m = re.match(r"^([A-Za-z_]\w*)\s*:", l)
        if m:
            top, rule_indent, rule_start = m.group(1), None, None
        elif top == "rules":
            d = re.match(r"^(\s*)-\s", l)
            if d and (rule_indent is None or len(d.group(1)) <= rule_indent):
                rule_indent, rule_start = len(d.group(1)), n
        if not APPROVES.search(l):
            continue
        if top == "locals":
            where.append("en locals")
        elif top == "rules" and rule_start is not None:
            purpose = rule_purpose(raw, rule_start, rule_indent)
            where.append(f"regla «{purpose}»" if purpose else "una regla sin purpose")
        else:
            where.append(f"en «{top or 'el archivo'}»")
    return where, observe, ok


def claude_ship(repo, d, declared, why_not):
    """(lines, json) of Claude Approvals' policies of a repository against what step 5 declares."""
    if d is None or not d.get("acceso"):
        return [f"Claude Ship en {repo}: Approve sin comprobar (no se recogió el repositorio)."], {"estado": UNCHECKED}
    if "politicas" not in d:
        return [f"Claude Ship en {repo}: Approve {RECOLLECT}; los datos no traen las políticas."], {"estado": UNCHECKED}
    pols, complete, motive = d.get("politicas"), d.get("politicas_completo"), d.get("politicas_motivo") or ""
    if pols is None:
        return ([f"Claude Ship en {repo}: Approve sin comprobar: {motive or 'no se pudo leer la lista de archivos'}."],
                {"estado": UNCHECKED, "motivo": motive})
    found, invalid, observe = [], [], set()
    for x in pols:
        w, obs, ok = approvals_in(x.get("texto") or "")
        found += [(x.get("path"), y) for y in w]
        if obs and w:
            observe.add(x.get("path"))
        if not ok:
            invalid.append(x.get("path"))
    paths = [x.get("path") for x in pols]
    reasons = ([motive] if not complete and motive else []) + \
              [f"{p} no se puede leer como política (corchetes o comillas sin cerrar)" for p in invalid]
    approving = "; ".join(f"{p}, {w}" for p, w in found)
    j = {"politicas": paths, "approves": [{"archivo": p, "donde": w} for p, w in found], "completo": bool(complete) and not invalid}
    if declared is None:
        seen = (f"encontré {len(paths)} política{'s' if len(paths) != 1 else ''} de Claude Approvals ({', '.join(paths)})"
                if paths else "no encontré ninguna política de Claude Approvals")
        seen += f", con claude: approves en {approving}" if found else (", ninguna con claude: approves" if paths else "")
        j["estado"] = "no se juzga"
        return [f"Claude Ship en {repo}: {why_not}. Lo que hay: {seen}."], j
    note = (f" Con mode: observe en {', '.join(sorted(observe))}, hoy Claude no aprueba, pero basta quitar esa línea para que apruebe."
            if observe else "")
    if declared == "solo comenta":
        if found:
            j["estado"] = FAILS
            return [f"Approve solo comenta: no cumple en {repo}: claude: approves en {approving}.{note}"], j
        if reasons:
            j["estado"] = UNCHECKED
            return [f"Approve solo comenta: sin comprobar en {repo}: {'; '.join(reasons)}."], j
        if not paths:
            j["estado"] = "no hay política"
            return [f"Claude Ship en {repo}: no hay política: Approve no está en uso, y el paso 5 debería decir "
                    "«Approve: no se usa»."], j
        j["estado"] = MEETS
        return [f"Approve solo comenta: cumple en {repo}: ninguna política lleva claude: approves ({', '.join(paths)})."], j
    if paths:
        j["estado"] = FAILS
        which = f"claude: approves en {approving}" if found else "ninguna lleva claude: approves"
        return [f"Approve no se usa: no cumple en {repo}: hay política de Claude Approvals ({', '.join(paths)}); {which}. "
                "La auditoría no ve si Approvals está apagado en los ajustes de Claude Ship, y el archivo lo vuelve a "
                "encender en cuanto se permita."], j
    if reasons:
        j["estado"] = UNCHECKED
        return [f"Approve no se usa: sin comprobar en {repo}: {'; '.join(reasons)}."], j
    j["estado"] = MEETS
    return [f"Approve no se usa: cumple en {repo}: la rama no tiene ninguna política de Claude Approvals."], j


def by_hand_cell(cell):
    c = (cell or "").strip()
    m = WHEN.match(c)
    if m:
        import datetime
        try:
            datetime.date.fromisoformat(m.group(2))
        except ValueError:
            return UNCHECKED, False
        who = (m.group(3) or "").strip()
        text = f"comprobado a mano · {m.group(2)} · {who or 'sin decir quién'}"
        return text + (": no cumple" if m.group(1).lower() == "no cumple" else ""), bool(who)
    if untouchable(c):
        return c, True
    return UNCHECKED, True


def by_hand(sec, texts, repos):
    """(lines, json) of R5, R10 and R11 of each repository, as the configuration says them; never written."""
    whats = {}
    for what, rel in config_files(sec)[0]:
        whats.setdefault(rel, set()).add(what)
    L, j, unnamed = [], {}, False
    for repo in repos:
        got = {}
        for rel, text in texts.items():
            if "repositorios" not in whats.get(rel, set()):
                continue
            lines = text.split("\n")
            for i_head, ns in tables(text):
                headers = cells(lines[i_head])
                col = column(headers, repo, len(repos))
                for n in ns:
                    c = cells(lines[n])
                    if c and c[0] in BY_HAND and c[0] not in got and col is not None and col < len(c):
                        got[c[0]] = c[col]
        parts, j[repo] = [], {}
        for r in BY_HAND:
            shown, named = by_hand_cell(got[r]) if r in got else (UNCHECKED, True)
            unnamed = unnamed or not named
            parts.append(f"{r} {shown}")
            j[repo][r] = shown
        L.append(f"A mano, en lo que descansa el paso 6 ({repo}): " + "; ".join(parts) + ".")
    if unnamed:
        L.append("Para decir quién lo comprobó, se añade «· Nombre Apellido» a la celda, después de la fecha.")
    return L, j


def blocking(sec, texts, data, repos, today=""):
    """(lines, {"presupuesto", "minutos_de_pruebas", "claude_ship", "a_mano"}) of P107 and P134."""
    by_repo = {str(d.get("repo") or "").lower(): d for d in data}
    declared, why_not = step5(texts)
    L, j = ["", "Lo que bloquea, además de las filas (no se escribe en la configuración):"], \
        {"presupuesto": {}, "minutos_de_pruebas": {}, "claude_ship": {}, "a_mano": {}}
    lim, source = limits(texts)
    for repo in repos:
        d = by_repo.get(str(repo).lower())
        more, j["minutos_de_pruebas"][repo], waited = tests_minutes(repo, d, lim, source, today)
        lines, j["presupuesto"][repo] = budget(repo, d, lim["listo"] * 60, waited)
        L += lines + more
    for repo in repos:
        lines, j["claude_ship"][repo] = claude_ship(repo, by_repo.get(str(repo).lower()), declared, why_not)
        L += lines
    lines, j["a_mano"] = by_hand(sec, texts, repos)
    return L + lines, j


def proposal_text(rows, where, reason, missing_keys, written, write_, warnings):
    L = ["Auditoría de la configuración: lo que GitHub deja ver, con su evidencia y el estado que tiene ahora cada fila.", ""]
    for k, (_, _, state, ev) in rows.items():
        now = f"ahora «{where[k][3] or 'vacía'}»" if k in where else "sin fila donde escribirla"
        touched = "; sin tocar: " + where[k][3].split("·")[0].strip() if k in where and untouchable(where[k][3]) else ""
        L.append(f"- {k}: {state} ({now}{touched}). {ev[:1].upper() + ev[1:]}.")
    L += ["", "La API no ve, y lo comprueba quien administra: " + (", ".join(missing_keys) if missing_keys else "nada más") + "."]
    L += warnings
    not_written = [f"{k} ({reason[k]})" for k in rows if k not in where]
    if write_:
        L.append(f"Escrito con la fecha de hoy: {', '.join(written) or 'nada'}; lo «sin comprobar» y lo que dice «excepción» "
                 "o «no aplica» se queda como estaba.")
        if not_written:
            L.append(f"No se escribió, porque no hay dónde: {'; '.join(not_written)}.")
    else:
        L.append("No se escribió nada: con el sí de quien acepta, se escribe con --escribir.")
        if not_written:
            L.append(f"Con --escribir no se podría escribir: {'; '.join(not_written)}.")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Proposes the state of the configuration with what GitHub lets one see.")
    ap.add_argument("raiz")
    ap.add_argument("proyecto")
    ap.add_argument("--datos", action="append", default=[], required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--escribir", action="store_true")
    a = ap.parse_args(argv)
    root = pathlib.Path(a.raiz)
    try:
        data = load_data(a.datos)
        sec, rows, repos = propose(root, a.proyecto.strip("/"), data)
        _, missing_lines = config_files(sec)
        texts, bad = read_config(root, sec)
        warnings = [f"La sección dice «{k}: {sec.paths.get(k) or 'nada'}»: la propuesta no enseña el estado de ahora de esas filas."
                  for k in missing_lines] + [f"{rel}: {why}." for rel, why in bad]
        gaps = invalid_gaps(texts)
        warnings += [f"{rel}: el identificador del hueco «{g}» de «Huecos aceptados» no es válido: un hueco se llama H1, "
                     "H2…, nunca como una fila de arriba; no se lee como esa fila." for rel, g in gaps]
        if a.escribir and (missing_lines or bad):
            raise S.Failure("--escribir needs the configuration: " + " ".join(warnings))
        where, reason = locate(sec, texts, rows, repos)
        written = write(root, rows, where, S.today(root)) if a.escribir else []
        missing_keys = without_api(texts, PLATFORM_ROWS + REPOSITORY_ROWS)
        new_lines, new_json = blocking(sec, texts, data, repos, S.today(root))
    except S.Failure as e:
        sys.stderr.write(f"audit.py: {e}\n")
        return 2
    if a.json:
        sys.stdout.write(json.dumps({"filas": {k: {"estado": v[2], "evidencia": v[3], "actual": where[k][3] if k in where else None}
                                               for k, v in rows.items()},
                                     "sin_api": missing_keys, "escrita": bool(written),
                                     "sin_tocar": [k for k in rows if k in where and untouchable(where[k][3])],
                                     "no_escritas": {k: reason[k] for k in rows if k not in where},
                                     "huecos_no_validos": [g for _, g in gaps], **new_json}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(proposal_text(rows, where, reason, missing_keys, written, a.escribir, warnings)
                         + "\n".join(new_lines) + "\n")
    return 3 if any(v[2] == UNCHECKED for v in rows.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
