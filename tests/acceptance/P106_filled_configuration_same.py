#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 9 (esencial): una configuración ya llena sigue igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

9. Una configuración ya llena sigue igual (esencial). Dada una `configuracion.md` de un proyecto sin las secciones
   nuevas, o con solo una, o con las dos llenas, cuando corre `audit.py`, entonces propone y escribe solo celdas de PL y R,
   igual que hoy, y deja las secciones nuevas byte a byte; y lo que el tablero lee hoy de la configuración (sus estados y
   su verificación) sale igual.

How: the root, the fake GitHub and the runs are P07's (`P07_audit.py`): `collect_github.py --auditoria` once, with main's
rule lacking the check «pruebas de aceptación», and then `audit.py <raíz> ventas/portal --datos <json> --json`, without
and with `--escribir`, over the sample root whose `configuracion.md` is P07's (a configuration already filled, without
the new sections) with, appended at its end:
- nothing (how it is today);
- only «## Cómo se trabaja»;
- only «## Huecos aceptados»;
- both, in that order.
The two sections are the new template's own, filled in: each «Cómo se hace» and «Estado» of the eight steps written
(step 5 «Revisa: el kit; Approve: no se usa», step 7 «no aplica · …», the others «declarado · 2026-12-01»), and the
example gap row replaced by «H1 … 2027-01-31 · Juanjo Jiménez-Alfaro». Without those sections in the template there is
nothing to fill, and the scenario fails: it is P106's template content that must stay byte for byte.
For each of the three, compared with the run without the new sections: the JSON of the proposal and the JSON of the
write are equal, and every row it names is a PL or R row; the file after `--escribir` is the one without the sections,
written, followed by the appended sections byte for byte. And the board's reading, `context_core.dev_view`
`configuration_states(text, ["muestra/portal"])` and `configuration_verification(text)` (as P93 calls them), gives the
same as for the file without the new sections.
This file also holds what P106_gap_named_like_a_row.py uses: the audit's runs and the board's reading.
Usage, from the repository root: python3 -I tests/acceptance/P106_filled_configuration_same.py (0 passes, 1 fails, 2
could not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402  (the templates and how a section is read)
import P07_audit as A  # noqa: E402  (the sample root, the fake gh and how audit.py is run)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)

HOW = {"5": "Revisa: el kit; Approve: no se usa"}
STATE = {"7": "no aplica · lo opera el cliente con su propio monitoreo"}
GAP = "| H1 | Prod no avisa a nadie si se cae | El cliente revisa los registros cada lunes | 2027-01-31 | Juanjo Jiménez-Alfaro |"
REPO_ = "muestra/portal"
ROW_NAME = re.compile(r"(?:PL|R)\d+(?: · .+)?$")


def fill(title, lines):
    """The section «## <title>» of the template with its cells filled in, as a project leaves it, ending in one «\\n»."""
    out, i = [], 0
    head, _ = T.table(lines)
    while i < len(lines):
        l = lines[i]
        if title == "Cómo se trabaja" and l.strip().startswith("|"):
            c = T.cells(l)
            if c and c[0].isdigit() and len(c) >= 6:
                c[4] = HOW.get(c[0], "En el `CLAUDE.md` del repositorio y en la configuración")
                c[5] = STATE.get(c[0], "declarado · 2026-12-01")
                l = "| " + " | ".join(c) + " |"
        elif title == "Huecos aceptados" and head is not None and l.strip() == head:
            out += [l, lines[i + 1], GAP]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                i += 1
            continue
        out.append(l)
        i += 1
    while out and not out[-1].strip():
        out.pop()
    return f"## {title}\n" + "\n".join(out) + "\n"


def new_sections(problems):
    """{title: the template's section filled in} of both new sections, or None with what is missing in problems."""
    text, out = T.read(T.CONFIGURATION), {}
    for title in ("Cómo se trabaja", "Huecos aceptados"):
        sec = T.section(text, title)
        if sec is None:
            problems.append(f"the configuration template has no section «## {title}» to fill in")
        elif T.table(sec)[0] is None:
            problems.append(f"the template's section «{title}» has no table to fill in")
        else:
            out[title] = fill(title, sec)
    return out if len(out) == 2 else None


def collect(problems):
    """The audit's data from the fake GitHub, once: the path of its JSON, or None."""
    data, path = A.collect(problems, A.github(A.PRS_IN_ORDER, reglas=A.without_acceptance()), audit_mode=True,
                           since=A.LAST_AUDIT)
    return path if data is not None else None


def audit(problems, path, text, write=False, as_json=True):
    """audit.py over the sample root with that configuracion.md: (rc, stdout + stderr, JSON or None, the file after)."""
    r = A.make_root(A.WITH_CONFIG, {A.CONFIG: text})
    rc, out, err, _ = A.run([A.AUDIT, r, A.PROJECT, "--datos", path] + (["--json"] if as_json else [])
                            + (["--escribir"] if write else []))
    what = "audit.py" + (" --json" if as_json else "") + (" --escribir" if write else "")
    if rc not in (0, 3):
        problems.append(f"{what} exited with {rc}, not 0 (or 3): {A.last_lines(err or out)}")
    j = None
    if as_json and rc in (0, 3):
        j = A.json_of(problems, "audit.py", rc, out, err, A.SHAPE)
    after = (r / A.CONFIG).read_text(encoding="utf-8") if (r / A.CONFIG).is_file() else None
    return rc, (out or "") + (err or ""), j, after


def board(problems, text):
    """(configuration_states, configuration_verification) of the text, as P93 calls them, or None."""
    s, v = V.reader("configuration_states", problems), V.reader("configuration_verification", problems)
    if s is None or v is None:
        return None
    return (V.call(s, [text, [REPO_]], problems, "configuration_states"),
            V.call(v, [text], problems, "configuration_verification"))


def dumps(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)


def scenarios(rep):
    problems = []
    sections = new_sections(problems)
    path = collect(problems) if sections is not None else None
    if sections is not None and path is not None:
        base = A.CONFIGURATION
        _, _, propose0, _ = audit(problems, path, base)
        _, _, write0, after0 = audit(problems, path, base, write=True)
        board0 = board(problems, base)
        for j in (propose0, write0):
            for k in ((j or {}).get("filas") or {}):
                if not ROW_NAME.match(k):
                    problems.append(f"without the new sections, audit.py names a row «{k}» that is not PL or R")
        cs, hs = sections["Cómo se trabaja"], sections["Huecos aceptados"]
        for what, extra in (("solo «Cómo se trabaja»", "\n" + cs), ("solo «Huecos aceptados»", "\n" + hs),
                            ("las dos llenas", "\n" + cs + "\n" + hs)):
            text = base + extra
            _, _, propose, _ = audit(problems, path, text)
            _, _, write, after = audit(problems, path, text, write=True)
            for mode, j, j0 in (("proposes", propose, propose0), ("writes", write, write0)):
                if j is None or j0 is None:
                    continue
                if dumps(j) != dumps(j0):
                    problems.append(f"with {what}, audit.py {mode} {dumps(j)[:300]}, and without the new sections "
                                    f"{dumps(j0)[:300]}")
                for k in (j.get("filas") or {}):
                    if not ROW_NAME.match(k):
                        problems.append(f"with {what}, audit.py names a row «{k}» that is not PL or R")
            if after0 is not None and after != after0 + extra:
                if after is None or not after.startswith(after0):
                    problems.append(f"with {what}, audit.py --escribir did not write the PL and R cells as without the "
                                    "new sections")
                if after is None or not after.endswith(extra):
                    problems.append(f"with {what}, audit.py --escribir did not leave the new sections byte for byte")
                if after is not None and after.startswith(after0) and after.endswith(extra):
                    problems.append(f"with {what}, the file after audit.py --escribir is not the written one followed "
                                    "by the new sections")
            got = board(problems, text)
            if board0 is not None and got is not None and dumps(got) != dumps(board0):
                problems.append(f"with {what}, the board reads {dumps(got)[:300]}, and without the new sections "
                                f"{dumps(board0)[:300]}")
    rep.escenario("Una configuración ya llena sigue igual (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
