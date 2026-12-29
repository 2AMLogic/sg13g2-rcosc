#!/usr/bin/env python3
"""Write the decks and `klt sim` requests of the #3 timing-resistor study.

    python3 make_requests.py

`rt` measures single resistors; `size.py` turns its report into `sizing.json`.
The other requests are written only once `sizing.json` exists.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = "libs.tech/ngspice/models"
TEMPS = [-40, -25, -10, 0, 15, 25, 40, 55, 70, 85, 100, 115, 125]
BIAS = 0.6  # V across a resistor, far end and substrate at 0 V
TYPES = ("rppd", "rhigh", "rsil")
WIDTHS = (0.5, 1, 2)  # um
SQUARES = (20, 80)  # drawn l/w
C_PAR = "50f"  # parasitic allowance on the timing node
T_EDGE = 1.025e-9  # 50 % point of the RC bench's input step
V_STEP = 1.2
RSH = {"rppd": (234, 260, 286), "rhigh": (1020, 1360, 1700)}


def tag(kind, w, squares):
    return f"{kind}_w{str(w).replace('.', 'p')}_n{squares}"


def pair_subckt(sizing) -> str:
    """Series pair a -> rppd segments -> rhigh -> b; mm=0 turns mismatch off."""
    p, h = sizing["rppd"], sizing["rhigh"]
    nodes = ["a"] + [f"n{i}" for i in range(1, p["count"] + h["count"])] + ["b"]
    devices = [("rppd", p)] * p["count"] + [("rhigh", h)] * h["count"]
    lines = [".subckt rtc_pair a b bn mm=1"]
    for i, (kind, d) in enumerate(devices):
        lines.append(f"XR{i + 1} {nodes[i]} {nodes[i + 1]} bn {kind} "
                     f"w={d['w_um']}u l={d['l_um']}u b=0 mm_ok={{mm}}")
    lines.append(".ends rtc_pair")
    return "\n".join(lines) + "\n"


def sections(res, cap=None):
    out = [{"lib": f"{MODELS}/cornerRES.lib", "section": res}]
    if cap:
        out.append({"lib": f"{MODELS}/cornerCAP.lib", "section": cap})
    return out


def request(netlist, process, temps, analysis, measurements, **extra):
    body = {
        "netlist": netlist,
        "engine": "ngspice",
        "models": {"pdk": "ihp-sg13g2", "lib": f"{MODELS}/cornerRES.lib"},
        "corners": {"process": process, "temperature_c": temps},
        "analysis": analysis,
        "measurements": measurements,
        "options": {
            "osdi_preload": [
                "$PDK_ROOT/ihp-sg13g2/libs.tech/ngspice/osdi/r3_cmc.osdi"],
            "ngspice_init": ["set num_threads=1", "set measureprec=10",
                             "set numdgt=10"],
            "keep_artifacts": True,
            "timeout_s": 60,
        },
    }
    body.update(extra)
    return body


def meas(name, card, unit):
    return {"name": name, "spice": card, "unit": unit}


def overridable():
    """Top-level declarations `corners.params` can alter (typical values).

    Only for decks run in the `res_typ` section: these follow the .lib card, so
    they would override the values of another section.
    """
    return "".join(f".param rsh_{k}={v[1]}\n" for k, v in RSH.items())


def all_combinations():
    """`corners.params` zips its arrays by row, so list all nine rows."""
    rows = [(p, h) for p in RSH["rppd"] for h in RSH["rhigh"]]
    return {"rsh_rppd": [p for p, _ in rows], "rsh_rhigh": [h for _, h in rows]}


def currents(names, analysis="dc", at=0):
    return [meas(f"i_{n}", f".meas {analysis} i_{n} find i(v_{n}) at={at}", "A")
            for n in names]


def source(name, top=BIAS, bottom="0"):
    return f"V_{name} h_{name} {bottom} {top}\n"


OP = {"kind": "dc", "args": "Vdmy 0 1 1"}  # two points, so .meas can read one
DUMMY = "Vdmy dmy 0 0\nRdmy dmy 0 1k\n"


def write(name, netlist, body) -> None:
    (HERE / f"{name}.spice").write_text(netlist)
    (HERE / f"{name}.request.json").write_text(json.dumps(body, indent=2) + "\n")


def singles() -> None:
    deck, names = "* #3 single resistors: one bias source per device\n" + DUMMY, []
    for kind in TYPES:
        for w in WIDTHS:
            for n in SQUARES:
                t = tag(kind, w, n)
                names.append(t)
                deck += source(t) + f"X{t} h_{t} 0 0 {kind} w={w}u l={w * n:g}u\n"
    corners = [{"name": s, "sections": sections(s)}
               for s in ("res_bcs", "res_typ", "res_wcs")]
    write("rt", deck, request("rt.spice", corners, TEMPS, OP, currents(names)))


def pair_runs(sizing) -> None:
    (HERE / "rtc_pair.spice").write_text(
        "* #3 compensated timing resistor (decision record 0007)\n"
        + pair_subckt(sizing))
    inc = ".include rtc_pair.spice\n"
    # the pair plus one lone resistor of each type, to show what an override moves
    witness = (source("pair") + "Xpair h_pair 0 0 rtc_pair\n"
               + "".join(source(f"one_{k}") +
                         f"Xone_{k} h_one_{k} 0 0 {k} w=1u l=20u\n" for k in TYPES))
    names = ["pair"] + [f"one_{k}" for k in TYPES]
    typ = [{"name": "res_typ", "sections": sections("res_typ")}]

    over = request("pair.spice", typ, TEMPS, OP, currents(names))
    over["corners"]["params"] = all_combinations()
    write("pair", "* #3 pair at independent sheet resistances\n" + overridable() + inc
          + DUMMY + witness, over)

    joint = [{"name": s, "sections": sections(s)} for s in ("res_bcs", "res_wcs")]
    write("joint", "* #3 pair in the PDK's own joint sections, to check the override\n"
          + inc + DUMMY + witness,
          request("joint.spice", joint, TEMPS, OP, currents(names)))

    # voltage: 'pair' from ground; 'high' and 'low' split a common-mode offset
    volt = ("* #3 voltage dependence: end-to-end voltage sweep and end-to-substrate offset\n"
            + inc + "Vsw s 0 0\n"
            + "B_pair h_pair 0 V=v(s)\nV_pair h_pair p 0\nXpair p 0 0 rtc_pair\n"
            + "V_off o 0 0.6\nB_high h_high o V=v(s)*0.5\nV_high h_high q 0\n"
            + "Xhigh q o 0 rtc_pair\n")
    points = [0.01, 0.1, 0.3, 0.6, 0.9, 1.2, 1.32]
    vm = []
    for i, v in enumerate(points):
        vm.append(meas(f"i_pair_{i}", f".meas dc i_pair_{i} find i(v_pair) at={v}", "A"))
        vm.append(meas(f"i_high_{i}", f".meas dc i_high_{i} find i(v_high) at={v}", "A"))
    write("volt", volt, request("volt.spice", typ, [-40, 25, 125],
                                {"kind": "dc", "args": "Vsw 0 1.32 0.01"}, vm))

    # RC time: the pair, and the single rppd of the #4 draft for comparison
    rc = ("* #3 RC time: a step charges cap_cmim (1 pF) through the resistor\n" + overridable() + inc
          + f"Vin in 0 PULSE(0 {V_STEP} 1n 0.05n 0.05n 1u 2u)\n"
          + "Xpair in out 0 rtc_pair\nXc out 0 cap_cmim w=25.8u l=25.8u\n"
          + f"Cpar out 0 {C_PAR}\n"
          + "Xref in ref 0 rppd w=0.5u l=78u\nXcref ref 0 cap_cmim w=25.8u l=25.8u\n"
          + f"Cpref ref 0 {C_PAR}\n")
    level = f"{V_STEP * 0.6321205588:.10g}"
    rm = [meas(f"t_{n}", f".meas tran t_{n} when v({node})={level} rise=1", "s")
          for n, node in (("pair", "out"), ("ref", "ref"))]
    caps = [{"name": f"res_typ-{c}", "sections": sections("res_typ", c)}
            for c in ("cap_bcs", "cap_typ", "cap_wcs")]
    tran = {"kind": "tran", "args": "0.02n 200n 0 0.02n"}
    body = request("rc.spice", caps, TEMPS, tran, rm)
    body["corners"]["params"] = over["corners"]["params"]
    write("rc", rc, body)

    # mismatch: two pairs, two lone resistors of each type, and a mm=0 control
    mm = "* #3 local mismatch; same seed per sample at every temperature\n" + inc + DUMMY
    mnames = []
    for n, x in (("pair_a", "rtc_pair"), ("pair_b", "rtc_pair"),
                 ("pair_off", "rtc_pair mm=0")):
        mnames.append(n)
        mm += source(n) + f"X{n} h_{n} 0 0 {x}\n"
    for kind in ("rppd", "rhigh"):
        for s in ("a", "b"):
            n = f"{kind}_{s}"
            mnames.append(n)
            mm += source(n) + f"X{n} h_{n} 0 0 {kind} w=1u l=20u\n"
    mc = {"n": 300, "seed": 1, "vary": "mismatch", "seed_scope": "shared"}
    typ_mm = [{"name": "res_typ_mismatch", "sections": sections("res_typ_mismatch")}]
    write("mc", mm, request("mc.spice", typ_mm, [-40, 25, 125], OP,
                            currents(mnames), monte_carlo=mc))
    write("mcoff", mm, request("mcoff.spice", typ, [25], OP, currents(mnames),
                               monte_carlo={**mc, "n": 20}))


def main() -> None:
    singles()
    sizing = HERE / "sizing.json"
    if sizing.exists():
        pair_runs(json.loads(sizing.read_text()))


if __name__ == "__main__":
    main()
