#!/usr/bin/env python3
"""Rerun the points that ngspice aborted, under other solver settings.

    python3 sim/enable-startup/make_retries.py REPORT_DIR [REPORT_DIR ...]

Each REPORT_DIR holds the `<grid>.report.json` files of one solver setting.
Writes `retry/<grid>-<setting>.spice` and `.request.json`, each limited to the
points that have no completed run in any REPORT_DIR. The circuit, stimuli and
measurements are those of `make_requests.py`; only the solver line differs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import make_requests as rq

HERE = Path(__file__).resolve().parent
GRIDS = ("start", "ramp", "noinj")

# in the order analyze.py prefers them; s0 is the first fleet run (cshunt only)
SOLVERS = {
    "s1": rq.GRID_SOLVER,
    "s0": "",
    "s2": ".option trtol=1 itl4=100",
    "s3": ".option method=gear abstol=1e-11 vntol=1e-5 chgtol=1e-15",
    "s4": ".option xmu=0.48 itl4=100",
    "s5": ".option reltol=1e-4",
}


def key(corner: dict) -> tuple:
    return (corner["process"], corner["temperature_c"], corner["params"]["vdd_val"])


def main(report_dirs: list[Path]) -> None:
    out = HERE / "retry"
    out.mkdir(exist_ok=True)
    for grid in GRIDS:
        request = json.loads((HERE / f"{grid}.request.json").read_text())
        points = [(p["name"], t, v)
                  for p in request["corners"]["process"]
                  for t in request["corners"]["temperature_c"]
                  for v in request["corners"]["params"]["vdd_val"]]
        done = set()
        for folder in report_dirs:
            report = json.loads((folder / f"{grid}.report.json").read_text())
            done |= {key(c) for c in report["corners"] if c["status"] == "pass"}
        missing = [p for p in points if p not in done]
        print(f"{grid}: {len(missing)} of {len(points)} points still missing")
        if not missing:
            continue
        deck = (HERE / f"{grid}.spice").read_text()
        assert deck.count(rq.GRID_SOLVER) == 1
        deck = deck.replace("../../design", "../../../design")
        deck = deck.replace(".include noinj_bias.spice",
                            ".include ../noinj_bias.spice")
        request["exclude"] = [
            {"process": p, "temperature_c": t, "params": {"vdd_val": v}}
            for p, t, v in points if (p, t, v) in done]
        for name in ("s2", "s3", "s4", "s5"):
            (out / f"{grid}-{name}.spice").write_text(
                deck.replace(rq.GRID_SOLVER, SOLVERS[name]))
            request["netlist"] = f"{grid}-{name}.spice"
            (out / f"{grid}-{name}.request.json").write_text(
                json.dumps(request, indent=2) + "\n")


if __name__ == "__main__":
    main([Path(a) for a in sys.argv[1:]])
