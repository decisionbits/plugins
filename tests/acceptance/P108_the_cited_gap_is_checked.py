#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 9: el hueco citado se comprueba.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

9. El hueco citado se comprueba. Dado `follow_up.py <raíz> <área/proyecto> --hueco H2`, entonces dice «vale hasta
   AAAA-MM-DD», «vencido el AAAA-MM-DD» o «no está en la configuración»; «Vence» incluye ese día. Solo con «vale hasta»
   la cita cubre el «no se pudo verificar»; si no, cuenta como fallo del momento.

How: `follow_up.py <raíz> ventas/portal --hueco <id>` over P81's sample root (its guia.md says «Zona horaria: UTC», so
the script's today is today in UTC, which the test computes the same way), with
`ventas/portal/entregables/configuracion.md` made from the kit's template (skills/development/templates/
configuration.md) with its example row of «Huecos aceptados» replaced by H1 (vence yesterday), H2 (vence today) and
H3 (vence in a year). Run with the network closed and a fake `gh` that must not run, as P81 runs the scripts. Its
standard output, without blank lines, is exactly one line:
- `--hueco H2`: «vale hasta <today>» («Vence» includes that day);
- `--hueco H3`: «vale hasta <in a year>»;
- `--hueco H1`: «vencido el <yesterday>»;
- `--hueco H7`: «no está en la configuración»;
- `--hueco H1` with the template as it is (its example row «[H1]» reads as no gap), and with no configuracion.md: «no
  está en la configuración».
The exit code is not looked at: the scenario does not fix it. «Solo con vale hasta la cita cubre…» is the agent's:
verifier.md or the skill's section «## The verification» names «--hueco» and «vale hasta» (text).

This file also holds what P109 shares with it: the configuration with filled «Huecos aceptados», the dates and how
follow_up.py is run with extra arguments.
Usage, from the repository root: python3 -I tests/acceptance/P108_the_cited_gap_is_checked.py (0 passes, 1 fails, 2
could not be set up).
"""
import datetime, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402  (the sample root, how a script is run against the fake GitHub)
import P108_recipe_by_product_type as T  # noqa: E402  (how the texts are read)

TEMPLATE = G.DEVELOPMENT / "templates" / "configuration.md"
CONFIG = "ventas/portal/entregables/configuracion.md"
GAPS = "## Huecos aceptados"


def day(delta=0):
    """Today in UTC (the sample organization's zone) plus delta days, as AAAA-MM-DD."""
    return (datetime.datetime.now(datetime.timezone.utc).date() + datetime.timedelta(days=delta)).isoformat()


def configuration(gaps=None):
    """The kit's configuration template with its example row of «Huecos aceptados» replaced by gaps
    ([(id, hueco, cubre, vence, aceptó)]); gaps None leaves the template as it is."""
    if not TEMPLATE.is_file():
        raise flow.Montaje(f"the configuration template is not at {TEMPLATE.relative_to(G.REPO)}")
    t = TEMPLATE.read_text(encoding="utf-8")
    if gaps is None:
        return t
    lines = t.split("\n")
    try:
        i = lines.index(GAPS)
    except ValueError:
        raise flow.Montaje(f"the configuration template has no section «{GAPS}»")
    rows = [n for n in range(i, len(lines)) if lines[n].startswith("| [H")]
    if len(rows) != 1:
        raise flow.Montaje(f"the template's «{GAPS}» has not exactly one example row «| [H…»")
    lines[rows[0]:rows[0] + 1] = [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in gaps]
    return "\n".join(lines)


def follow_up(root, *args):
    """follow_up.py <root> ventas/portal <args> with the network closed but for 127.0.0.1: (code, stdout, stderr)."""
    if not G.FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {G.FOLLOW_UP.relative_to(G.REPO)}")
    rc, out, err, ran, asked = G.run([G.FOLLOW_UP, root, G.PORTAL] + list(args), api="http://127.0.0.1:9")
    if ran:
        err += f"\n(a `gh` process was started: «{asked[:120]}»)"
    return rc, out, err


def three():
    return [("H1", "Las capturas de la tienda", "Una revisión a mano", day(-1), "Ana Pérez"),
            ("H2", "El pago real", "El modo de prueba del proveedor", day(0), "Ana Pérez"),
            ("H3", "El correo", "Un buzón de prueba", day(365), "decisión ventas/portal#2026-12-01-1")]


def scenarios(rep):
    problems = []
    root = G.follow_up_root(extra={CONFIG: configuration(three())})
    cases = (("H2", f"vale hasta {day(0)}"), ("H3", f"vale hasta {day(365)}"), ("H1", f"vencido el {day(-1)}"),
             ("H7", "no está en la configuración"))
    for gap, want in cases:
        rc, out, err = follow_up(root, "--hueco", gap)
        got = [l.strip() for l in out.split("\n") if l.strip()]
        if got != [want]:
            problems.append(f"--hueco {gap} prints {got[:3]} (exit {rc}; {G.short(err, 160)}), not the one line «{want}»")
    for what, files in (("with the template's example row only", {CONFIG: configuration()}), ("without configuracion.md", {})):
        rc, out, err = follow_up(G.follow_up_root(extra=files), "--hueco", "H1")
        got = [l.strip() for l in out.split("\n") if l.strip()]
        if got != ["no está en la configuración"]:
            problems.append(f"{what}, --hueco H1 prints {got[:3]} (exit {rc}; {G.short(err, 160)}), not the one line "
                            "«no está en la configuración»")
    text = T.verifier() + "\n" + T.section()
    for phrase in ("--hueco", "vale hasta"):
        if not re.search(re.escape(phrase), text):
            problems.append(f"neither {T.V} nor {T.S} says «{phrase}» (only «vale hasta» covers a cited gap)")
    rep.escenario("El hueco citado se comprueba", problems)


if __name__ == "__main__":   # P109 imports what it shares from here
    flow.principal("P108", scenarios)
