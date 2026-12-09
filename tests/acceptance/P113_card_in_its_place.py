#!/usr/bin/env python3
"""P113 · La ficha de los evals · scenario 1: la ficha, en su sitio (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («perfecto», to the proposal with its five scenarios):

1. La ficha, en su sitio (esencial). Dado un proyecto cuyo paso 5 declara «Evals:», entonces «Base del desarrollo» lleva
   «5 · Evals» después de «4 · Escenarios de prueba», con la fecha del seguimiento a la derecha, como esa ficha.

How: the «Desarrollo» tab as P110_how_we_work_in_its_place runs it, with step 5 «Revisa: el kit; Approve: solo comenta;
Evals: `tests/evals` corren con la etiqueta evals antes del sí; no bloquean», «evals_paso5» as the generator gives it
and «evals» as context_core.dev_view.follow_up_evals reads the follow-up: the tab has one <h3> «5 · Evals» (read with
or without its number), right after «4 · Escenarios de prueba», and its section gives the follow-up's date
(P97_row_in_the_base.date_shown).
This file also keeps what P113's tests share (step 5 with «Evals:», the evals summaries, the board's data, the follow-up
with three repositories): the other P113_* import it.
Usage, from the repository root: python3 -I tests/acceptance/P113_card_in_its_place.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (headings and sections of the HTML)
import P91_kit_notice as P91  # noqa: E402  (the follow-up's date of the complete kit)
import P97_finds_the_summary as S  # noqa: E402  (the fake GitHub with summaries, the entry's blocks)
import P97_row_in_the_base as R  # noqa: E402  (the date shown, the links)
import P107_budget_warns_never_blocks as H  # noqa: E402  (step 5's values, the configuration with «Cómo se trabaja»)
import P109_verification_of_each_piece as B  # noqa: E402  (where the configuration goes)
import P110_how_we_work_in_its_place as W  # noqa: E402  (the page with «Cómo se trabaja»)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)

TITLE, AFTER = "Evals", "Escenarios de prueba"
NUMBERED = "5 · Evals"
FOLDER = "tests/evals"
WHEN = "corren con la etiqueta evals antes del sí; no bloquean"
STEP5 = f"{H.ONLY_COMMENTS}; Evals: `{FOLDER}` {WHEN}"
BLOCK = "**Evals:**"
CONFIG = "ventas/portal/entregables/configuracion.md"

# an evals summary in the plugin's form: tables whose first cell is the eval's number; three evals
SUMMARY = ("# Evals · summary\n\nThey cost; they run before publishing.\n\n### Opening\n\n"
           "| # | The situation | What has to happen |\n|---|---|---|\n| 01 | Someone asks | It opens |\n"
           "| 13 | The same | Without the disk |\n\n### Closing\n\n| # | The situation | What has to happen |\n|---|---|---|\n"
           "| 03 | A decision | Only with the yes |\n")
COUNT = 3
NO_FORM = "# Evals\n\nThey run before publishing.\n\n| Topic | How many |\n|---|---|\n| Opening | many |\n"

PORTAL = {"repo": "muestra/portal", "ruta": f"{FOLDER}/SUMMARY.md", "evals": COUNT}
OTRA = {"repo": "muestra/otra", "ruta": f"{FOLDER}/SUMMARY.md", "sin_forma": True}
API = {"repo": "muestra/api", "sin": True}
LINES = {"muestra/portal": f"{COUNT} evals · {FOLDER}/SUMMARY.md",
         "muestra/otra": f"resumen sin la forma del kit, sin contar · {FOLDER}/SUMMARY.md",
         "muestra/api": "sin resumen de evals"}


# ---------- the board ----------
def dv_with(evals=(PORTAL,), step5=STEP5, declared=True):
    """P110's data with step 5 «step5»; declared: «evals_paso5» as the generator gives it ({texto, carpeta}) or None;
    evals: the repositories of the follow-up's block, or None (an entry without it)."""
    return W.dv_with(como_se_trabaja={"seccion": True, "pasos": W.declared_steps(s5=(step5, W.DECLARED))},
                     evals_paso5={"texto": WHEN, "carpeta": FOLDER} if declared else None,
                     evals=None if evals is None else {"repos": [dict(r) for r in evals]})


def card(dv, problems):
    """(the tab's HTML, the section «5 · Evals» or None with the reason)."""
    h = W.page(dv, problems)
    if h is None:
        return None, None
    hs = [t for t, _, _ in P59.headings(h)]
    titles = [P59.unnumbered(t) for t in hs]
    found = [t for t in hs if t in (NUMBERED, TITLE)]
    if len(found) != 1:
        problems.append(f"the «Desarrollo» tab has {len(found)} <h3> «{NUMBERED}» (it must have one): {hs}")
        return h, None
    if AFTER not in titles or titles.index(AFTER) + 1 != hs.index(found[0]):
        problems.append(f"«{NUMBERED}» is not right after «4 · {AFTER}»: {hs}")
    return h, P59.section(h, found[0])


# ---------- the follow-up ----------
def repository(repo, summaries=None):
    """P97's repository (the kit's CLAUDE.md and control, no pull requests) with these files of the evals folder."""
    return S.repository(repo, {f"{FOLDER}/{k}": v for k, v in (summaries or {}).items()})


def three():
    return {"muestra/portal": repository("muestra/portal", {"SUMMARY.md": SUMMARY}),
            "muestra/otra": repository("muestra/otra", {"SUMMARY.md": NO_FORM}),
            "muestra/api": repository("muestra/api")}


def run(repos, step5=STEP5, previous=None):
    """follow_up.py --save over P81's root with these repositories and a configuracion.md whose step 5 is step5 (None:
    no configuration). (code, output, root, the saved text or None, the fake GitHub)."""
    import P81_never_gh as G
    import P93_follow_up_reads_rules as K
    routes = {}
    for r in repos.values():
        routes.update(r)
    gh = K.KitGitHub(routes)
    extra = {"ventas/portal/proyecto.md": K.project_with(list(repos))}
    if step5 is not None:
        extra[CONFIG] = H.configuration(step5)
    root = G.follow_up_root(previous, extra=extra)
    rc, out, err, ran, asked = G.follow_up(root, api=gh.url)
    f = root / G.FOLLOW_UP_PATH
    return rc, out + err, root, (f.read_text(encoding="utf-8") if f.is_file() else None), gh


def block(text):
    """The lines of the newest entry's block «**Evals:**» up to the next «**…**», or None without the block."""
    e = S.newest(text)
    i = e.find(BLOCK)
    if i < 0:
        return None
    out = []
    for l in e[i + len(BLOCK):].split("\n")[1:]:
        if l.startswith("**") or l.startswith("## "):
            break
        if l.strip():
            out.append(l.rstrip())
    return out


def repo_lines(text):
    return [(m.group(1), m.group(2).rstrip(".")) for m in (S.LINE.match(l) for l in block(text) or []) if m]


def reader(name, args, problems):
    f = V.reader(name, problems)
    return None if f is None else V.call(f, args, problems, f"{name}(…)")


def scenarios(rep):
    problems = []
    h, sec = card(dv_with(), problems)
    if sec is not None and not R.date_shown(sec, P91.days_before(2), problems):
        problems.append(f"the section «{NUMBERED}» does not give the follow-up's date: {P59.text_of(sec)[:200]}")
    rep.escenario("La ficha, en su sitio (esencial)", problems)


if __name__ == "__main__":   # the other P113_* import what they share from here
    flow.principal("P113", scenarios)
