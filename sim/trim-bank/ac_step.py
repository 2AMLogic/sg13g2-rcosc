#!/usr/bin/env python3
"""Capacitance of the trim bank at `vc` against code, by one AC point per code.

    python3 sim/trim-bank/ac_step.py decks WORKDIR
    klt sim WORKDIR/request.json --backend batch --wait-for-capacity 600 -o WORKDIR/out
    python3 sim/trim-bank/ac_step.py grade WORKDIR

A small-signal probe (0.6 V bias on `vc`, 16 MHz, 25 degC) of the bank alone
with the bench's trim-node allowances, at every MOS corner against every
capacitor corner. It covers every segment boundary of the 256-code range with
the fine step on each side of it. It is not the transient step verdict.

`decks` writes one deck per corner and a `klt sim` deck-list request (15
corners are a grid: they run on the fleet). `grade` reads each unit's log under
WORKDIR/out, writes WORKDIR/ac_step.json and prints, per corner, the fine step,
the boundary steps and the worst deviation of a boundary step from the fine step.
"""

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from make_requests import BLOCK, CPAR_UNIT, HERE, MOS, NCOARSE, NFINE, PASSIVE, unit_nodes

TEMP_C = 25
SEGMENTS = 256 // BLOCK
BOUNDARIES = [BLOCK * k for k in range(1, SEGMENTS)]
# b-2 to b+1: the boundary step (b-1 to b) and the fine step on each side of it
CODES = sorted({0, 1, 2, 254, 255}
               | {n for b in BOUNDARIES for n in (b - 2, b - 1, b, b + 1)})


def deck(mos: str, cap: str) -> str:
    """Model paths are `$PDK_ROOT/...`: the executing host expands them."""
    pdk = "$PDK_ROOT/ihp-sg13g2/libs.tech/ngspice"
    lines = ["* bank capacitance against code", ".param vdd_val=1.2", f".temp {TEMP_C}",
             f".lib {pdk}/models/cornerMOSlv.lib mos_{mos}",
             f".lib {pdk}/models/cornerCAP.lib cap_{cap}",
             ".include rcosc_trim.spice",
             "Vcode code 0 0"]
    lines += [f"Btc{k} tc{k} 0 V = {{floor(v(code)/{BLOCK}) > {k} ? vdd_val : 0}}"
              for k in range(NCOARSE)]
    lines += [f"Btf{j} tf{j} 0 V = {{v(code) - {BLOCK}*floor(v(code)/{BLOCK}) > {j} ? vdd_val : 0}}"
              for j in range(NFINE)]
    pins = [f"tc{k}" for k in range(NCOARSE)] + [f"tf{j}" for j in range(NFINE)]
    lines.append(f"Xt vc 0 {' '.join(pins)} rcosc_trim")
    lines += [f"Cpn_{n} xt.{n} 0 {CPAR_UNIT:.6g}" for n in unit_nodes()]
    lines += ["Vx vc 0 dc 0.6 ac 1", ".control"]
    lines += [f"pre_osdi {pdk}/osdi/{n}.osdi" for n in ("psp103", "psp103_nqs", "r3_cmc")]
    lines.append("set numdgt=12")
    lines.append("foreach c " + " ".join(str(c) for c in CODES))
    lines += ["alter Vcode = $c", "ac lin 1 16meg 16meg",
              "let c = abs(imag(i(vx)))/(2*pi*16e6)", "echo CODE $c", "print c", "end", ".endc", ".end"]
    return "\n".join(lines) + "\n"


def parse(log: str) -> dict:
    """Capacitance in fF by code from one deck's ngspice log."""
    caps = {int(c): float(v) * 1e15
            for c, v in re.findall(r"^CODE (\d+).*?^c = (\S+)", log, re.M | re.S)}
    missing = [c for c in CODES if c not in caps]
    if missing:
        raise SystemExit(f"ac_step: no capacitance for codes {missing}")
    return {c: caps[c] for c in CODES}


def grade(caps: dict) -> dict:
    step = lambda n: caps[n + 1] - caps[n]
    fine = [step(n) for n in sorted(caps) if n + 1 in caps and n % BLOCK != BLOCK - 1]
    boundary = {b: step(b - 1) for b in BOUNDARIES}
    fine_mean = sum(fine) / len(fine)
    ratio = {b: s / fine_mean for b, s in boundary.items()}
    # furthest from unity in either direction: a short or reversed step counts
    worst = max(ratio, key=lambda b: abs(ratio[b] - 1))
    return {"fine_steps_ff": {"n": len(fine), "mean": fine_mean, "min": min(fine), "max": max(fine)},
            "boundary_steps_ff": boundary,
            "boundary_over_fine": ratio,
            "worst_boundary": {"code": worst, "ratio": ratio[worst],
                               "deviation": ratio[worst] - 1},
            "c_at_0_ff": caps[0], "c_at_255_ff": caps[255],
            "c_added_0_to_255_ff": caps[255] - caps[0]}


def write_decks(work: Path) -> None:
    shutil.copyfile(HERE.parents[1] / "design/netlist/rcosc_trim.spice", work / "rcosc_trim.spice")
    units = []
    for mos in MOS:
        for cap in PASSIVE:
            (work / f"ac_{mos}_{cap}.spice").write_text(deck(mos, cap))
            units.append({"id": f"{mos}-{cap}", "deck": f"ac_{mos}_{cap}.spice",
                          "inputs": ["rcosc_trim.spice"], "timeout_s": 220})
    request = {"backend": "batch", "models": {"pdk": "ihp-sg13g2"}, "decks": units,
               "options": {"max_workers": 8}}
    (work / "request.json").write_text(json.dumps(request, indent=1) + "\n")


def grade_logs(work: Path) -> None:
    result = {"temperature_c": TEMP_C, "codes": CODES, "corners": {}}
    for mos in MOS:
        for cap in PASSIVE:
            log = work / "out" / f"{mos}-{cap}" / "stdout.bin"
            caps = parse(log.read_text(errors="replace"))
            g = grade(caps)
            result["corners"][f"{mos}-{cap}"] = {"c_ff": caps, **g}
            w = g["worst_boundary"]
            print(f"{mos}-{cap}: fine {g['fine_steps_ff']['mean']:.4f} fF "
                  f"({g['fine_steps_ff']['min']:.4f} to {g['fine_steps_ff']['max']:.4f}), "
                  f"boundary {min(g['boundary_steps_ff'].values()):.4f} to "
                  f"{max(g['boundary_steps_ff'].values()):.4f} fF, "
                  f"worst boundary/fine {w['ratio']:.9f} at code {w['code']} "
                  f"({w['deviation']:+.3g}), "
                  f"C(0) {g['c_at_0_ff']:.4f} fF, C(255) {g['c_at_255_ff']:.4f} fF")
    (work / "ac_step.json").write_text(json.dumps(result, indent=1) + "\n")


def main() -> None:
    mode, work = sys.argv[1], Path(sys.argv[2])
    if mode == "decks":
        work.mkdir(parents=True, exist_ok=True)
        write_decks(work)
    elif mode == "grade":
        grade_logs(work)
    else:
        raise SystemExit(f"ac_step: unknown mode {mode}")


if __name__ == "__main__":
    main()
