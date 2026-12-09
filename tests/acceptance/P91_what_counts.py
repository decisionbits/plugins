#!/usr/bin/env python3
"""P91 · What counts as a gap (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

9. What counts as a gap. The notice checks: design, prototypes, architecture, its two diagrams, plan, configuration, a
   follow-up older than 7 days or none, and an architecture older than its design. Nothing else.

Through the new pure function kitIncompleto(p, dv, hoy) of the «paginas» block of view.html, run with node as P59 does
(decided in the scenarios' brief), over the complete kit of P91_kit_notice.py with each gap switched on alone: it gives
exactly that gap, with its sentence; without the architecture, only that one (its two drawings and «older than its
design» come with it); a follow-up exactly 7 days old is not a gap, one of 8 is, and none is. With several on, they come
in the brief's order: design, prototypes, architecture, data-model drawing, architecture drawing, plan, configuration,
follow-up, architecture older than design. «Nothing else» is read as: a complete kit whose design lacks «Alcance» and
«Lo que está abierto» and that carries a warning gives no gap (changed in 2.3.3, P111, scenario 7, approved by Juanjo
Jiménez-Alfaro on 2026-12-09: it gives those two, the piece outside the plan and the design's sections, and nothing else). «Each gap with its line» is read as: two different gaps
never give the same «falta» text, even when they share the sentence (the drawings and the architecture).
Added beyond the scenario: the generator (build_view.py over P61's sample root) writes fuentes.plan, truthy with
entregables/plan.md and falsy without it, and fuentes.configuracion, truthy with entregables/configuracion.md and falsy
without it, which is what kitIncompleto reads.
Usage, from the repository root: python3 -I tests/acceptance/P91_what_counts.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P81_button_updates_development as B  # noqa: E402  (the generator over a root)
import P91_kit_notice as K  # noqa: E402  (the complete kit, the gaps and kitIncompleto)
import json  # noqa: E402


def sentences(dv, problems):
    k = K.kit(dv, problems)
    return None if k is None else ([x["frase"] for x in k], [x["falta"] for x in k])


def scenarios(inf):
    problems = []
    S = K.SENTENCE
    cases = [(f"only «{g}»", K.with_gaps(g), [S[g]]) for g in K.ORDER if g != "seguimiento"]
    cases += [("no follow-up", K.with_gaps("seguimiento"), [S["seguimiento"]]),
              ("a follow-up of exactly 7 days", K.with_gaps(follow_up_days=7), []),
              ("a follow-up of 8 days", K.with_gaps(follow_up_days=8), [S["seguimiento"]]),
              ("without architecture, nor its drawings, nor its date", K.with_gaps("arquitectura"), [S["arquitectura"]]),
              ("all but design and architecture, in order",
               K.with_gaps("prototipos", "modelo", "dibujo_arquitectura", "plan", "configuracion", "arquitectura_vieja",
                           follow_up_days=30),
               [S[g] for g in ("prototipos", "modelo", "dibujo_arquitectura", "plan", "configuracion", "seguimiento",
                               "arquitectura_vieja")]),
              ("design and architecture missing with the rest, in order",
               K.with_gaps("diseno", "prototipos", "arquitectura", "plan", "configuracion", "seguimiento"),
               [S[g] for g in ("diseno", "prototipos", "arquitectura", "plan", "configuracion", "seguimiento")])]
    nothing_else = K.complete()
    nothing_else["diseno"]["faltan"] = ["Alcance", "Lo que está abierto"]
    nothing_else["avisos"] = [{"parte": "plan", "texto": "P09 es de la fase «F9», que no está en «Fases»"}]
    # 2.3.3 (P111, scenario 7, approved by Juanjo Jiménez-Alfaro on 2026-12-09): every warning of the tab counts, so a
    # design without its sections and a piece outside the plan are two gaps now; before 2.3.3 this case gave []
    cases.append(("nothing else: a design without «Alcance» and a warning", nothing_else,
                  [f"pon P09 en el plan de {K.NAME}", f"completa el diseño de {K.NAME}"]))
    faltas = {}
    for what, dv, want in cases:
        before = len(problems)
        got = sentences(dv, problems)
        if got is None:
            if len(problems) > before and "define kitIncompleto" in problems[-1]:
                break   # the function is missing: once is enough
            continue
        if got[0] != want:
            problems.append(f"kitIncompleto with {what} gives {json.dumps(got[0], ensure_ascii=False)}, "
                            f"not {json.dumps(want, ensure_ascii=False)}")
        elif what.startswith("only «"):
            faltas[what] = got[1][0]
    repeated = {f for f in faltas.values() if list(faltas.values()).count(f) > 1}
    if repeated:
        problems.append(f"different gaps give the same «falta»: {sorted(repeated)}")
    inf.escenario("What counts as a gap", problems)

    # Added: the generator says whether the plan and the configuration exist
    problems = []
    for what, kw, plan, conf in (("with plan.md and configuracion.md",
                                  {"files": {K.CONFIGURATION: "---\nestado: vigente\n---\n\n# Configuración\n"}}, True, True),
                                 ("with plan.md and without configuracion.md", {}, True, False),
                                 ("without plan.md", {"delete": [P05.PLAN]}, False, False)):
        d = P61.development_data(*B.generate(P61.root(**kw)), problems)
        if d is None:
            continue
        f = d.get("fuentes") or {}
        for key, want in (("plan", plan), ("configuracion", conf)):
            if key not in f:
                problems.append(f"{what}: desarrollo/ventas--portal.json has no fuentes.{key}")
            elif bool(f[key]) is not want:
                problems.append(f"{what}: fuentes.{key} is {json.dumps(f[key], ensure_ascii=False)}, "
                                f"not {'truthy' if want else 'falsy'}")
    # Added (2.2.0, found on Juanjo's board on 2026-12-05): in two times, the inventory and then the generation on a copy,
    # as the board's task does, an .md of entregables/ with «actualizado» counts as present too; before, the inventory
    # left it out and the board said «Sin arquitectura» with the architecture in the folder
    root = P61.root(files={K.CONFIGURATION: "---\nestado: vigente\nactualizado: 2026-12-01\n---\n\n# Configuración\n",
                           P61.ARCHITECTURE: "---\nestado: vigente\nactualizado: 2026-12-01\n---\n\n# Arquitectura\n"})
    d = two_times(root, problems)
    if d is not None:
        f = d.get("fuentes") or {}
        for key in ("configuracion", "arquitectura"):
            if not f.get(key):
                problems.append(f"in two times (inventory, then the copy): fuentes.{key} is "
                                f"{json.dumps(f.get(key), ensure_ascii=False)}, with the file in the folder")
    inf.escenario("(añadido) The generator writes fuentes.plan and fuentes.configuracion", problems)


def two_times(root, problems):
    """The board task's path: build_view.py --inventario on the root, the files it asks for copied, and the generation on
    the copy with --desde-inventario. The project's development JSON, or None with the reason in problems."""
    import shutil, subprocess, tempfile
    gen, work = str(P61.GENERATOR), pathlib.Path(tempfile.mkdtemp(prefix="p91-dos-tiempos-"))
    try:
        r = subprocess.run([sys.executable, "-I", gen, str(root), "--inventario"], cwd=str(P61.REPO), stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=120)
        out = json.loads(r.stdout)
        copy = work / "copia"
        for rel in out["leer"]:
            (copy / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / rel, copy / rel)
        (work / "inv.json").write_text(json.dumps(out["inventario"], ensure_ascii=False), encoding="utf-8")
        sal = work / "salida"
        r = subprocess.run([sys.executable, "-I", gen, str(copy), str(sal), "--desde-inventario", str(work / "inv.json")],
                           cwd=str(P61.REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, timeout=120)
        return P61.development_data(r.returncode, r.stdout, sal, problems)
    except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as e:
        problems.append(f"in two times, the generator could not be run: {e}")
        return None


if __name__ == "__main__":
    flow.principal("P91", scenarios)
