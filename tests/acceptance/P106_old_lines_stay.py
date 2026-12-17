#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 1 (esencial): lo de antes no se mueve.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»), for version 2.3.0 (F16):

1. Lo de antes no se mueve (esencial). Dada la plantilla de configuración de 2.2.9, cuando se compara con la nueva,
   entonces toda línea de la de 2.2.9 sigue, en el mismo orden y byte a byte. Lo nuevo solo se añade: una última fila
   «Tipo de producto» en la tabla «Verificación» y, después, las secciones «Cómo se trabaja» y «Huecos aceptados». La
   frase de «Verificación» que dice que el tablero muestra dos filas «arriba de «Protecciones del repositorio»» se queda
   como está hasta P110, que la cambia con su propio escenario.

How: the 2.2.9 template is `git show 164b6f4:<template>` (2.2.9 on main; the control checks out with fetch-depth 0). The
new template must start with its bytes; what follows is, first, one line «| Tipo de producto | … |» (the old file ends
with the row «Datos de prueba», the last of «Verificación»), then only blank lines up to «## Cómo se trabaja», and the
only «## » headings after it are «## Cómo se trabaja» and «## Huecos aceptados», in that order.

Changed in 2.3.0 by P110 (its scenario 11, approved by Juanjo Jiménez-Alfaro on 2026-12-08, «Sí, todo»), as this
scenario foresaw («hasta P110, que la cambia con su propio escenario»): the comparison is made with P110's sentence put
back as the old one, once, and the sentence of «Verificación» counts as there in either form. Before: the template had to
start with 2.2.9's bytes as it was, and the sentence had to say «arriba de «Protecciones del repositorio»». Everything
else is checked as before, byte for byte.

Changed in 2.4.0 by P134 (its scenario 1, decisionbits-product/plugin#2026-12-16, approved by Juanjo Jiménez-Alfaro on
2026-12-16; this narrowing, shown in the version's pull request): the section «## Pruebas» that P134 appends at the end, as this scenario asks of anything new, is taken out
once before comparing (`P134_rows_and_notice.without`), and P134's own test checks it. Before: the only headings after
«Verificación» had to be «## Cómo se trabaja» and «## Huecos aceptados», with nothing after them. Everything else is
checked as before.
This file also holds what the other P106_* files share: where the templates are, and how a section and its table are
read as text.
Usage, from the repository root: python3 -I tests/acceptance/P106_old_lines_stay.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P134_rows_and_notice as P134  # noqa: E402

REPO = HERE.parents[1]
TEMPLATES = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "templates"
CONFIGURATION = TEMPLATES / "configuration.md"
DESIGN = TEMPLATES / "design.md"
CLAUDE_MD = TEMPLATES / "claude-md.md"
OLD_COMMIT = "164b6f4"   # 2.2.9 on main (P103 + P104 + P105 · 2.2.9, #195)
OLD_PATH = "plugins/decisionbits-local/skills/development/templates/configuration.md"
THE_SENTENCE = "arriba de «Protecciones del repositorio»"
# P110 (scenario 11): the only approved change to the lines of 2.2.9, undone before comparing
P110_OLD = "El tablero muestra las dos primeras filas arriba de «Protecciones del repositorio»."
P110_NEW = "El tablero muestra las dos primeras filas en los pasos 5 y 6 de «Cómo se trabaja»."
NEW_SECTIONS = ["## Cómo se trabaja", "## Huecos aceptados"]


def read(path):
    """The template's text, as UTF-8 (the test is not set up without it: it exists since 2.0.0)."""
    if not path.is_file():
        raise flow.Montaje(f"there is no {path.relative_to(REPO)}")
    return path.read_bytes().decode("utf-8")


def section(text, title):
    """The lines of «## <title>» up to the next «## » heading (without the heading), or None if there is none."""
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if l.rstrip() == "## " + title:
            out = []
            for m in lines[i + 1:]:
                if m.startswith("## ") or m.startswith("# "):
                    break
                out.append(m)
            return out
    return None


def cells(line):
    """The cells of a table row, without the outer «|»."""
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") else s
    return [x.strip() for x in s.split("|")]


def table(lines):
    """(header line, [body lines]) of the first table in `lines`, or (None, [])."""
    for i, l in enumerate(lines):
        if l.strip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            block = [x.strip() for x in lines[i:j]]
            return block[0], block[2:]
    return None, []


def prose(lines):
    """The lines of a section that are not a table's."""
    return "\n".join(l for l in lines if not l.strip().startswith("|"))


def old_template():
    try:
        r = subprocess.run(["git", "show", f"{OLD_COMMIT}:{OLD_PATH}"], cwd=str(REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise flow.Montaje(f"git could not be run: {e}")
    if r.returncode != 0 or not r.stdout:
        raise flow.Montaje(f"git show {OLD_COMMIT}:{OLD_PATH} gave nothing: {r.stderr.decode('utf-8', 'replace')[-200:]}")
    return r.stdout


def scenarios(rep):
    problems = []
    old, new = old_template(), CONFIGURATION.read_bytes() if CONFIGURATION.is_file() else None
    if new is None:
        raise flow.Montaje(f"there is no {CONFIGURATION.relative_to(REPO)}")
    if new.decode("utf-8").count(P110_NEW) == 1:   # P110's approved change, undone once
        new = new.decode("utf-8").replace(P110_NEW, P110_OLD).encode("utf-8")
    new = P134.without(new.decode("utf-8")).encode("utf-8")   # P134's approved append, taken out once
    old_lines, new_lines = old.decode("utf-8").split("\n"), new.decode("utf-8").split("\n")
    if old_lines and old_lines[-1] == "":
        old_lines = old_lines[:-1]
    if not new.startswith(old):
        at = next((n for n, l in enumerate(old_lines) if n >= len(new_lines) or new_lines[n] != l), len(old_lines))
        problems.append(f"the new template does not start with the 2.2.9 one byte for byte: line {at + 1} was "
                        f"«{old_lines[at][:100] if at < len(old_lines) else ''}» and is "
                        f"«{new_lines[at][:100] if at < len(new_lines) else '(nothing)'}»")
    else:
        rest = new[len(old):].decode("utf-8").split("\n")
        if not rest or not rest[0].startswith("| Tipo de producto |"):
            problems.append("right after the 2.2.9 template's last line («| Datos de prueba | … |», the last row of "
                            f"«Verificación») there is not a row «| Tipo de producto | … |», but "
                            f"«{(rest[0] if rest else '')[:100] or '(nothing)'}»")
        else:
            after = rest[1:]
            first = next((l for l in after if l.strip()), None)
            if first is None or first.rstrip() != NEW_SECTIONS[0]:
                problems.append(f"after the row «Tipo de producto» the next line with text is «{(first or '(nothing)')[:100]}», "
                                f"not «{NEW_SECTIONS[0]}»")
            heads = [l.rstrip() for l in after if l.startswith("## ") or l.startswith("# ")]
            if heads != NEW_SECTIONS:
                problems.append(f"the headings added after «Verificación» are {heads}, not {NEW_SECTIONS} in that order")
    text = new.decode("utf-8")
    if text.count("| Tipo de producto |") != 1:
        problems.append(f"the row «Tipo de producto» is there {text.count('| Tipo de producto |')} times, not once")
    if THE_SENTENCE not in text:
        problems.append(f"the sentence of «Verificación» with «{THE_SENTENCE}» (or P110's) is gone")
    rep.escenario("Lo de antes no se mueve (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
