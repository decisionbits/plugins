#!/usr/bin/env python3
"""P62 · The rest in English · scenario 3 (esencial): a root keeps its names.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: the reserved names, the keys a root reads and the files the templates
create in a root are byte-for-byte the same.

How: `P62_reference.json` (key "root") holds, from version-2-0-0 before P62 (commit 9fa7fca):
- every field of the Spanish pack `ES` of `lib/context_core/language.py` (reserved folders and files, sections, register
  fields, header keys, the words that decide what is restricted), and the codes of `PACKS`;
- the SHA-256 of each template file that lands in a root: the two of `skills/new/plantillas/` and, of
  `skills/development/plantillas/`, `configuracion.md`, `diseno.md`, `plan.md`, `arquitectura.md` and
  `seccion-desarrollo.md`;
- the fenced blocks of `skills/new/SKILL.md`, which the session writes into a root (`guia.md`, `base/contexto.md`,
  `base/sistemas.md`, an `area.md`, the first entry of `sesiones.md`).
The test loads `language.py` from the new plugin folder and compares the pack field by field; finds each template, by its
bytes, in the new templates folder of its skill (TEMPLATES below: the name inside may change), except that three of them
may cite the plugin's scripts by their new names and nothing else (SCRIPT_RENAMES, P79), and the configuration
template may carry the changes whoever accepts approved since (APPROVED_CHANGES: P93's row «Al unir»); and requires each old
fenced block to be, byte for byte, a fenced block of the new `skills/new/SKILL.md`.

Written with `python3 -I tests/acceptance/P62_root_keeps_its_names.py --write-reference` on the pre-P62 layout.

Usage, from the repository root: python3 -I tests/acceptance/P62_root_keeps_its_names.py (0 passes, 1 fails, 2 could not
be set up).
"""
import dataclasses, hashlib, importlib.util, json, pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
OLD_PLUGIN = REPO / "plugins" / "memoria"
NEW_PLUGIN = REPO / "plugins" / "decisionbits-local"
LANGUAGE = "lib/context_core/language.py"
# old template (path in the plugin) -> the folder of the new plugin where it must be found by its bytes
TEMPLATES = {
    "skills/new/plantillas/brief.md": "skills/new/templates",
    "skills/new/plantillas/comparativo.md": "skills/new/templates",
    "skills/development/plantillas/configuracion.md": "skills/development/templates",
    "skills/development/plantillas/diseno.md": "skills/development/templates",
    "skills/development/plantillas/plan.md": "skills/development/templates",
    "skills/development/plantillas/arquitectura.md": "skills/development/templates",
    "skills/development/plantillas/seccion-desarrollo.md": "skills/development/templates",
}
# P79 (decisionbits-product/plugin#2026-12-04): three of those templates cite the plugin's scripts by their names after
# P62. Each may differ from its pre-P62 bytes only by these replacements, old -> new; nothing else in it may change.
SCRIPT_RENAMES = {
    "skills/development/plantillas/configuracion.md": [("`auditoria.py`", "`audit.py`")],
    "skills/development/plantillas/arquitectura.md": [("`dibujos.py`", "`drawings.py`")],
    "skills/development/plantillas/seccion-desarrollo.md": [("`seguimiento.py`", "`follow_up.py`"),
                                                            ("`auditoria.py`", "`audit.py`")],
}
# 2.2.4 (P93, scenarios 21 to 23, decisionbits-product/plugin#2026-12-06-8): changes to a template that lands in a root,
# approved by whoever accepts after consulting Fable. Each is one replacement, old -> new, like those above, and nothing
# else of the template may change. Juanjo Jiménez-Alfaro approved this exception to scenario 3 on 2026-12-06.
APPROVED_CHANGES = {
    "skills/development/plantillas/configuracion.md": [
        # 2.4.0 (P134, scenario 1, decisionbits-product/plugin#2026-12-16, approved by Juanjo Jiménez-Alfaro on
        # 2026-12-16; this exception, shown in the version's pull request): the section «Pruebas», with the rows «Etapa», «Presupuesto de pruebas» and «Modo de pruebas»,
        # appended at the end as P106 asks. First in the list: it comes after every change below
        ('| [H1] | [qué no se puede verificar] | [qué lo cubre mientras tanto] | [AAAA-MM-DD] | [Nombre Apellido, o la decisión] |\n',
         '| [H1] | [qué no se puede verificar] | [qué lo cubre mientras tanto] | [AAAA-MM-DD] | [Nombre Apellido, o la decisión] |\n' + (
          '\n'
          '## Pruebas\n'
          'Cuánto pueden costar las pruebas y con qué cautela llega algo a Prod (kit 2.4, decisionbits-product/plugin#2026-12-16). Las tres filas llevan su valor por defecto; el proyecto lo cambia con una decisión. «Etapa» es `construcción` mientras no haya usuarios en Prod, y `producción` desde entonces: en las dos etapas solo se despliega un commit de main en verde, y en producción, además, con una prueba de humo después de desplegar, y cada incidente deja una prueba esencial que lo habría detectado. «Presupuesto de pruebas» es lo que la auditoría de la configuración compara con lo que midió en GitHub Actions: los minutos de cada corrida en borrador, la espera desde que el pull request se marca listo hasta que todos sus workflows están en verde en su último commit, y los minutos estimados de cada pull request unido; la corrida de main de su commit de unión se mide aparte y no cuenta en esos 60. Pasarse no bloquea nada: la auditoría lo avisa y, si se repite, propone qué cambiar. «Modo de pruebas» es `normal`, y cambia solo con una decisión que lo diga.\n'
          '\n'
          '| | |\n'
          '|---|---|\n'
          '| Etapa | construcción |\n'
          '| Presupuesto de pruebas | borrador 4 min por corrida; de listo a verde 10 min; 60 min por pull request unido |\n'
          '| Modo de pruebas | normal |\n'
         )),
        # 2.3.3 (P111, scenario 11, approved by Juanjo Jiménez-Alfaro on 2026-12-09): step 1's example of «Cómo se hace»
        # names the organization's root that each session opens. First in the list: P106's change below brings the row
        ("| [dónde están el alcance y las personas: el `proyecto.md`] |",
         "| [la raíz de la organización, que abre cada sesión, y dónde están el alcance y las personas: el `proyecto.md`] |"),
        # 2.3.1 (P112, scenario 5, approved by Juanjo Jiménez-Alfaro on 2026-12-09): step 5 names an optional third value
        # «Evals:»; P113 adds how to name the folder of its summary. Appended to the sentence, so the old text stays in the new one. First in the list: P106's change below
        # brings the sentence it extends
        ('En el paso 5, «Cómo se hace» lleva dos valores fijos, separados por «; »: «Revisa: el kit» o «Revisa: Claude Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta» (decisionbits-product/method#2026-12-08-6).',
         'En el paso 5, «Cómo se hace» lleva dos valores fijos, separados por «; »: «Revisa: el kit» o «Revisa: Claude Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta» (decisionbits-product/method#2026-12-08-6). Un producto construido sobre un modelo puede añadir después un tercer valor, «Evals: <cuándo corren y si bloquean>» (decisionbits-product/method#2026-12-09). Si nombra entre comillas invertidas la carpeta de su resumen («Evals: `tests/evals` corren antes del sí; no bloquean»), el seguimiento los cuenta y el tablero los muestra en «5 · Evals».'),
        # 2.3.0 (P110, scenario 11, approved by Juanjo Jiménez-Alfaro on 2026-12-08): the board shows the two first rows in
        # steps 5 and 6 of «Cómo se trabaja». First in the list: P93's change below brings the sentence it replaces
        ("El tablero muestra las dos primeras filas arriba de «Protecciones del repositorio».",
         "El tablero muestra las dos primeras filas en los pasos 5 y 6 de «Cómo se trabaja»."),
        ("Dónde encuentra la verificación la aplicación antes del sí (decisión tecnologia/metodologia-desarrollo#2026-11-19-8).",
         'Dónde se prueba la aplicación antes del sí, y qué pasa al darlo (decisiones tecnologia/metodologia-desarrollo#2026-11-19-8 y decisionbits-product/plugin#2026-12-06-8). El tablero muestra las dos primeras filas arriba de «Protecciones del repositorio».'),
        ("entorno de prueba] |\n| Cuentas de prueba |", "entorno de prueba] |\n" + '| Al unir | [Qué pasa cuando quien acepta une: «se publica sola»; «la despliega después [quién]»; o «pasa por la revisión de la tienda, y la envía [quién]». Con varios repositorios que publican distinto, uno por uno: «web: …; app: …»] |' + "\n| Cuentas de prueba |"),
        # 2.3.0 (P106, decisionbits-product/plugin#2026-12-08-9): the configuration template only grows by appending: a
        # last «Verificación» row «Tipo de producto», then «Cómo se trabaja» and «Huecos aceptados». Its new text holds the
        # old one, which renamed_from admits only for such an append. Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-08.
        ('| Datos de prueba | [de dónde salen, nunca de clientes] |\n',
         '| Datos de prueba | [de dónde salen, nunca de clientes] |\n'
         '| Tipo de producto | [web, API, plugin u otro; con varios repositorios, uno por uno en la misma celda («web: …; api: …»)] |\n'
         '\n'
         '## Cómo se trabaja\n'
         'Los ocho pasos del método (decisionbits-product/method#2026-12-08-2 y -3): quién responde de cada uno y con qué fuerza lo sostiene el kit. «Bloquea» es un check o una regla que impide seguir; «Guía» es lo que el kit pide y comprueba quien revisa; «La declara la organización» es lo que el kit no puede ver y el proyecto dice cómo lo hace. «Responde» nombra los roles de la sección «Desarrollo» del `proyecto.md`, nunca personas.\n'
         '\n'
         'El kit pone las cuatro primeras columnas, que no se cambian; el proyecto llena «Cómo se hace» y «Estado». Una celda sin llenar, todavía entre corchetes, se lee «sin declarar», que no es lo mismo que «no aplica». «Estado» lleva `declarado · AAAA-MM-DD` o `no aplica · <motivo>`, con el motivo en la misma celda. Ninguna celda lleva «|» ni saltos de línea. En el paso 5, «Cómo se hace» lleva dos valores fijos, separados por «; »: «Revisa: el kit» o «Revisa: Claude Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta» (decisionbits-product/method#2026-12-08-6).\n'
         '\n'
         '| # | Paso | Responde | Fuerza | Cómo se hace | Estado |\n'
         '|---|---|---|---|---|---|\n'
         '| 1 | Contexto y alcance | Acepta | Guía | [dónde están el alcance y las personas: el `proyecto.md`] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 2 | Diseño aprobado, con cómo se probará | Acepta | Guía | [el diseño y sus prototipos, con cómo se probará el producto] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 3 | Plan por fases y piezas | Construye; aprueba Acepta | Guía; la auditoría comprueba la puesta en marcha | [el plan y quién lo aprueba] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 4 | Construcción con pruebas automáticas | Construye | Bloquea: el check obligatorio «pruebas de aceptación» | [la suite, el control y la regla de la rama principal] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 5 | Verificación independiente | Un revisor y un modelo que no construyó | Bloquea que la línea de revisión («Review:» o «Revisión:») esté; guía el resto | [Revisa: el kit o Revisa: Claude Ship; Approve: no se usa o Approve: solo comenta] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 6 | Aprobación y liberación | Acepta; despliega Administra | Bloquea con dos o más personas; con una, descansa en su acto | [quién une y qué pasa al unir, como dice «Al unir»] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 7 | Operación, monitoreo y mantenimiento | La organización | La declara la organización | [quién se entera si Prod falla y quién mantiene] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '| 8 | Validación | Acepta | La declara la organización; el kit pide la nota en el pull request | [cómo usa quien acepta lo entregado antes del sí de la fase] | [declarado · AAAA-MM-DD, o no aplica · motivo] |\n'
         '\n'
         '## Huecos aceptados\n'
         'Lo que el proyecto no puede verificar y acepta por un tiempo (decisionbits-product/method#2026-12-08-5): un fallo de una vez bloquea; un hueco del proyecto se acepta una vez, con lo que lo cubre mientras tanto y una fecha en que vence. Cada hueco lleva un identificador H1, H2…, nunca el de una fila de arriba («R…» o «PL…»). «Vence» es una fecha AAAA-MM-DD; «Lo aceptó» es la persona o la decisión. La fila de ejemplo, entre corchetes, se lee como ningún hueco. Cuántas veces «no se pudo verificar» no se cuenta aquí: lo da el seguimiento.\n'
         '\n'
         '| # | Hueco | Qué lo cubre | Vence | Lo aceptó |\n'
         '|---|---|---|---|---|\n'
         '| [H1] | [qué no se puede verificar] | [qué lo cubre mientras tanto] | [AAAA-MM-DD] | [Nombre Apellido, o la decisión] |\n'),],
    # 2.2.5 (decisionbits-product/method#2026-12-07): the phase's state is deduced from its pieces, so the plan loses its
    # «Estado» column and the line that explained its values. Juanjo Jiménez-Alfaro approved this exception on 2026-12-07.
    "skills/development/plantillas/plan.md": [
        ("| Fase | Qué podrá hacer quién | Versión | Listo cuando | Estado |\n|---|---|---|---|---|\n"
         "| F1 · [name] | [One sentence] | [version] | [Something that is checked] | en curso |\n"
         "| F2 · [name] | | | | pendiente |\n\nEstado: `cerrada`, `en curso` (only one) or `pendiente`.\n",
         "| Fase | Qué podrá hacer quién | Versión | Listo cuando |\n|---|---|---|---|\n"
         "| F1 · [name] | [One sentence] | [version] | [Something that is checked] |\n"
         "| F2 · [name] | | | |\n"),
        # 2.2.5 (decisionbits-product/method#2026-12-07 and -2): what the phase gate checked goes in the version's pull
        # request, and Claude's time comes from the tool's timestamps, without tokens. Approved by Juanjo on 2026-12-07.
        ('Horas: waits on [person]: [what]. Claude: [time] · [tokens], as the tool reports them, blank where it gives none.',
         "Horas: waits on [person]: [what]. Claude: [time], from the tool's timestamps, blank where they give none."),
        ('Al cerrar la fase, cada línea del alcance:',
         'En el PR de la versión que resuelve su última pieza, cada línea del alcance:'),
        ("«Uso real» and the scope's lines are filled at the phase gate.",
         "«Uso real» and the scope's lines are filled in the pull request of the version that resolves the phase's last piece."),],
    # 2.2.5 (decisionbits-product/method#2026-12-07-3): the design points to the project's scope instead of copying it,
    # and changes with the yes of whoever accepts on «Design:». Approved by Juanjo Jiménez-Alfaro on 2026-12-07.
    "skills/development/plantillas/diseno.md": [
        ('**The rule:** what is not here (a screen, a rule, a concept) enters only with a decision, and that session',
         "**The rule:** what is not here (a screen, a rule, a concept) enters only with the yes of whoever accepts, written on the pull request's line «Design:», and that session"),
        ('## Alcance\n[What it is for, in a few points. What does not serve one of them is outside the scope, and the scope changes first, by a decision that says it extends it.]\n1. [One sentence]\n',
         "## Alcance\nThe project's, in its `proyecto.md`: this design points to it and does not copy it. What does not serve one of its lines is outside the scope, and the scope changes first, by a decision that says it extends it.\n"),
        # 2.3.0 (P106, decisionbits-product/plugin#2026-12-08-6 and -9): the design asks how the product will be tested.
        # Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-08.
        ('- Un fallo en Prod: [how it is noticed and how it is undone]\n\n## Lo que está abierto',
         '- Un fallo en Prod: [how it is noticed and how it is undone]\n- Cómo se probará el producto: [el tipo de producto, dónde corre antes del sí, con qué cuentas y datos, o «no aplica» y por qué]\n\n## Lo que está abierto'),],
}
NEW_SKILL = "skills/new/SKILL.md"
FENCE = re.compile(r"^```[^\n]*\n(.*?)^```", re.M | re.S)


class SetUp(Exception):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def renamed_from(data, renames, digest):
    """True if `data` is the pre-P62 template of `digest` with every old name replaced by its new one, and nothing else."""
    text = data.decode("utf-8", errors="strict")
    for o, n in renames:
        # An old text that the new one holds (P106: a template that only grows by appending) stays in the file; the
        # digest below still requires the rest to be the old template byte for byte.
        if (o in text and o not in n) or n not in text:
            return False
        text = text.replace(n, o)
    return sha(text.encode("utf-8")) == digest


def load_pack(plugin):
    f = plugin / LANGUAGE
    if not f.is_file():
        return None
    name = "p62_language_" + plugin.name.replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses looks the module up while building the class
    spec.loader.exec_module(mod)
    return {"ES": json.loads(json.dumps(dataclasses.asdict(mod.ES), ensure_ascii=False)), "PACKS": sorted(mod.PACKS)}


def fenced(text):
    return FENCE.findall(text)


def write_reference():
    pack = load_pack(OLD_PLUGIN)
    if pack is None:
        raise SetUp(f"no {OLD_PLUGIN / LANGUAGE}")
    templates = {}
    for rel in TEMPLATES:
        f = OLD_PLUGIN / rel
        if not f.is_file():
            raise SetUp(f"no {f}")
        templates[rel] = sha(f.read_bytes())
    blocks = fenced((OLD_PLUGIN / NEW_SKILL).read_text(encoding="utf-8"))
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data["root"] = {"made_from": "version-2-0-0 at 9fa7fca, plugins/memoria", "pack": pack, "templates": templates,
                    "new_skill_blocks": blocks}
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «root» in {REFERENCE.name}: {len(pack['ES'])} pack fields, {len(templates)} templates, {len(blocks)} blocks")


def reference():
    try:
        return json.loads(REFERENCE.read_text(encoding="utf-8"))["root"]
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «root»: {ex}")


def same_pack(problems, ref):
    pack = load_pack(NEW_PLUGIN)
    if pack is None:
        problems.append(f"there is no {(NEW_PLUGIN / LANGUAGE).relative_to(REPO)} yet")
        return
    if pack["PACKS"] != ref["pack"]["PACKS"]:
        problems.append(f"the packs are {pack['PACKS']}, and before P62 {ref['pack']['PACKS']}")
    old, new = ref["pack"]["ES"], pack["ES"]
    for k in sorted(set(old) | set(new)):
        if k not in new:
            problems.append(f"ES.{k} is gone (it was {json.dumps(old[k], ensure_ascii=False)[:120]})")
        elif k not in old:
            problems.append(f"ES.{k} is new: {json.dumps(new[k], ensure_ascii=False)[:120]}")
        elif old[k] != new[k]:
            problems.append(f"ES.{k} changed: {json.dumps(old[k], ensure_ascii=False)[:120]} -> "
                            f"{json.dumps(new[k], ensure_ascii=False)[:120]}")


def same_templates(problems, ref):
    for rel, digest in sorted(ref["templates"].items()):
        folder = NEW_PLUGIN / TEMPLATES[rel]
        if not folder.is_dir():
            problems.append(f"{rel}: there is no {folder.relative_to(REPO)} yet")
            continue
        renames = SCRIPT_RENAMES.get(rel, []) + APPROVED_CHANGES.get(rel, [])
        found = [f for f in sorted(folder.rglob("*")) if f.is_file() and sha(f.read_bytes()) == digest]
        if renames:
            found = [f for f in sorted(folder.rglob("*")) if f.is_file() and renamed_from(f.read_bytes(), renames, digest)]
        if not found:
            what = "its bytes" if not renames else "its bytes with only " + ", ".join(f"{o} -> {n}" for o, n in renames)
            problems.append(f"{rel}: no file of {folder.relative_to(REPO)} has {what} (sha256 {digest[:12]}…)")


def same_blocks(problems, ref):
    f = NEW_PLUGIN / NEW_SKILL
    if not f.is_file():
        problems.append(f"there is no {f.relative_to(REPO)} yet")
        return
    now = fenced(f.read_text(encoding="utf-8"))
    for i, block in enumerate(ref["new_skill_blocks"], 1):
        if block not in now:
            first = block.strip().splitlines()[0] if block.strip() else ""
            problems.append(f"fenced block {i} of {NEW_SKILL} («{first[:60]}») is not, byte for byte, a block of the new one")


def keeps_its_names(problems):
    ref = reference()
    same_pack(problems, ref)
    same_templates(problems, ref)
    same_blocks(problems, ref)


CASES = [("A root keeps its names (esencial)", keeps_its_names)]


def main():
    if "--write-reference" in sys.argv[1:]:
        try:
            write_reference()
        except SetUp as ex:
            print(f"Could not write the reference: {ex}")
            return 2
        return 0
    failures = 0
    try:
        for title, case in CASES:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
