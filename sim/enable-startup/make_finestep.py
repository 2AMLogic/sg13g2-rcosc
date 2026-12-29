#!/usr/bin/env python3
"""Rerun the three points with runt pulses at a finer maximum timestep.

    python3 sim/enable-startup/make_finestep.py

Writes `finestep/start-{trap,gear}.*`: the `start` deck under setting s1 with a
0.05 ns step, and under Gear integration with a 0.1 ns step (the graded runs
allow 0.25 ns).
"""

from __future__ import annotations

import json
from pathlib import Path

import make_requests as rq
import make_retries

HERE = Path(__file__).resolve().parent
POINTS = (("ff-typ-typ", 27, 1.2), ("ff-typ-typ", 27, 1.32),
          ("sf-typ-typ", -40, 1.32))
VARIANTS = {"trap": (rq.GRID_SOLVER, "0.05n"),
            "gear": (make_retries.SOLVERS["s3"], "0.1n")}


def main() -> None:
    out = HERE / "finestep"
    out.mkdir(exist_ok=True)
    base = json.loads((HERE / "start.request.json").read_text())
    deck = (HERE / "start.spice").read_text().replace("../../design", "../../../design")
    for name, (solver, step) in VARIANTS.items():
        request = json.loads(json.dumps(base))
        grid = request["corners"]
        request["exclude"] = [
            {"process": p["name"], "temperature_c": t, "params": {"vdd_val": v}}
            for p in grid["process"] for t in grid["temperature_c"]
            for v in grid["params"]["vdd_val"] if (p["name"], t, v) not in POINTS]
        request["analysis"]["args"] = f"{step} {rq.T_END_START:.6g} 0 {step}"
        request["options"]["timeout_s"] = 1100
        request["netlist"] = f"start-{name}.spice"
        (out / f"start-{name}.spice").write_text(deck.replace(rq.GRID_SOLVER, solver))
        (out / f"start-{name}.request.json").write_text(
            json.dumps(request, indent=2) + "\n")


if __name__ == "__main__":
    main()
