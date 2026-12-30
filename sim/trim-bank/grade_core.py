#!/usr/bin/env python3
"""Replay the integrated-core grades from a record's portable measurements."""

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import analyze
import core_campaign as core
from collect_core import EDGES, probe_names


def checked_rows(record, stage):
    rows = core.read_stage(record, stage)
    wanted = {
        name: hashlib.sha256(deck.encode()).hexdigest()
        for name, deck in core.stage_points(stage, record)
    }
    seen = set()
    for row in rows:
        name, pair = row["id"], row["pair_code"]
        identity = (name, pair)
        if identity in seen or wanted.get(name) != row["deck_sha256"]:
            raise ValueError(f"{stage}: duplicate, unknown or changed deck {identity}")
        seen.add(identity)
        for k in EDGES + probe_names(stage):
            row[k] = float(row[k])
            if not math.isfinite(row[k]):
                raise ValueError(f"{stage}: non-finite {name}/{k}")
        for edge in ("rise", "fall"):
            if not 0 < row[edge + "10"] < row[edge + "20"] < row[edge + "30"]:
                raise ValueError(f"{stage}: invalid crossings at {name}")
    codes = ["127", "128"] if stage in core.PAIRED_STAGES else [""]
    if seen != {(name, code) for name in wanted for code in codes}:
        raise ValueError(f"{stage}: incomplete measurements")
    return rows


def endpoint_grade(rows):
    fs = core.frequencies(rows)
    brackets = [
        corner for corner, ends in fs.items() if ends[0] > analyze.F_TARGET > ends[core.CODES - 1]
    ]
    extremes = {}
    for code in (0, core.CODES - 1):
        slowest = min(fs, key=lambda corner: fs[corner][code])
        fastest = max(fs, key=lambda corner: fs[corner][code])
        extremes[code] = {
            label: {"corner": list(corner), "mhz": fs[corner][code] / 1e6}
            for label, corner in (("slowest", slowest), ("fastest", fastest))
        }
    return {
        "corners": len(fs),
        "bracketed": len(brackets),
        "unbracketed": [list(c) for c in fs if c not in brackets],
        "extremes": extremes,
    }


def step_grade(fs):
    steps = [(fs[n] - fs[n + 1]) / fs[n] for n in range(core.CODES - 1)]
    largest = max(range(len(steps)), key=steps.__getitem__)
    smallest = min(range(len(steps)), key=steps.__getitem__)
    return {
        "pass": all(0 < step <= analyze.STEP_LIMIT for step in steps),
        "codes": len(fs),
        "pairs": len(steps),
        "endpoints_mhz": [fs[0] / 1e6, fs[core.CODES - 1] / 1e6],
        "min_pct": 100 * steps[smallest],
        "min_pair": [smallest, smallest + 1],
        "max_pct": 100 * steps[largest],
        "max_pair": [largest, largest + 1],
        "reversals": sum(s < 0 for s in steps),
        "zero": steps.count(0),
        "over_limit": sum(abs(s) > analyze.STEP_LIMIT for s in steps),
    }


def supply_grades(cal, rows):
    by_id = {r["id"]: core.frequency(r) / 1e6 for r in rows}
    out = []
    for selection in cal:
        corner, code = selection["corner"], selection["code"]
        result = {"corner": corner, "code": code}
        for mode in ("real", "ideal"):
            fs = [by_id[f"{core.key(corner, code)}-{v:.2f}-{mode}"] for v in core.SUPPLIES]
            errors = [100 * (f / fs[1] - 1) for f in fs]
            result[mode] = {"mhz": fs, "error_pct": errors, "span_pp": errors[-1] - errors[0]}
        result["repeat_1p20v_diff_pct"] = 100 * (result["real"]["mhz"][1] / selection["f_mhz"] - 1)
        result["delta_span_pp"] = result["real"]["span_pp"] - result["ideal"]["span_pp"]
        out.append(result)
    return out


def mismatch_grades(rows, cap_probe="i_cp"):
    by_seed = defaultdict(dict)
    for row in rows:
        by_seed[row["id"]][int(row["pair_code"])] = row
    tol = analyze.MC_PROBE_TOLERANCE
    result = {}
    for mode in ("control", "mismatch"):
        probes = defaultdict(list)
        steps, worst = [], 0.0
        for name, pair in by_seed.items():
            if not name.startswith(mode + "-"):
                continue
            before, after = pair[127], pair[128]
            if before["stdout_sha256"] != after["stdout_sha256"]:
                raise ValueError(f"{name}: sides come from different logs")
            for row, states in ((before, (0, 1.2)), (after, (1.2, 0))):
                if not all(
                    math.isclose(row[key], value, abs_tol=1e-8, rel_tol=0)
                    for key, value in zip(("tc7", "tf14"), states)
                ):
                    raise ValueError(f"{name}: segment controls disagree with the code")
            for k in ("i_rp", cap_probe, "i_sw"):
                a, b = before[k], after[k]
                expected_sign = 1 if k == "c_model" else -1
                if min(expected_sign * a, expected_sign * b) <= 0:
                    raise ValueError(f"{name}: unexpected replica sign at {k}")
                spread = abs(a - b) / max(abs(a), abs(b))
                if spread > tol:
                    raise ValueError(f"{name}: pairing failed at {k}")
                worst = max(worst, spread)
                probes[k].append(a)
            f1, f2 = core.frequency(before), core.frequency(after)
            steps.append((f1 - f2) / f1)
        if mode == "mismatch":
            triples = list(zip(probes["i_rp"], probes[cap_probe], probes["i_sw"]))
            for i, triple in enumerate(triples):
                if any(
                    all(math.isclose(a, b, rel_tol=tol) for a, b in zip(triple, other))
                    for other in triples[:i]
                ):
                    raise ValueError("two mismatch samples have the same replica readings")
        for k, values in probes.items():
            spread = (max(values) - min(values)) / max(map(abs, values))
            if (mode == "control" and spread > tol) or (mode == "mismatch" and spread <= tol):
                raise ValueError(f"{mode}: unexpected across-seed variation at {k}")
        result[mode] = {
            "samples": len(steps),
            "max_within_pair_relative_probe_spread": worst,
            "step_pct": analyze.stats([100 * s for s in steps]),
            "reversals": sum(s < 0 for s in steps),
            "zero": steps.count(0),
            "over_limit": sum(abs(s) > analyze.STEP_LIMIT for s in steps),
            "r_kohm": analyze.stats([-1.2 / i / 1000 for i in probes["i_rp"]]),
            "c_ff": analyze.stats(
                [v * (1e15 if cap_probe == "c_model" else -1e9) for v in probes[cap_probe]]
            ),
            "switch_kohm": analyze.stats([-0.1 / i / 1000 for i in probes["i_sw"]]),
        }
    return result


def grade(record):
    stages = ["sizing", "range", "loads", "sweep", "refined", "expanded", "cal"]
    if (record / "topup.csv").exists():
        stages.append("topup")
    stages += ["supply", *core.PAIRED_STAGES]
    measured = {stage: checked_rows(record, stage) for stage in stages}
    sweeps = {stage: core.frequencies(measured[stage]) for stage in ("sweep", "refined", "expanded")}
    endpoints = core.frequencies(measured["range"])
    sweeps_by_corner = {}
    for corner in core.reference_corners(endpoints):
        default, refined, expanded = (sweeps[stage][corner] for stage in sweeps)
        sweeps_by_corner["-".join(corner)] = {
            "default": step_grade(default),
            "refined": step_grade(refined),
            "solver_max_freq_diff_pct": max(abs(100 * (refined[n] / f - 1)) for n, f in default.items()),
            "expanded_max_freq_diff_pct": max(
                abs(100 * (f / default[n] - 1)) for n, f in expanded.items()
            ),
        }
    all_rows = [r for stage in stages if stage != "standin_mismatch" for r in measured[stage]]
    half_drift = max(
        abs((r[e + "30"] - r[e + "20"]) / (r[e + "20"] - r[e + "10"]) - 1)
        for r in all_rows
        for e in ("rise", "fall")
    )
    edge_error = max(abs(core.frequency(r) * (r["fall30"] - r["fall10"]) / 20 - 1) for r in all_rows)
    cal = core.calibration(record)
    return {
        "nominal_step_pass": all(
            grades[solver]["pass"]
            for grades in sweeps_by_corner.values()
            for solver in ("default", "refined")
        ),
        "endpoints": {stage: endpoint_grade(measured[stage]) for stage in ("sizing", "range")},
        "load_check_mhz": {r["id"]: core.frequency(r) / 1e6 for r in measured["loads"]},
        "sweep": sweeps_by_corner,
        "max_half_window_period_diff_pct": 100 * half_drift,
        "max_edge_period_diff_pct": 100 * edge_error,
        "calibration": cal,
        "supply": supply_grades(cal, measured["supply"]),
        "paired_boundary": mismatch_grades(measured["mismatch"]),
        "standin_paired_boundary": mismatch_grades(measured["standin_mismatch"], cap_probe="c_model"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    result = grade(args.record)
    print(json.dumps(result, indent=2, allow_nan=False))
    if not result["nominal_step_pass"] or result["endpoints"]["range"]["unbracketed"]:
        raise SystemExit(1)
