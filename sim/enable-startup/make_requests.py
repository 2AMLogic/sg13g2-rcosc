#!/usr/bin/env python3
"""Write the decks and `klt sim` requests of the #6 runs (decision record 0006).

    python3 sim/enable-startup/make_requests.py

`start`, `ramp` and `noinj` (negative control) are 45-point grids; `standby_hot` and `standby_typ`
are one point each. State nodes and their disabled levels are listed here and
read back by analyze.py.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# node -> disabled level (1 = VDD, 0 = ground), by block
STATE = {
    "bias": {"enb": 1, "eni": 0, "pbias": 1, "nbias": 0, "xb.rs": 0,
             "xb.st": 0, "xb.st_p": 1},
    "core timing": {"vc": 0, "xc.vtop": 0, "xc.vh": 0, "xc.vl": 0},
    "comparators": {"xc.tail_h": 0, "xc.a_h": 1, "xc.o_h": 1, "xc.x_h": 1,
                    "xc.tail_l": 0, "xc.a_l": 0, "xc.o_l": 0, "xc.x_l": 1},
    "latch and driver": {"xc.lob": 0, "xc.lo": 1, "xc.rst": 0, "xc.q": 1,
                         "xc.qb": 0, "xc.db": 1, "xc.d": 0, "clk": 0},
    "divider": {"xd.clkb": 1, "xd.clkp": 0, "xd.m1": 1, "xd.m2": 0,
                "xd.mfb": 1, "xd.s1": 1, "xd.q": 0, "xd.qb": 1,
                "xd.qb_fb": 1, "xd.y": 1, "out": 0},
}
NODES = [n for block in STATE.values() for n in block]

T_EN = 100e-9          # start of the first EN rising edge
EDGE = 1e-9
T_FIRST_DISABLE = 2.1e-6
SPACING = 1.52e-6
PHASE_STEP = 16e-9
T_LOW = 20e-9
T_AFTER = 1.5e-6
SHORT = [T_FIRST_DISABLE + k * (SPACING + PHASE_STEP) for k in range(4)]
T_END_START = SHORT[-1] + T_LOW + T_AFTER
RAMP = 10e-6
T_END_RAMP = 13e-6
STANDBY_OFF = 1.101e-6  # end of the disable edge in the standby runs
WINDOW = 100e-6
WINDOWS = 9

PDK_FILES = "libs.tech/ngspice"
OSDI_NAMES = ("psp103.osdi", "psp103_nqs.osdi", "r3_cmc.osdi")
BLOCKS = "../../design/netlist"


def pwl(points) -> str:
    return "PWL(" + " ".join(f"{t:.6g} {v}" for t, v in points) + ")"


# the 45-point transients abort in part of the grid without these
GRID_SOLVER = ".option abstol=1e-11 vntol=1e-5 chgtol=1e-15"


def deck(title, vdd, en, extra="", bias=f"{BLOCKS}/rcosc_bias.spice") -> str:
    includes = "\n".join([f".include {bias}"] + [
        f".include {BLOCKS}/{b}.spice"
        for b in ("rcosc_standin_core", "rcosc_div2")])
    return f"""* {title}
.param vdd_val=1.2
* 0.01 fF per node: without it ngspice aborts ("timestep too small") on an edge
.option cshunt=1e-17
{includes}
Vdd vdd 0 {vdd}
Ven en 0 {en}
Xb vdd 0 en eni enb pbias nbias rcosc_bias
Xc vdd 0 eni enb pbias nbias vc clk rcosc_standin_core
* parasitic allowance on the timing node, 50 fF, until #4 extracts it
Cpar vc 0 50f
Xd vdd 0 eni enb clk out rcosc_div2
Cload out 0 20f
{extra}"""


def request(netlist, processes, temps, supplies, analysis, measurements, options):
    cap = [{"lib": f"{PDK_FILES}/models/cornerRES.lib", "section": "res_typ"},
           {"lib": f"{PDK_FILES}/models/cornerCAP.lib", "section": "cap_typ"}]
    base = {
        "osdi_preload": [f"$PDK_ROOT/ihp-sg13g2/{PDK_FILES}/osdi/{name}" for name in OSDI_NAMES],
        "ngspice_init": ["set num_threads=1", "set measureprec=10"],
        "keep_artifacts": True,
        "timeout_s": 390,
    }
    return {
        "netlist": netlist,
        "engine": "ngspice",
        "models": {"pdk": "ihp-sg13g2",
                   "lib": f"{PDK_FILES}/models/cornerMOSlv.lib"},
        "corners": {
            "process": [{"name": f"{p}-typ-typ", "sections": [f"mos_{p}", *cap]}
                        for p in processes],
            "temperature_c": temps,
            "params": {"vdd_val": supplies},
        },
        "analysis": {"kind": "tran", "args": analysis},
        "measurements": measurements,
        "options": {**base, **options},
    }


def grid_points(request) -> list[tuple]:
    """(process, temperature, supply) of every point of a request, in order."""
    grid = request["corners"]
    return [(p["name"], t, v)
            for p in grid["process"]
            for t in grid["temperature_c"]
            for v in grid["params"]["vdd_val"]]


def exclude_records(points) -> list[dict]:
    """Points of grid_points() as the entries of a request's `exclude` list."""
    return [{"process": p, "temperature_c": t, "params": {"vdd_val": v}}
            for p, t, v in points]


def meas(name, card, unit):
    return {"name": name, "spice": card, "unit": unit}


# record 0006 standby: nine back-to-back windows, the first 100 us after disable
STANDBY_ANALYSIS = f"1n {STANDBY_OFF + (WINDOWS + 1) * WINDOW:.7g} 0 0.5u"


def standby_windows() -> list[dict]:
    windows = []
    for k in range(WINDOWS):
        a = STANDBY_OFF + (k + 1) * WINDOW
        span = f"from={a:.6g} to={a + WINDOW:.6g}"
        windows.append(meas(f"idd_w{k}", f".meas tran idd_w{k} avg i(vdd) {span}", "A"))
        windows.append(meas(f"vout_w{k}", f".meas tran vout_w{k} max v(out) {span}", "V"))
    return windows


def main() -> None:
    save = ".save i(vdd) v(vdd) v(en) " + " ".join(f"v({n})" for n in NODES)
    en_points = [(0, 0), (T_EN, 0), (T_EN + EDGE, "{vdd_val}")]
    for t in SHORT:
        en_points += [(t, "{vdd_val}"), (t + EDGE, 0),
                      (t + T_LOW, 0), (t + T_LOW + EDGE, "{vdd_val}")]
    start = deck("#6 startup after the long and four short disables",
                 "{vdd_val}", pwl(en_points), f"{GRID_SOLVER}\n{save}")
    ramp = deck("#6 supply ramp with EN tied to VDD",
                pwl([(0, 0), (RAMP, "{vdd_val}")]),
                pwl([(0, 0), (RAMP, "{vdd_val}")]),
                f"{GRID_SOLVER}\n.save v(vdd) v(en) v(out) v(pbias) v(nbias)")
    # negative control: the same ramp with the startup injector taken out
    bias = (HERE / BLOCKS / "rcosc_bias.spice").read_text().splitlines(True)
    kept = [line for line in bias if not line.startswith("XMNINJ ")]
    assert len(kept) == len(bias) - 1, "startup injector XMNINJ not found"
    (HERE / "noinj_bias.spice").write_text("".join(kept))
    noinj = deck("#6 negative control: ramp without the startup injector",
                 pwl([(0, 0), (RAMP, "{vdd_val}")]),
                 pwl([(0, 0), (RAMP, "{vdd_val}")]),
                 f"{GRID_SOLVER}\n.save v(vdd) v(en) v(out) v(pbias) v(nbias)",
                 bias="noinj_bias.spice")
    (HERE / "noinj.spice").write_text(noinj)
    standby = deck("#6 standby supply current", "{vdd_val}",
                   pwl([(0, 0), (T_EN, 0), (T_EN + EDGE, "{vdd_val}"),
                        (STANDBY_OFF - EDGE, "{vdd_val}"), (STANDBY_OFF, 0)]),
                   # the coarse step of a 1 ms run aborts on the EN edge without these
                   ".option method=gear reltol=5e-3")
    (HERE / "start.spice").write_text(start)
    (HERE / "ramp.spice").write_text(ramp)
    (HERE / "standby.spice").write_text(standby)

    grid = (["tt", "ff", "ss", "fs", "sf"], [-40, 27, 125], [1.08, 1.2, 1.32])
    wave = {"waveforms": True, "save_mode": "netlist"}
    idd = [meas("idd_run", f".meas tran idd_run avg i(vdd) from=1u to=2u", "A")]
    write("start", request("start.spice", *grid,
                           f"0.25n {T_END_START:.6g} 0 0.25n", idd, wave))
    write("ramp", request("ramp.spice", *grid,
                          f"0.25n {T_END_RAMP:.6g} 0 0.25n",
                          [meas("nbias_end", ".meas tran nbias_end find v(nbias) at=12.9u", "V")],
                          wave))
    write("noinj", request("noinj.spice", *grid,
                           f"0.25n {T_END_RAMP:.6g} 0 0.25n",
                           [meas("nbias_end", ".meas tran nbias_end find v(nbias) at=12.9u", "V")],
                           wave))
    windows = standby_windows()
    tight = {"ngspice_options": {"gmin": 1e-15, "abstol": 1e-15},
             "keep_artifacts": True, "timeout_s": 600}
    for name, p, t, v in (("standby_hot", "ff", 125, 1.32),
                          ("standby_typ", "tt", 27, 1.2)):
        write(name, request("standby.spice", [p], [t], [v],
                            STANDBY_ANALYSIS, windows, tight))


def write(name, body) -> None:
    (HERE / f"{name}.request.json").write_text(json.dumps(body, indent=2) + "\n")


if __name__ == "__main__":
    main()
