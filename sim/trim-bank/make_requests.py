#!/usr/bin/env python3
"""Write the decks and `klt sim` requests of the #5 trim-bank runs (record 0005).

    python3 sim/trim-bank/make_requests.py            # decks and round-1 requests
    python3 sim/trim-bank/make_requests.py cal WORK   # calibration windows (after the sweep)
    python3 sim/trim-bank/make_requests.py hold WORK  # supply and Monte Carlo runs at the
                                                     # calibrated codes (after `cal`)

WORK is the run directory `analyze.py` writes its intermediates to, so that a
request can only be built from the calibration of the run it belongs to.

The bench is an ideal-comparator RC relaxation oscillator (record 0005): the
#5 trim bank with real switches, the #4 core's timing resistor as an estimate,
an estimated driver resistance, comparators with a fixed delay, and parasitic
allowances on the timing node and on every trim node. The thermometer lines
are driven from the binary `code` parameter; no decoder is simulated.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "design"))

# the bank's topology: block size, control pins and units
from gen_schematics import BLOCK, COARSE_PINS, CONTROL_PINS, FINE_PINS, NCOARSE, NFINE, UNIT, trim_units

CODES = 256
F_TARGET = 16e6

# estimated timing resistor: the #4 core's rppd 0.5 x 78 um (PR #11, 9b5c80b)
R_TIM = ("0.5u", "78u")
# fixed timing capacitance: a MIM the same width as the #4 core's 1.0 pF, shorter;
# sized so that 16 MHz falls near the middle of the 256 codes once the bank's
# 511 units (about 318 fF switched off at code 0, record 0005) load the node
CFIX_L = 6.55e-6        # metres, at w = 30 um: about 300 fF
CFIX_W = 30e-6
# driver on-resistance: #4's push-pull estimate, 0.5 % of R_tim
R_DRV = 200.0
# comparator delay per crossing: inside #4's measured 1.3 to 4.6 ns
T_DEL = 2.5e-9
R_DEL = 2.5e-9 / 0.6931 / 1e-12
# parasitic allowances (record 0005): timing node 50 fF (the #6 decks' value),
# 10 % of a unit on every trim node
CPAR_VC = 50e-15
CPAR_UNIT = 0.27e-15

PDK_FILES = "libs.tech/ngspice"
BANK = "../../design/netlist/rcosc_trim.spice"
MOS = ("tt", "ff", "ss", "fs", "sf")
PASSIVE = ("typ", "bcs", "wcs")
# (mos, resistor, capacitor) reference corners of the full sweeps; the grader
# (analyze.py) imports them, so it waits for exactly what is generated here
TYP, FAST, SLOW = ("tt", "typ", "typ"), ("ff", "bcs", "bcs"), ("ss", "wcs", "wcs")
REF_CORNERS = (TYP, FAST, SLOW)
# the codes the old whole-integer decoder got wrong
ULP_CODES = (3, 6, 7)

# a crossing at 2/3 VDD; the .meas cards take a literal level, so one deck per supply
LEVEL = {1.08: 0.72, 1.2: 0.8, 1.32: 0.88}
RISE_A, RISE_B = 10, 30   # 20 periods
TSTOP = 3.2e-6


def thermometer(code_expr: str = "code", high_expr: str = "v(vdd)") -> str:
    """Drive the thermometer lines from a code parameter or node voltage.

    Half-integer thresholds tolerate small errors on either side of an integer.
    For example, ngspice-47's `alterparam code=3` previously closed fine unit 3
    early because the parameter arrived slightly above 3 (record 20261229-192200-8cdba93).
    """
    blocks = f"floor(({code_expr}+0.5)/{BLOCK})"
    remainder = f"{code_expr} - {BLOCK}*{blocks}"
    lines = []
    for k, pin in enumerate(COARSE_PINS):
        lines.append(f"B{pin} {pin} 0 V = {{{blocks} > {k} ? {high_expr} : 0}}")
    for j, pin in enumerate(FINE_PINS):
        lines.append(f"B{pin} {pin} 0 V = {{{remainder} > {j}+0.5 ? {high_expr} : 0}}")
    return "\n".join(lines)


def bank_instance(subckt: str = "rcosc_trim") -> str:
    """The bank instance `Xt`, its control pins in subcircuit port order."""
    return f"Xt vc 0 {' '.join(CONTROL_PINS)} {subckt}"


def unit_parasitics() -> list[str]:
    """One parasitic allowance card on every trim node inside `Xt`."""
    return [f"Cpn_{node} xt.{node} 0 {CPAR_UNIT:.6g}" for _, _, node, _ in trim_units()]


def allowances() -> str:
    return "\n".join([f"Cpar vc 0 {CPAR_VC:.6g}", *unit_parasitics()])


def probes(cap_source: str = "Icp 0 cp PWL(0 0 10n 0 10.01n 10n 200n 10n)") -> str:
    """Mismatch probes: a replica resistor, unit capacitor and switch."""
    return f"""* mismatch probes (Monte Carlo decks only)
Vrp vrp 0 {{vdd_val}}
XRP vrp 0 0 rppd w={R_TIM[0]} l={R_TIM[1]} m=1 b=0
{cap_source}
XCP cp 0 cap_cmim w={UNIT} l={UNIT} m=1
Vsp sp 0 0.1
Vgp gp 0 {{vdd_val}}
XMP sp gp 0 0 sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1"""


def deck(vdd: float, ideal: bool = False, mc: bool = False, refined: bool = False, *,
         code_expr: str = "code", bank_cards: str | None = None) -> str:
    bank = "ideal_trim.spice" if ideal else BANK
    subckt = "rcosc_trim_ideal" if ideal else "rcosc_trim"
    mc_save = " v(vrp) v(cp) v(sp) i(vrp) i(vsp)" if mc else ""
    solver = (".option reltol=1e-5 abstol=1e-13 vntol=1e-9 chgtol=1e-16"
              if refined else ".option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15")
    body = f"""* #5 trim bank bench: ideal comparators with a fixed delay, estimated resistor
.param vdd_val={vdd}
.param code=128
.param tdel={T_DEL:.6g}
.param rdrv={R_DRV:.6g}
.param rdel='{R_DEL:.6g}'
.param rlat=200
.option cshunt=1e-17
{solver}
{bank_cards or f".include {bank}"}
Vdd vdd 0 {{vdd_val}}
{thermometer(code_expr)}
{bank_instance(subckt)}
* fixed timing capacitance and the parasitic allowances
XCF vc 0 cap_cmim w={CFIX_W:.6g} l={CFIX_L:.6g} m=1
{allowances()}
* timing resistor and driver resistance (both estimates)
Bdrv drv 0 V = {{v(q)}}
Rdrv drv dr {{rdrv}}
XRT dr vc 0 rppd w={R_TIM[0]} l={R_TIM[1]} m=1 b=0
* comparators: ideal, 20 mV softness, thresholds at 1/3 and 2/3 VDD
Bch xh 0 V = {{v(vdd)/2*(1+tanh((v(vc)-2*v(vdd)/3)/20m))}}
Bcl xl 0 V = {{v(vdd)/2*(1-tanh((v(vc)-v(vdd)/3)/20m))}}
* the fixed delay: an RC whose 50 % crossing is tdel after the comparator step
Rh xh xhd {{rdel}}
Ch xhd 0 1p
Rl xl xld {{rdel}}
Cl xld 0 1p
* SR latch: two cross-coupled NOR gates, each a 200 ps pole (a hard behavioural
* latch has no dynamics and drives ngspice to a tiny timestep)
Bq 0 q I = {{(v(vdd)/2*(1-tanh((v(xhd)+v(qb)-v(vdd)/2)/2m)) - v(q))/rlat}}
Cq q 0 1p
Bqb 0 qb I = {{(v(vdd)/2*(1-tanh((v(xld)+v(q)-v(vdd)/2)/2m)) - v(qb))/rlat}}
Cqb qb 0 1p
{probes() if mc else ''}
.save v(vc) v(q) v(qb) v(xhd) v(xld) v(dr){mc_save}
"""
    return body


def ideal_bank() -> str:
    """The bank with every switch ideal: conductance 1 S when its line is high."""
    real = (HERE / BANK).read_text().splitlines()
    out = []
    for line in real:
        if line.startswith("** sch_path"):
            line = "** sch_path: design/rcosc_trim.sch (switches made ideal by make_requests.py)"
        if line.startswith(".subckt"):
            line = line.replace("rcosc_trim", "rcosc_trim_ideal", 1)
        if line.startswith("XMN"):
            name, drain, gate, *_ = line.split()
            out.append(f"B{name[1:]} {drain} 0 I = {{v({drain})*(v({gate}) > {{vdd_val/2}} ? 1 : 1n)}}")
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def sections(mos: str, res: str, cap: str, mismatch: bool = False) -> list:
    s = "_mismatch" if mismatch else ""
    return [f"mos_{mos}{s}",
            {"lib": f"{PDK_FILES}/models/cornerRES.lib", "section": f"res_{res}{s}"},
            {"lib": f"{PDK_FILES}/models/cornerCAP.lib", "section": f"cap_{cap}{s}"}]


def request(netlist: str, points: list[dict], step: float, measurements: list[dict],
            monte_carlo=None) -> dict:
    """One request over `corners.units`: each point names its corner, supply and code."""
    base = {
        "osdi_preload": [f"$PDK_ROOT/ihp-sg13g2/{PDK_FILES}/osdi/{n}.osdi"
                         for n in ("psp103", "psp103_nqs", "r3_cmc")],
        "ngspice_init": ["set num_threads=1", "set measureprec=10"],
        "save_mode": "netlist", "keep_artifacts": True,
        # 209 to 254 s per unit at the default step on the dispatch worker (record
        # 0005); the refined deck runs 2 to 3 times longer
        "timeout_s": 900 if step >= 0.1e-9 else 2400,
    }
    req = {
        "netlist": netlist,
        "engine": "ngspice",
        "models": {"pdk": "ihp-sg13g2", "lib": f"{PDK_FILES}/models/cornerMOSlv.lib"},
        "corners": {"units": points},
        "analysis": {"kind": "tran", "args": f"{step} {TSTOP:.6g} 0 {step}"},
        "measurements": measurements,
        "options": base,
    }
    if monte_carlo:
        req["monte_carlo"] = monte_carlo
    return req


def meas_cards(vdd: float, mc: bool = False) -> list[dict]:
    level, lo = LEVEL[vdd], LEVEL[vdd] / 2
    cards = [("th_a", f".meas tran th_a WHEN v(vc)={level} RISE={RISE_A}", "s"),
             ("th_b", f".meas tran th_b WHEN v(vc)={level} RISE={RISE_B}", "s"),
             ("tl_a", f".meas tran tl_a WHEN v(vc)={lo} RISE={RISE_A}", "s"),
             ("tl_b", f".meas tran tl_b WHEN v(vc)={lo} RISE={RISE_B}", "s"),
             ("vc_min", ".meas tran vc_min MIN v(vc) from=2u to=4u", "V"),
             ("vc_max", ".meas tran vc_max MAX v(vc) from=2u to=4u", "V")]
    if mc:
        cards += [("i_rp", ".meas tran i_rp FIND i(vrp) AT=5n", "A"),
                  ("v_c1", ".meas tran v_c1 FIND v(cp) AT=20n", "V"),
                  ("v_c2", ".meas tran v_c2 FIND v(cp) AT=120n", "V"),
                  ("i_sw", ".meas tran i_sw FIND i(vsp) AT=5n", "A")]
    return [{"name": n, "spice": s, "unit": u} for n, s, u in cards]


def unit(mos: str, res: str, cap: str, code: int, vdd: float, mismatch: bool = False) -> dict:
    return {"process": {"name": f"{mos}-{res}-{cap}", "sections": sections(mos, res, cap, mismatch)},
            "temperature_c": 25, "params": {"code": code, "vdd_val": vdd}}


def write(name: str, body) -> None:
    (HERE / f"{name}.request.json").write_text(json.dumps(body, indent=1) + "\n")


def main() -> None:
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    (HERE / "bench.spice").write_text(deck(1.2))
    (HERE / "bench_refined.spice").write_text(deck(1.2, refined=True))
    (HERE / "bench_mc.spice").write_text(deck(1.2, mc=True))
    (HERE / "ideal_trim.spice").write_text(ideal_bank())
    if what in ("all", "round1"):
        points = [unit(*c, code, 1.2) for c in REF_CORNERS for code in range(CODES)]
        write("sweep", request("bench.spice", points, 0.1e-9, meas_cards(1.2)))
        # the solver verdict is over every adjacent pair, so the tighter run is too
        write("sweep_refined", request("bench_refined.spice", points, 0.05e-9, meas_cards(1.2)))
    if what == "ulp_fix":
        # the units the old decoder got wrong, for a default sweep that was
        # submitted before the fix (analyze.py `load_sweep`)
        points = [unit(*c, code, 1.2) for c in REF_CORNERS for code in ULP_CODES]
        write("sweep_ulp_fix", request("bench.spice", points, 0.1e-9, meas_cards(1.2)))
    if what == "cal":
        cal = json.loads((Path(sys.argv[2]) / "cal_predictions.json").read_text())
        points = [unit(*p["corner"], code, 1.2) for p in cal for code in p["codes"]]
        write("cal", request("bench.spice", points, 0.1e-9, meas_cards(1.2)))
    if what == "hold":
        work = Path(sys.argv[2])
        cal = json.loads((work / "calibration.json").read_text())
        (HERE / "bench_ideal.spice").write_text(deck(1.2, ideal=True))  # vdd_val is per unit
        for vdd in LEVEL:
            (HERE / f"bench_{vdd:.2f}v.spice").write_text(deck(vdd))
            points = [unit(*row["corner"], row["code"], vdd) for row in cal]
            for tag, netlist in (("real", f"bench_{vdd:.2f}v.spice"), ("ideal", "bench_ideal.spice")):
                write(f"supply_{tag}_{vdd:.2f}v",
                      request(netlist, points, 0.1e-9, meas_cards(vdd)))
        mc = json.loads((work / "mc_codes.json").read_text())
        for tag, mm in (("mismatch", True), ("control", False)):
            for code in mc:
                write(f"mc_{tag}_{code}",
                      request("bench_mc.spice", [unit(*TYP, code, 1.2, mm)],
                              0.1e-9, meas_cards(1.2, mc=True),
                              monte_carlo={"n": 30, "seed": 20251229, "vary": "mismatch",
                                           "seed_scope": "shared"}))


if __name__ == "__main__":
    main()
