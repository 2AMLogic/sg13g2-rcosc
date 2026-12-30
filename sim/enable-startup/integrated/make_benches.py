#!/usr/bin/env python3
"""Generate record 0006 measurements for the integrated oscillator."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import make_requests as rq

NETLIST = "../../../design/netlist/rcosc_enabled.spice"
GRID = (["tt", "ff", "ss", "fs", "sf"], [-40, 27, 125], [1.08, 1.2, 1.32])
# Every electrical node of the schematic, including the two NAND stack nodes.
STATE = {
    "enable and bias": {"xosc.eni": 0, "xosc.enb": 1, "xosc.pbias": 1, "xosc.nbias": 0,
                        "xosc.xb.rs": 0, "xosc.xb.st": 0, "xosc.xb.st_p": 1},
    "ladder": {"xosc.vbot": 1, "xosc.vl": 1, "xosc.vh": 1},
    "MIM plates": {"xosc.xxcdh.1": 1, "xosc.xxcdl.1": 1, "xosc.xxct.1": 0},
    "comparators": {"xosc.xch.tn": 1, "xosc.xch.oa": 1, "xosc.xch.ob": 1, "xosc.oh": 0,
                    "xosc.xcl.tp": 0, "xosc.xcl.ob": 0, "xosc.ol": 1},
    "latch and drive": {"xosc.q": 0, "xosc.qb": 1, "xosc.n1": 0, "xosc.n2": 0,
                        "xosc.d1": 1, "xosc.drv": 0, "cap": 0, "xosc.o1": 1, "out": 0},
}
VDD = "{vdd_val}"
# Measure each phase offset from the preceding re-enable. An absolute-time
# offset k*16 ns would give identical intervals after deterministic reset.
SHORT = [rq.T_FIRST_DISABLE]
for phase in range(1, 4):
    SHORT.append(SHORT[-1] + rq.SPACING + phase * rq.PHASE_STEP)
END_START = SHORT[-1] + rq.T_LOW + rq.EDGE / 2 + rq.T_AFTER


def deck(name, supply, enable, extra):
    return f"""* Integrated #4/#6 oscillator: {name}, schematic
.param vdd_val=1.2
.option cshunt=1e-17
.include {NETLIST}
Vdd vdd 0 {supply}
Ven en 0 {enable}
Xosc vdd 0 en out cap rcosc_enabled
Cpar cap 0 17.37f
Cload out 0 20f
{extra}
"""


def write(name, request):
    request["backend"] = "batch" if name in ("start", "ramp") else "local"
    if request["backend"] == "batch":
        request["batch"] = {"max_units_per_job": 5, "max_concurrent_jobs": 3,
                            "capacity_wait_s": 600}
    (HERE / f"{name}.request.json").write_text(json.dumps(request, indent=2) + "\n")


def main():
    nodes = [node for block in STATE.values() for node in block]
    save = ".save i(vdd) v(vdd) v(en) " + " ".join(f"v({n})" for n in nodes)
    points = [(0, 0), (rq.T_EN, 0), (rq.T_EN + rq.EDGE, VDD)]
    for t in SHORT:
        points.extend([(t, VDD), (t + rq.EDGE, 0), (t + rq.T_LOW, 0),
                       (t + rq.T_LOW + rq.EDGE, VDD)])
    solver = ".option method=gear " + rq.GRID_SOLVER.removeprefix(".option ")
    (HERE / "start.spice").write_text(deck("five enables", VDD, rq.pwl(points),
                                           f"{solver}\n{save}"))
    supply = rq.pwl([(0, 0), (rq.RAMP, VDD)])
    (HERE / "ramp.spice").write_text(deck("supply ramp", supply, supply,
        f"{solver}\n.save v(vdd) v(en) v(out) v(xosc.pbias) v(xosc.nbias)"))
    for name, stop, measurement in (
            ("start", END_START, rq.meas("idd_run",
                ".meas tran idd_run avg i(vdd) from=1u to=2u", "A")),
            ("ramp", rq.T_END_RAMP, rq.meas("nbias_end",
                ".meas tran nbias_end find v(xosc.nbias) at=12.9u", "V"))):
        write(name, rq.request(f"{name}.spice", *GRID, f"0.1n {stop:.7g} 0 0.1n",
                               [measurement], {"waveforms": True, "save_mode": "netlist",
                                               "timeout_s": 600}))

    enable = rq.pwl(points[:3] + [(rq.STANDBY_OFF - rq.EDGE, VDD), (rq.STANDBY_OFF, 0)])
    (HERE / "standby.spice").write_text(deck("standby", VDD, enable,
                                             ".option method=gear reltol=1e-3 trtol=1 chgtol=1e-17 itl4=100"))
    for name in ("standby_hot", "standby_typ"):
        # Identical corners, current windows, tight leakage tolerances and end time.
        write(name, json.loads((HERE.parent / f"{name}.request.json").read_text()))


if __name__ == "__main__":
    main()
