#!/usr/bin/env python3
"""Grade the finer-step reruns into an existing record directory.

    python3 sim/enable-startup/grade_finestep.py WORKDIR records/<id>

WORKDIR holds `{trap,gear}.report.json` of the `finestep/start-*` requests.
Writes `finestep.json` and appends a table to `record.md`. Same rules as
analyze.py; the per-point table above it is not changed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import analyze as an
import make_finestep


def main(work: Path, record: Path) -> None:
    out = record / "finestep.json"
    if out.exists():
        sys.exit(f"{out} exists; records are append-only")
    rows, jobs = [], {}
    for name in make_finestep.VARIANTS:
        report = json.loads((work / f"{name}.report.json").read_text())
        jobs[name] = an.job_ids(report["environment"])
        for c in report["corners"]:
            row = {"variant": name, "point": an.point_key(c), "status": c["status"]}
            if c["status"] == "pass":
                wave = an.Wave(Path(c["artifacts"]["waveform"]))
                row.update(an.grade_start(wave, c["params"]["vdd_val"]))
            rows.append(row)
    expected = len(make_finestep.VARIANTS) * len(make_finestep.POINTS)
    lines = [
        "", "## Finer-step rerun of the three points with runt pulses", "",
        "`trap` is setting s1 with a 0.05 ns maximum step; `gear` is setting s3 "
        "with 0.1 ns. The graded runs above allow 0.25 ns. Jobs: "
        + ", ".join(f"{k} `{' '.join(v)}`" for k, v in jobs.items()) + ".", "",
        an.duty_summary((r["duty"] for r in rows if "duty" in r), expected), "",
        "| Run | MOS | T | VDD | startup (ns) | worst short (ns) | min pulse / T "
        "| short-pulse segments passing | duty min (%) | duty max (%) |",
        "|---" * 10 + "|",
    ]
    for r in rows:
        mos, temp, vdd = r["point"]
        head = f"| {r['variant']} | {mos} | {temp} | {vdd} "
        if "long" not in r:
            lines.append(head + "| not completed | | | | incomplete | — |")
            continue
        every = [r["long"], *r["short"]]
        worst = (f"{max(x['startup_ns'] for x in r['short']):.1f}"
                 if all(x["starts"] for x in r["short"]) else "NON-START")
        lines.append(
            head + f"| {r['long'].get('startup_ns', float('nan')):.1f} | {worst} "
            f"| {min(x.get('min_pulse_frac', 0) for x in every):.3f} "
            f"| {sum(x.get('pulse_pass', False) for x in every)} of {len(every)} "
            f"| {an.duty_cells(r['duty'])} |")
    markdown = "\n".join(lines) + "\n"
    data = json.dumps({"jobs": jobs, "rows": rows}, indent=1) + "\n"
    with out.open("x") as handle:
        handle.write(data)
    with (record / "record.md").open("a") as handle:
        handle.write(markdown)
    print(markdown, end="")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
