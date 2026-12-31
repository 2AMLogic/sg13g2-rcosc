#!/usr/bin/env python3
"""Grade the #49 span campaign from its crossing-time tables.

    python3 span_grade.py DIR      # DIR holds STAGE.csv; prints grades.json

Runs without the simulator. The span verdict (every ratio >= 1.73) and the C4
verdict (nearest code interior, residual within 0.5 %) are graded separately.
"""

import json
import sys
from pathlib import Path

import analyze
import core_campaign as core
import span_campaign as span

RATIO_MIN = 1.73
C4_LIMIT = 0.005
LAST = core.CODES - 1


def selection(fs):
    """The measured nearest code, accepted only with both neighbours measured
    around 16 MHz (or at an end code that misses 16 MHz from the inner side)."""
    best = min(fs, key=lambda n: (abs(fs[n] - analyze.F_TARGET), n))
    if best == 0 and 1 in fs and fs[0] <= analyze.F_TARGET:
        return best
    if best == LAST and LAST - 1 in fs and fs[LAST] >= analyze.F_TARGET:
        return best
    if (best - 1 in fs and best + 1 in fs
            and fs[best - 1] >= analyze.F_TARGET >= fs[best + 1]):
        return best
    raise ValueError(f"no measured neighbours around the nearest code {best}")


def grade_corner(ends, window):
    f0, f255 = ends[0], ends[LAST]
    row = {"f0_mhz": f0 / 1e6, "f255_mhz": f255 / 1e6,
           "diff_mhz": (f0 - f255) / 1e6, "ratio": f0 / f255}
    if window is not None:
        code = selection({**ends, **window})
        f = {**ends, **window}[code]
        residual = f / analyze.F_TARGET - 1
        row.update(code=code, f_mhz=f / 1e6, residual_pct=100 * residual,
                   to_low=code, to_high=LAST - code,
                   c4=bool(0 < code < LAST and abs(residual) <= C4_LIMIT))
    return row


def grade_stage(directory, stage, cal_stage):
    ends = span.read(directory, stage)
    windows = span.read(directory, cal_stage)
    if (directory / f"{cal_stage}top.csv").exists():
        for key, fs in span.read(directory, f"{cal_stage}top").items():
            windows[key].update(fs)
    configs, corners = span.GRIDS[stage]
    result = {}
    for config in configs:
        rows = {"-".join(c): grade_corner(ends[config.tag, c], windows.get((config.tag, c)))
                for c in corners}
        ratios = {name: row["ratio"] for name, row in rows.items()}
        low, high = min(ratios, key=ratios.get), max(ratios, key=ratios.get)
        summary = {
            "corners": len(rows),
            "ratio_min": ratios[low], "ratio_min_corner": low,
            "ratio_max": ratios[high], "ratio_max_corner": high,
            "below_1p73": sum(r < RATIO_MIN for r in ratios.values()),
            "span_pass": all(r >= RATIO_MIN for r in ratios.values()),
        }
        for end in ("f0_mhz", "f255_mhz"):
            values = {name: row[end] for name, row in rows.items()}
            for pick in (min, max):
                name = pick(values, key=values.get)
                summary[f"{end}_{pick.__name__}"] = [values[name], name]
        selected = [row for row in rows.values() if "code" in row]
        if selected:
            summary.update(
                selections=len(selected),
                code_min=min(r["code"] for r in selected),
                code_max=max(r["code"] for r in selected),
                max_abs_residual_pct=max(abs(r["residual_pct"]) for r in selected),
                c4_fail=sum(not r["c4"] for r in selected),
                c4_pass=len(selected) == len(rows) and all(r["c4"] for r in selected))
        result[config.tag] = {"config": config._asdict(), "summary": summary, "corners": rows}
    return result


def grade_sweep(directory):
    fs = span.read(directory, "sweep")
    expanded = span.read(directory, "expanded")
    ends = span.read(directory, "range")
    result = {}
    worst = 0.0
    for corner in span.REFS:
        curve = fs[span.CANDIDATE.tag, corner]
        if sorted(curve) != list(range(core.CODES)):
            raise ValueError("incomplete sweep")
        steps = [(curve[n] - curve[n + 1]) / curve[n] for n in range(LAST)]
        nearest = min(curve, key=lambda n: (abs(curve[n] - analyze.F_TARGET), n))
        result["-".join(corner)] = {
            "step_min_pct": 100 * min(steps), "step_max_pct": 100 * max(steps),
            "strictly_decreasing": min(steps) > 0, "nearest_code": nearest,
            "f_mhz": curve[nearest] / 1e6,
            "f0_vs_range_pct": 100 * (curve[0] / ends[span.CANDIDATE.tag, corner][0] - 1)}
        for code, f in expanded[span.CANDIDATE.tag, corner].items():
            worst = max(worst, abs(f / curve[code] - 1))
    return {"corners": result, "max_expanded_difference_pct": 100 * worst}


def grade(directory):
    result = {stage: grade_stage(directory, stage, cal)
              for cal, stage in span.CAL.items()}
    result["sweep"] = grade_sweep(directory)
    return result


if __name__ == "__main__":
    print(json.dumps(grade(Path(sys.argv[1])), indent=1))
