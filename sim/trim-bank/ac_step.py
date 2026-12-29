#!/usr/bin/env python3
"""Capacitance of the trim bank at `vc` against code, by one AC point per code.

    PDK_ROOT=... python3 sim/trim-bank/ac_step.py WORKDIR

A small-signal probe (tt, cap_typ, 25 degC, 0.6 V bias on `vc`, 16 MHz) with the
bench's trim-node allowances. It is not the transient step verdict.
"""

import math
import os
import re
import subprocess
import sys
from pathlib import Path

from make_requests import BLOCK, CPAR_UNIT, HERE, NCOARSE, NFINE

PDK = Path(os.environ["PDK_ROOT"]) / "ihp-sg13g2/libs.tech/ngspice"
work = Path(sys.argv[1])
work.mkdir(parents=True, exist_ok=True)
caps = {}
for code in (0, 1, 15, 16, 17):
    lines = ["* bank capacitance", f".lib {PDK}/models/cornerMOSlv.lib mos_tt",
             f".lib {PDK}/models/cornerCAP.lib cap_typ",
             f".include {HERE.parents[1] / 'design/netlist/rcosc_trim.spice'}"]
    lines += [f"Vtc{k} tc{k} 0 {1.2 if code // BLOCK > k else 0}" for k in range(NCOARSE)]
    lines += [f"Vtf{j} tf{j} 0 {1.2 if code % BLOCK > j else 0}" for j in range(NFINE)]
    pins = [f"tc{k}" for k in range(NCOARSE)] + [f"tf{j}" for j in range(NFINE)]
    lines.append(f"Xt vc 0 {' '.join(pins)} rcosc_trim")
    lines += [f"Cpn{k} xt.nc{k} 0 {BLOCK * CPAR_UNIT:.6g}" for k in range(NCOARSE)]
    lines += [f"Cpnf{j} xt.nf{j} 0 {CPAR_UNIT:.6g}" for j in range(NFINE)]
    lines += ["Vx vc 0 dc 0.6 ac 1", ".control"]
    lines += [f"pre_osdi {PDK}/osdi/{n}.osdi" for n in ("psp103", "psp103_nqs", "r3_cmc")]
    lines += ["ac lin 1 16meg 16meg", "let c=abs(imag(i(vx)))/(2*pi*16e6)", "print c",
              ".endc", ".end"]
    deck = work / f"ac{code}.cir"
    deck.write_text("\n".join(lines) + "\n")
    out = subprocess.run(["ngspice", "-b", deck.name], cwd=work, capture_output=True,
                         text=True, timeout=120).stdout
    caps[code] = float(re.search(r"^c = (\S+)", out, re.M).group(1))
    print(f"code {code:3d}  C = {caps[code] * 1e15:.3f} fF")
for n in (0, 15, 16):
    print(f"step {n} -> {n + 1}: {(caps[n + 1] - caps[n]) * 1e15:.3f} fF")
assert math.isfinite(sum(caps.values()))
