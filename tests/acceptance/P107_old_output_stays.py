#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 10 (esencial): lo de antes sigue igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

10. Lo de antes sigue igual (esencial). Dada la configuración de P106 (escenario 9), cuando corre `audit.py --json`,
    entonces las claves de hoy salen igual (R5, R10 y R11 siguen en `sin_api`) y lo nuevo va en claves nuevas
    (`presupuesto`, `claude_ship`, `a_mano`); en texto, las líneas de hoy siguen y lo nuevo va después. El código de
    salida depende solo de las filas, como hoy. Con `--escribir` cambian solo celdas de PL y R, y las secciones del
    proyecto quedan byte a byte.

How: «today» is audit.py of fded5b5 (version-2-3-0 with P106, before P107), taken with `git archive` with the plugin's
`lib/` of that commit into a temporary folder and run the same way. The configuration is P106's of its scenario 9: P07's
configuracion.md with both new sections of the template filled in (P106_filled_configuration_same.new_sections). The
data are the base data (P107_budget_warns_never_blocks.py) with each pull request's checks, `politicas` [] and the tree
read whole. With the same root and data, today's and the new audit.py:
- `--json`: every key of today's JSON has the same value in the new one, «sin_api» lists R5, and the new one has the keys
  «presupuesto», «claude_ship» and «a_mano»;
- text: today's lines are the first lines of the new output, in order, and the new output has more after them;
- the exit code is the same; and also with the data of an older collect_github.py (without P107's keys: everything new
  «sin comprobar»), where today's audit exits with 0;
- `--escribir` (and `--json --escribir`): the configuracion.md after the new one is byte for byte the one after today's.
Usage, from the repository root: python3 -I tests/acceptance/P107_old_output_stays.py (0 passes, 1 fails, 2 could not
be set up).
"""
import atexit, io, json, pathlib, shutil, subprocess, sys, tarfile, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402
import P106_filled_configuration_same as F  # noqa: E402  (the new sections of the template, filled in)
import P107_budget_warns_never_blocks as H  # noqa: E402  (the data, the audit's runs)

OLD_COMMIT = "fded5b5"   # version-2-3-0 with P106 (P106 · los ocho pasos declarados en la configuración)
PARTS = ["plugins/decisionbits-local/lib", "plugins/decisionbits-local/skills/development"]
NEW_KEYS = ("presupuesto", "claude_ship", "a_mano")


def old_audit():
    """audit.py as it was at OLD_COMMIT, with what it imports, in a temporary folder."""
    try:
        r = subprocess.run(["git", "archive", "--format=tar", OLD_COMMIT] + PARTS, cwd=str(A.REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise flow.Montaje(f"git could not be run: {e}")
    if r.returncode != 0:
        raise flow.Montaje(f"git archive {OLD_COMMIT} failed: {r.stderr.decode('utf-8', 'replace')[-200:]}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="audit-de-hoy-"))
    atexit.register(shutil.rmtree, tmp, True)
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        for m in t.getmembers():
            if m.name.startswith("/") or ".." in m.name.split("/") or not (m.isfile() or m.isdir()):
                raise flow.Montaje(f"git archive gave an unexpected entry {m.name}")
        if hasattr(tarfile, "data_filter"):   # Python 3.12+, and the security releases before it
            t.extractall(str(tmp), filter="data")
        else:
            t.extractall(str(tmp))
    p = tmp / PARTS[1] / "audit.py"
    if not p.is_file():
        raise flow.Montaje(f"there was no audit.py at {OLD_COMMIT}")
    return p


def dumps(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True)


def scenarios(rep):
    problems = []
    old = old_audit()
    sections = F.new_sections(problems)
    b = H.base(problems)
    if sections is not None and b is not None:
        config = A.CONFIGURATION + "\n" + sections["Cómo se trabaja"] + "\n" + sections["Huecos aceptados"]
        data = H.with_policies(H.with_checks(b, {}), [])
        for write in (False, True):
            rc0, _, _, j0, after0 = H.audit(problems, data, config=config, as_json=True, write=write, script=old)
            rc1, _, _, j1, after1 = H.audit(problems, data, config=config, as_json=True, write=write)
            mode = "--json" + (" --escribir" if write else "")
            if j0 is not None and j1 is not None:
                for k, v in j0.items():
                    if dumps(j1.get(k)) != dumps(v):
                        problems.append(f"with {mode}, «{k}» is {dumps(j1.get(k))[:200]}, and today {dumps(v)[:200]}")
                missing = [k for k in NEW_KEYS if k not in j1]
                if missing:
                    problems.append(f"with {mode}, the JSON has no key {', '.join('«' + k + '»' for k in missing)}")
                if "R5" not in (j1.get("sin_api") or []):
                    problems.append(f"with {mode}, «sin_api» does not list R5: {dumps(j1.get('sin_api'))}")
            if rc0 is not None and rc1 is not None and rc0 != rc1:
                problems.append(f"with {mode}, audit.py exits with {rc1}, and today with {rc0}")
            if write and after0 is not None and after1 != after0:
                problems.append("with --escribir, configuracion.md is not byte for byte the one today's audit.py writes")
        rc0, out0, _, _, _ = H.audit(problems, data, config=config, script=old)
        rc1, out1, _, _, _ = H.audit(problems, data, config=config)
        if rc0 is not None and rc1 is not None:
            l0, l1 = out0.rstrip("\n").split("\n"), out1.rstrip("\n").split("\n")
            if l1[:len(l0)] != l0:
                at = next((n for n in range(len(l0)) if n >= len(l1) or l1[n] != l0[n]), len(l0))
                problems.append(f"in text, today's line {at + 1} «{l0[at][:120]}» is "
                                f"«{(l1[at] if at < len(l1) else '(nothing)')[:120]}»")
            elif len(l1) <= len(l0):
                problems.append("in text, nothing new comes after today's lines")
            if rc0 != rc1:
                problems.append(f"in text, audit.py exits with {rc1}, and today with {rc0}")
        _, _, _, _, after0 = H.audit(problems, data, config=config, write=True, script=old)
        _, _, _, _, after1 = H.audit(problems, data, config=config, write=True)
        if after0 is not None and after1 != after0:
            problems.append("with --escribir (text), configuracion.md is not byte for byte the one today's audit.py writes")
        older = H.as_older(data)
        rc0, _, _, _, _ = H.audit(problems, older, config=config, script=old)
        rc1, _, _, _, _ = H.audit(problems, older, config=config)
        if rc0 is not None and rc1 is not None and rc0 != rc1:
            problems.append(f"with the data of an older collect_github.py, audit.py exits with {rc1}, and today with {rc0}")
    rep.escenario("Lo de antes sigue igual (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
