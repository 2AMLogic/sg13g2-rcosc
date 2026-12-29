#!/usr/bin/env python3
"""Size the series pair at the typical corner and write `sizing.json`.

    PDK_ROOT=... python3 size.py

One local ngspice run (one corner, a temperature sweep) of each resistor at two
lengths. R is linear in drawn length at a fixed width, so those two give every
length; the split between rppd and rhigh is then searched arithmetically. The
chosen pair is checked by its own simulations afterwards (`pair`, `joint`).
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET_OHM = 39.8e3  # at 25 C, typical: the timing resistor of the #4 draft
SHAPE = {"rppd": {"w_um": 1, "count": 6}, "rhigh": {"w_um": 2, "count": 1}}
FIT_L_UM = {"rppd": (20, 80), "rhigh": (2, 8)}
GRID_UM = 0.01
BIAS = 0.6


def sweep() -> dict:
    """{(kind, l): {temperature: ohms}} at res_typ, -40..125 C in 1 C steps."""
    pdk = Path(os.environ["PDK_ROOT"]) / "ihp-sg13g2/libs.tech/ngspice"
    keys = [(k, l) for k, ls in FIT_L_UM.items() for l in ls]
    deck = "* #3 sizing sweep\n" + f".lib {pdk}/models/cornerRES.lib res_typ\n"
    for i, (kind, l) in enumerate(keys):
        deck += (f"V{i} h{i} 0 {BIAS}\nX{i} h{i} 0 0 {kind} "
                 f"w={SHAPE[kind]['w_um']}u l={l}u\n")
    cols = " ".join(f"i(v{i})" for i in range(len(keys)))
    with tempfile.TemporaryDirectory() as tmp:
        deck += (f".control\npre_osdi {pdk}/osdi/r3_cmc.osdi\nset numdgt=10\n"
                 f"dc temp -40 125 1\nwrdata {tmp}/out.dat {cols}\n.endc\n.end\n")
        Path(tmp, "d.spice").write_text(deck)
        subprocess.run(["ngspice", "-b", "d.spice"], cwd=tmp, check=True,
                       capture_output=True)
        rows = [list(map(float, line.split()))
                for line in Path(tmp, "out.dat").read_text().splitlines()]
    assert len(rows) == 166, len(rows)
    # wrdata writes an (x, y) column pair per vector
    return {key: {round(r[0]): BIAS / -r[2 * i + 1] for r in rows}
            for i, key in enumerate(keys)}


def main() -> None:
    data = sweep()
    fit = {}
    for kind, (la, lb) in FIT_L_UM.items():
        ra, rb = data[kind, la], data[kind, lb]
        fit[kind] = {t: ((rb[t] - ra[t]) / (lb - la),
                         ra[t] - la * (rb[t] - ra[t]) / (lb - la)) for t in ra}

    def seg(kind, l, t):
        a, b = fit[kind][t]
        return SHAPE[kind]["count"] * (a * l + b)

    def evaluate(lh, lp):
        r25 = seg("rppd", lp, 25) + seg("rhigh", lh, 25)
        d = [(seg("rppd", lp, t) + seg("rhigh", lh, t)) / r25 - 1
             for t in fit["rppd"]]
        return max(map(abs, d)), min(d), max(d), r25

    best = None
    a, b = fit["rppd"][25]
    for step in range(96, 2001):  # rhigh length 0.96 um (model default) .. 20 um
        lh = round(step * GRID_UM, 2)
        want = (TARGET_OHM - seg("rhigh", lh, 25)) / SHAPE["rppd"]["count"]
        lp = round(round((want - b) / a / GRID_UM) * GRID_UM, 2)
        score = evaluate(lh, lp)
        if best is None or score[0] < best[0][0]:
            best = (score, lh, lp)
    (worst, low, high, r25), lh, lp = best
    out = {"target_ohm_25c": TARGET_OHM,
           "rppd": {**SHAPE["rppd"], "l_um": lp},
           "rhigh": {**SHAPE["rhigh"], "l_um": lh},
           "predicted": {"r25_ohm": r25, "drift_min": low, "drift_max": high,
                         "rhigh_fraction_25c": seg("rhigh", lh, 25) / r25}}
    (HERE / "sizing.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
