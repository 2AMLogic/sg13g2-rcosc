#!/usr/bin/env python3
"""Capacitance of the trim bank at `vc` against code, by one AC point per code.

    PDK_ROOT=... python3 sim/trim-bank/ac_step.py WORKDIR

A small-signal probe (0.6 V bias on `vc`, 16 MHz) of the bank alone with the
bench's trim-node allowances, at every MOS corner against every capacitor
corner, over the fine steps and the segment boundaries of the 256-code range.
It is not the transient step verdict.

Writes WORKDIR/ac_step.json and prints, per corner, the fine step, the
boundary steps and the worst boundary-to-fine ratio.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from make_requests import BLOCK, CPAR_UNIT, HERE, NCOARSE, NFINE, unit_nodes

PDK = Path(os.environ["PDK_ROOT"]) / "ihp-sg13g2/libs.tech/ngspice"
work = Path(sys.argv[1])
work.mkdir(parents=True, exist_ok=True)
MOS = ("tt", "ff", "ss")
CAP = ("typ", "bcs", "wcs")
SEGMENTS = 256 // BLOCK
BOUNDARIES = [BLOCK * k for k in range(1, SEGMENTS)]
CODES = sorted({0, 1, 2, 254, 255}
               | {n for b in BOUNDARIES for n in (b - 1, b, b + 1)})


def deck(mos: str, cap: str) -> str:
    lines = ["* bank capacitance against code", ".param vdd_val=1.2",
             f".lib {PDK}/models/cornerMOSlv.lib mos_{mos}",
             f".lib {PDK}/models/cornerCAP.lib cap_{cap}",
             f".include {HERE.parents[1] / 'design/netlist/rcosc_trim.spice'}",
             "Vcode code 0 0"]
    lines += [f"Btc{k} tc{k} 0 V = {{floor(v(code)/{BLOCK}) > {k} ? vdd_val : 0}}"
              for k in range(NCOARSE)]
    lines += [f"Btf{j} tf{j} 0 V = {{v(code) - {BLOCK}*floor(v(code)/{BLOCK}) > {j} ? vdd_val : 0}}"
              for j in range(NFINE)]
    pins = [f"tc{k}" for k in range(NCOARSE)] + [f"tf{j}" for j in range(NFINE)]
    lines.append(f"Xt vc 0 {' '.join(pins)} rcosc_trim")
    lines += [f"Cpn_{n} xt.{n} 0 {CPAR_UNIT:.6g}" for n in unit_nodes()]
    lines += ["Vx vc 0 dc 0.6 ac 1", ".control"]
    lines += [f"pre_osdi {PDK}/osdi/{n}.osdi" for n in ("psp103", "psp103_nqs", "r3_cmc")]
    lines.append("foreach c " + " ".join(str(c) for c in CODES))
    lines += ["alter Vcode = $c", "ac lin 1 16meg 16meg",
              "let c = abs(imag(i(vx)))/(2*pi*16e6)", "echo CODE $c", "print c", "end", ".endc", ".end"]
    return "\n".join(lines) + "\n"


def measure(mos: str, cap: str) -> dict:
    path = work / f"ac_{mos}_{cap}.cir"
    path.write_text(deck(mos, cap))
    out = subprocess.run(["ngspice", "-b", path.name], cwd=work, capture_output=True,
                         text=True, timeout=900).stdout
    caps = {int(c): float(v) for c, v in re.findall(r"^CODE (\d+).*?^c = (\S+)", out, re.M | re.S)}
    missing = [c for c in CODES if c not in caps]
    if missing:
        raise SystemExit(f"ac_step: {mos}-{cap}: no capacitance for codes {missing}")
    return {c: caps[c] * 1e15 for c in CODES}


def grade(caps: dict) -> dict:
    step = lambda n: caps[n + 1] - caps[n]
    fine = [step(n) for n in sorted(caps) if n + 1 in caps and n % BLOCK != BLOCK - 1]
    boundary = {b: step(b - 1) for b in BOUNDARIES}
    fine_mean = sum(fine) / len(fine)
    return {"fine_steps_ff": {"n": len(fine), "mean": fine_mean, "min": min(fine), "max": max(fine)},
            "boundary_steps_ff": boundary,
            "boundary_over_fine": {b: s / fine_mean for b, s in boundary.items()},
            "worst_boundary_ratio": max(abs(s / fine_mean) for s in boundary.values()),
            "c_at_0_ff": caps[0], "c_at_255_ff": caps[255],
            "c_added_0_to_255_ff": caps[255] - caps[0]}


def main() -> None:
    result = {"codes": CODES, "corners": {}}
    for mos in MOS:
        for cap in CAP:
            caps = measure(mos, cap)
            g = grade(caps)
            result["corners"][f"{mos}-{cap}"] = {"c_ff": caps, **g}
            print(f"{mos}-{cap}: fine {g['fine_steps_ff']['mean']:.3f} fF "
                  f"({g['fine_steps_ff']['min']:.3f} to {g['fine_steps_ff']['max']:.3f}), "
                  f"boundary {min(g['boundary_steps_ff'].values()):.3f} to "
                  f"{max(g['boundary_steps_ff'].values()):.3f} fF, "
                  f"worst boundary/fine {g['worst_boundary_ratio']:.4f}, "
                  f"C(0) {g['c_at_0_ff']:.1f} fF, C(255) {g['c_at_255_ff']:.1f} fF")
    (work / "ac_step.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
