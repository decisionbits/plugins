#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 4 (esencial): Approve solo comenta.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

4. Approve solo comenta (esencial). Dado el paso 5 con «Approve: solo comenta», cuando, en cada repositorio, la rama
   principal tiene al menos una política (`.claude/approvals.yml` o, donde falta, `.claude/approvals.yaml`, en la raíz
   o en cualquier carpeta) y en ninguna aparece `claude: approves` (ni en el `verdict` de una regla, ni en un
   `override`, ni en `locals`), entonces dice «Approve solo comenta: cumple» y nombra los archivos. `claude: blocks`, y
   un `override` que no escribe `claude`, no cambian el juicio; la palabra «approves» dentro de un `purpose` o de un
   comentario no cuenta. Si alguna dice `claude: approves`, dice «no cumple» con el archivo y el `purpose` de su regla,
   o «en locals». El `mode` no cambia el juicio: con `mode: observe`, del archivo o de la regla, también «no cumple», y
   añade que hoy Claude no aprueba y que basta quitar esa línea para que apruebe. Sin ninguna política, dice «no hay
   política: Approve no está en uso, y el paso 5 debería decir "Approve: no se usa"», ni «cumple» ni «no cumple». Solo
   juzga `claude:`, nunca `seats`.

How: the configuracion.md is P07's with «Cómo se trabaja» filled in and step 5 «Revisa: el kit; Approve: solo
comenta». End to end (collect_github.py --auditoria against the extended fake GitHub, then audit.py), the branch's tree
has five policies that never approve (CUMPLE below: the root's with a block mapping, `seats: 3`, `claude: blocks`, an
override without `claude`, quoted values, «approves» in a purpose and in comments, and `locals` without `claude`;
`web/.claude/approvals.yml` with an inline map and `advisory`; `api/.claude/approvals.yaml`, the only one in its
folder; `docs/.claude/approvals.yml`), plus two files that are not policies and say `claude: approves`:
`docs/.claude/approvals.yaml`, beside a `.yml`, and `ejemplos/approvals.yml`, outside a `.claude` folder.
- collect's «politicas» are exactly those four paths with their texts, and «politicas_completo» is true;
- the text says «Approve solo comenta: cumple», names the four files, and no line about Approve says «no cumple».
By hand, over the base data, one case per way of writing `claude: approves` (each a «no cumple» line about Approve,
naming the file, and the rule's purpose or «en locals»): an inline map, a block mapping, double and single quotes, an
override, `locals`, `mode: observe` of the file and of a rule (these two also say «no aprueba» and «quitar»), a nested
`services/billing/.claude/approvals.yml` beside a root one that only comments, and a repository with only
`.claude/approvals.yaml`; and without any policy, «no hay política», «Approve: no se usa», and no «cumple» nor «no
cumple» about Approve.
The lines about Approve are those that say «Approve», «approvals.yml», «approvals.yaml», «política», «paso 5» or «Claude
Ship» (P107_budget_warns_never_blocks.ship_lines).
Usage, from the repository root: python3 -I tests/acceptance/P107_approve_only_comments.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the fake GitHub, the data, the audit's runs)

ROOT = """# Política del portal: Claude comenta. Ojo: nunca escribir claude: approves aquí.
version: 1
mode: enforce
locals:
  revisora: { count: 1, from: [humans, "!pr/authors"] }
rules:
  - purpose: "Todo cambio lo aprueba una persona; Claude nunca approves, solo comenta."
    paths: ["**"]
    verdict:
      claude: comments
      seats: 3
    override:
      - { if: "pr/files_changed > 50", verdict: { seats: 2 } }
  - purpose: "Los secretos bloquean"
    paths: ["secrets/**"]
    verdict: { claude: blocks }
  - purpose: 'Documentación'
    paths: ["docs/**"]
    verdict: { claude: "comments", seats: ["@revisora"] }   # antes: claude: approves
"""
WEB = """version: 1
rules:
  - purpose: "La web: una persona."
    paths: ["**"]
    verdict: { claude: comments, seats: 1 }
    advisory: [claude/code_review]
"""
API = """version: 1
nested: inherit
rules:
  - purpose: "La API"
    paths: ["**"]
    verdict: {claude: 'comments', seats: 2}
"""
DOCS = """version: 1
rules:
  - purpose: "Los documentos"
    paths: ["**/*.md"]
    verdict: { claude: comments, seats: 1 }
"""
APPROVES = """version: 1
rules:
  - purpose: "Esta no cuenta"
    paths: ["**"]
    verdict: { claude: approves, seats: 1 }
"""
CUMPLE = {".claude/approvals.yml": ROOT, "web/.claude/approvals.yml": WEB, "api/.claude/approvals.yaml": API,
          "docs/.claude/approvals.yml": DOCS}
NOT_POLICIES = {"docs/.claude/approvals.yaml": APPROVES, "ejemplos/approvals.yml": APPROVES}
MEETS = "Approve solo comenta: cumple"


def rule(purpose, verdict, extra=""):
    return f'  - purpose: "{purpose}"\n    paths: ["**"]\n{verdict}{extra}'


HEAD = "version: 1\nrules:\n"
CASES = [   # (what, [(path, text)], what the output must name, observe)
    ("an inline map", [(".claude/approvals.yml", HEAD + rule("Cambios de documentación", "    verdict: { claude: approves, seats: 1 }\n"))],
     [".claude/approvals.yml", "Cambios de documentación"], False),
    ("a block mapping", [(".claude/approvals.yml", HEAD + rule("Cambios pequeños", "    verdict:\n      claude: approves\n      seats: 1\n"))],
     [".claude/approvals.yml", "Cambios pequeños"], False),
    ("double quotes", [(".claude/approvals.yml", HEAD + rule("Con comillas dobles", '    verdict: { claude: "approves", seats: 1 }\n'))],
     [".claude/approvals.yml", "Con comillas dobles"], False),
    ("single quotes", [(".claude/approvals.yml", HEAD + rule("Con comillas simples", "    verdict: {claude: 'approves', seats: 1}\n"))],
     [".claude/approvals.yml", "Con comillas simples"], False),
    ("an override", [(".claude/approvals.yml", HEAD + rule("Con la revisión de Claude", "    verdict: { claude: comments, seats: 2 }\n",
                                                            '    override:\n      - { if: "claude/code_review = pass", verdict: { claude: approves, seats: 1 } }\n'))],
     [".claude/approvals.yml", "Con la revisión de Claude"], False),
    ("locals", [(".claude/approvals.yml", "version: 1\nlocals:\n  ligero:\n    verdict: { claude: approves, seats: 1 }\nrules:\n"
                 + rule("Lo ligero", '    use: ["@ligero"]\n'))],
     [".claude/approvals.yml", "en locals"], False),
    ("mode: observe of the file", [(".claude/approvals.yml", "version: 1\nmode: observe\nrules:\n"
                                    + rule("Un cambio, una persona", "    verdict: { claude: comments, seats: 2 }\n",
                                           '    override:\n      - { if: "claude/code_review = pass", verdict: { claude: approves, seats: 1 } }\n'))],
     [".claude/approvals.yml", "Un cambio, una persona"], True),
    ("mode: observe of a rule", [(".claude/approvals.yml", HEAD + rule("En observación", "    mode: observe\n    verdict: { claude: approves, seats: 1 }\n"))],
     [".claude/approvals.yml", "En observación"], True),
    ("a nested policy", [(".claude/approvals.yml", ROOT),
                         ("services/billing/.claude/approvals.yml", HEAD + rule("Cobros", "    verdict: { claude: approves, seats: 1 }\n"))],
     ["services/billing/.claude/approvals.yml", "Cobros"], False),
    ("only .claude/approvals.yaml", [(".claude/approvals.yaml", HEAD + rule("Solo yaml", "    verdict: { claude: approves, seats: 1 }\n"))],
     [".claude/approvals.yaml", "Solo yaml"], False),
]


def scenarios(rep):
    problems = []
    tree = {"tree": H.TREE + sorted(CUMPLE) + sorted(NOT_POLICIES), "truncated": False}
    files = dict(CUMPLE)
    files.update(NOT_POLICIES)
    data, path, _ = H.collect(problems, H.github(tree=tree, files=files))
    if data is not None:
        got = data.get("politicas")
        want = {p: t for p, t in CUMPLE.items()}
        seen = {x.get("path"): x.get("texto") for x in got if isinstance(x, dict)} if isinstance(got, list) else None
        if seen != want:
            problems.append(f"collect_github.py's «politicas» are {json.dumps(sorted(seen) if seen is not None else got, ensure_ascii=False)[:240]}, "
                            f"not the four policies {sorted(want)} with their texts")
        if data.get("politicas_completo") is not True:
            problems.append(f"collect_github.py's «politicas_completo» is {json.dumps(data.get('politicas_completo'))}, "
                            "not true, with the whole tree read")
        text = H.text_of(problems, path)
        if text:
            if MEETS.lower() not in text.lower():
                problems.append(f"with four policies that never say «claude: approves», the audit does not say «{MEETS}»: "
                                f"{H.show(text)}")
            for p in CUMPLE:
                if p not in text:
                    problems.append(f"the audit does not name the policy {p}")
            if "no cumple" in H.verdicts(text):
                problems.append(f"a line about Approve says «no cumple»: {[l for l in H.ship_lines(text) if 'no cumple' in l.lower()][0][:200]}")
    b = H.base(problems)
    if b is not None:
        for what, policies, names, observe in CASES:
            text = H.text_of(problems, H.with_policies(H.with_checks(b, {}), policies))
            if not text:
                continue
            if "no cumple" not in H.verdicts(text):
                problems.append(f"with «claude: approves» in {what}, no line about Approve says «no cumple»: {H.show(text)}")
            for n in names:
                if n.lower() not in text.lower():
                    problems.append(f"with «claude: approves» in {what}, the audit does not name «{n}»")
            if observe and not ("no aprueba" in text.lower() and "quitar" in text.lower()):
                problems.append(f"with «claude: approves» under {what}, the audit does not add that today Claude «no "
                                "aprueba» and that it is enough to «quitar» that line")
        text = H.text_of(problems, H.with_policies(H.with_checks(b, {}), []))
        if text:
            if "no hay política" not in text.lower() or "approve: no se usa" not in text.lower():
                problems.append("without any policy, the audit does not say «no hay política: Approve no está en uso, y "
                                f"el paso 5 debería decir \"Approve: no se usa\"»: {H.show(text)}")
            if H.verdicts(text) & {"cumple", "no cumple"}:
                problems.append(f"without any policy, a line about Approve says {sorted(H.verdicts(text))}")
    rep.escenario("Approve solo comenta (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
