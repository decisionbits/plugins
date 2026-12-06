#!/usr/bin/env python3
"""P81 · A private repository without access (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»; 5 changed
with his yes of 2026-12-06, «Sin token, privados desde la nube»: a «sensitive» field of the plugin reaches hooks and MCP
servers, never a script Claude runs, so the plugin keeps no token).

5. A private repository without access. Given a repository GitHub does not answer without credentials, when the
   follow-up runs, then nothing is saved and the tab says «falta acceso de GitHub a <repo>» and that it is read from a
   cloud session with the repository attached, not «no encontrado».
   (Until 2026-12-06: «…and no token was entered, … the tab says «falta el token de GitHub para <repo>»…».)

From four sides (decided in the scenarios' brief):
- follow_up.py --save, run as P81_never_gh.py runs it, against the fake GitHub with muestra/portal private (404 without
  credentials, as GitHub answers): it exits with 3, the root stays the same byte for byte (with an earlier
  seguimiento.md), and its output says «falta acceso de GitHub a muestra/portal», names the cloud session, and not «no
  encontrado»; Added: with the computer's GH_TOKEN and GITHUB_TOKEN set, it still sends no credential and saves nothing;
- the board task (board-task/SKILL.md): the section that names «Actualizar desarrollo de» passes the follow-up's
  message to the generator with --aviso-desarrollo;
- the generator: build_view.py <root> <out> --aviso-desarrollo "ventas/portal=<texto>" over the sample root of P61
  writes it as «aviso» in desarrollo/ventas--portal.json; Added: without the flag there is no «aviso»;
- the page: paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) with dv.aviso = «falta acceso de GitHub a
  decisionbits/privado» shows that line before «Qué es», and nowhere «no encontrado».
Usage, from the repository root: python3 -I tests/acceptance/P81_private_without_access.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the fake GitHub and how follow_up.py is run)
import P81_button_updates_development as B  # noqa: E402  (the board task's text and the generator with flags)
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

SAYS = f"falta acceso de GitHub a {G.REPOSITORY}"
CLOUD = "sesión en la nube"
NOT_FOUND = "no encontrado"
BOARD_NOTICE = "falta acceso de GitHub a decisionbits/privado"


def _two_times(root, out, base, *extra):
    """Inventory on the root and generation on a copy of «leer», as the board task does. Returns (code, output, inventory)."""
    def run(*a):
        return subprocess.run([sys.executable, "-I", str(G.GENERATOR), *map(str, a)], cwd=str(G.REPO), stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, errors="replace", timeout=120)
    hs = []
    if base:
        hs = json.loads((base / "meta" / "estado.json").read_text(encoding="utf-8")).get("huellas") or []
    i = run(root, "--inventario", *(["--sin-cambios", ",".join(hs)] if hs else []))
    if i.returncode:
        return i.returncode, i.stdout + i.stderr, {}
    inv = json.loads(i.stdout)
    cop = out.parent / (out.name + "-copia")
    shutil.rmtree(cop, ignore_errors=True); cop.mkdir(parents=True)
    for r_ in inv["leer"]:
        (cop / r_).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(root / r_, cop / r_)
    ip = out.parent / (out.name + "-inventario.json")
    ip.write_text(json.dumps(inv["inventario"], ensure_ascii=False), encoding="utf-8")
    g = run(cop, out, "--desde-inventario", ip, *(["--previos", base] if base else []), *extra)
    return g.returncode, g.stdout + g.stderr, inv["inventario"]


def reused_notice(problems):
    root = P61.root()
    w = root.parent
    rc, out, _ = _two_times(root, w / "g0", None)
    if rc:
        problems.append(f"(added) the first generation in two times failed ({rc}): {G.short(out, 300)}"); return
    base = w / "base0"; shutil.copytree(w / "g0", base, ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
    rc, out, inv = _two_times(root, w / "g1", base, "--aviso-desarrollo", f"{P61.PORTAL}={BOARD_NOTICE}")
    if rc:
        problems.append(f"(added) the generation that reuses the base failed ({rc}): {G.short(out, 300)}"); return
    if P61.PORTAL_ID not in (inv.get("reusar") or []):
        problems.append(f"(added) the inventory did not reuse {P61.PORTAL_ID}, so this check proves nothing: {inv.get('reusar')}")
    d = json.loads((w / "g1" / "desarrollo" / f"{P61.PORTAL_ID}.json").read_text(encoding="utf-8"))
    if d.get("aviso") != BOARD_NOTICE:
        problems.append(f"(added) a project taken from the base does not carry the --aviso-desarrollo: {d.get('aviso')!r}")
    base1 = w / "base1"; shutil.copytree(w / "g1", base1, ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
    rc, out, _ = _two_times(root, w / "g2", base1)
    d = json.loads((w / "g2" / "desarrollo" / f"{P61.PORTAL_ID}.json").read_text(encoding="utf-8")) if not rc else {}
    if rc or d.get("aviso"):
        problems.append(f"(added) the next generation without --aviso-desarrollo keeps the old notice ({rc}): {d.get('aviso')!r}")


def scenarios(inf):
    problems = []
    # the follow-up against a private repository
    gh = G.FakeGitHub(G.routes(), private={G.REPOSITORY})
    r = G.follow_up_root(G.PREVIOUS)
    before = G.snapshot(r)
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url)
    if rc != 3:
        problems.append(f"follow_up.py --save on a private repository without access exited with {rc}, not 3"
                        + (" (it ran `gh`)" if ran else "") + f": {G.short(out + err, 300)}")
    if G.snapshot(r) != before:
        problems.append("follow_up.py --save on a private repository without access changed the folder")
    if SAYS not in out + err:
        problems.append(f"the output of follow_up.py does not say «{SAYS}»: {G.short(out + err, 300)}")
    elif CLOUD not in out + err:
        problems.append(f"the output of follow_up.py does not say how to read it («{CLOUD}»): {G.short(out + err, 300)}")
    if NOT_FOUND in (out + err).lower():
        problems.append(f"the output of follow_up.py says «{NOT_FOUND}»")
    # Added: with the computer's credentials set, none is sent and nothing is saved
    gh = G.FakeGitHub(G.routes(), private={G.REPOSITORY})
    r = G.follow_up_root(G.PREVIOUS)
    before = G.snapshot(r)
    rc, out, err, ran, asked = G.follow_up(r, api=gh.url, token=G.TOKEN)
    if rc != 3 or G.snapshot(r) != before or any(a for _, a in gh.requests):
        problems.append(f"(added) with the computer's GH_TOKEN and GITHUB_TOKEN set, follow_up.py --save on the private "
                        f"repository exited with {rc}, changed the folder or sent a credential: {G.short(out + err, 300)}")
    # the board task passes the message to the generator
    sec = B.task_section(problems)
    if sec and "--aviso-desarrollo" not in sec:
        problems.append(f"the section of board-task/SKILL.md that names «{B.TRIGGER_TEXT}» does not pass the follow-up's "
                        "message with --aviso-desarrollo")
    # the generator writes it as «aviso» in the project's development JSON
    root = P61.root()
    d = P61.development_data(*B.generate(root, "--aviso-desarrollo", f"{P61.PORTAL}={BOARD_NOTICE}"), problems)
    if d is not None:
        P05.igual(problems, "«aviso» of desarrollo/ventas--portal.json with --aviso-desarrollo", d.get("aviso"), BOARD_NOTICE)
    d = P61.development_data(*B.generate(P61.root()), problems)
    if d is not None and d.get("aviso"):
        problems.append(f"(added) without --aviso-desarrollo, desarrollo/ventas--portal.json carries «aviso» "
                        f"{json.dumps(d.get('aviso'), ensure_ascii=False)}")
    # Added (review of 2.2.0): on the board task's real path the project did not change, so the generator takes it from
    # the base (--sin-cambios); the notice still comes out, and the next generation without it clears it
    reused_notice(problems)
    # the page shows it at the top of the tab
    dev = P61.dev_by_hand()
    dev["aviso"] = BOARD_NOTICE
    h = P59.html_of("paginaProyecto", [P61.d_with_development(dev), P61.PORTAL_ID, P61.DEV_TAB], problems)
    if h is not None:
        text = P59.text_of(h)
        heads = [s for t, s, _ in P59.headings(h) if t == "Qué es"]
        at = h.find(BOARD_NOTICE)
        if BOARD_NOTICE not in text:
            problems.append(f"the «Desarrollo» tab with dv.aviso does not say «{BOARD_NOTICE}»")
        elif heads and at > heads[0]:
            problems.append(f"the «Desarrollo» tab says «{BOARD_NOTICE}» after «Qué es», not at the top")
        if NOT_FOUND in text.lower():
            problems.append(f"the «Desarrollo» tab says «{NOT_FOUND}»")
    inf.escenario("A private repository without access", problems)


if __name__ == "__main__":
    flow.principal("P81", scenarios)
