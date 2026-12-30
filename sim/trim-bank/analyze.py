#!/usr/bin/env python3
"""Grade the #5 trim-bank runs and write `records/<id>/` (record 0005).

    python3 sim/trim-bank/analyze.py sweep WORK     # grade the code sweeps, write the
                                                    # calibration windows (cal_predictions.json)
    python3 sim/trim-bank/analyze.py cal WORK       # calibrated code per corner (calibration.json)
                                                    # and the Monte Carlo codes (mc_codes.json)
    python3 sim/trim-bank/analyze.py final WORK     # supply error, mismatch, the record

WORK is one run's directory. It holds the `klt sim` outdirs/reports (the hold
runs under `WORK/hold`) and every intermediate, so one run cannot label
another's measurements.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from make_requests import FAST, REF_CORNERS, SLOW, TYP, ULP_CODES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
F_TARGET = 16e6
PERIODS = 20           # between RISE=10 and RISE=30
STEP_LIMIT = 0.005
CODES = 256
MC_SAMPLES = 30
MC_TAGS = ("mismatch", "control")
MC_PROBES = ("i_rp", "v_c1", "v_c2", "i_sw")
# Leave room for solver noise across codes while requiring far closer agreement
# than the variation of the replicas between draws.
MC_PROBE_TOLERANCE = 1e-7
HOLD_VDDS = (1.08, 1.2, 1.32)
SWITCH_MODES = ("real", "ideal")
# `bench.spice` and `bench_refined.spice` as submitted before the half-integer
# decoder: they close one unit too many at these codes (record
# 20261229-192200-8cdba93).
ULP_DECKS = ("1f9873b976d034b70c2154e28d739b6e6c44cb949bdc61c9e8d8aa97aca90769",
             "de72b169144361aa0b9a60a894a4f976f0f14831ebaf1298e802335596d7740f")
NEEDED = ("th_a", "th_b", "tl_a", "tl_b", "vc_min", "vc_max")
MOS = ("tt", "ff", "ss", "fs", "sf")
PASSIVE = ("typ", "bcs", "wcs")
R_SHEET = {"typ": 260.0, "bcs": 234.0, "wcs": 286.0}
C_SCALE = {"typ": 1.0, "bcs": 0.9, "wcs": 1.1}


def report_path(work: Path, name: str) -> Path:
    """A batch-set member writes `<name>/report.json`; `--report-out` a flat file."""
    member = work / name / "report.json"
    return member if member.exists() else work / f"{name}.report.json"


def load(work: Path, name: str) -> dict:
    return json.loads(report_path(work, name).read_text())


def rows(report: dict) -> list[dict]:
    """One row per unit: corner, code, supply, measurements."""
    out = []
    for c in report["corners"]:
        proc = c.get("process", "")
        params = c.get("params", {})
        meas = {m["name"]: m.get("value") for m in c.get("measurements", [])}
        mc = c.get("monte_carlo") or {}
        out.append({"corner": tuple(proc.split("-")) if "-" in proc else (proc, "typ", "typ"),
                    "code": int(params["code"]), "vdd": float(params.get("vdd_val", 1.2)),
                    "status": c.get("status"), "m": meas,
                    "mc": mc.get("sample_index"), "monte_carlo": mc})
    return out


def freq(r: dict) -> float:
    """Frequency from the 2/3 VDD crossings, with the 1/3 VDD crossings as a check."""
    a, b = r["m"]["th_a"], r["m"]["th_b"]
    return PERIODS / (b - a)


def freq_low(r: dict) -> float:
    return PERIODS / (r["m"]["tl_b"] - r["m"]["tl_a"])


def usable(r: dict) -> bool:
    """Passed, with every measurement present and the periods positive."""
    m = r["m"]
    return (r["status"] == "pass" and all(m.get(k) is not None for k in NEEDED)
            and m["th_b"] > m["th_a"] and m["tl_b"] > m["tl_a"])


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corner_name(c) -> str:
    return "-".join(c)


def sweep_units(report: dict, label: str, requested: dict) -> dict:
    """The report's rows by (corner, code), each a requested unit reported once."""
    units = {}
    for c in report["corners"]:
        params = c.get("params", {})
        key = (c.get("process"), params.get("code"))
        if requested.get(key) != (c.get("temperature_c"), params.get("vdd_val")):
            raise SystemExit(f"{label}: unit {key} at {c.get('temperature_c')} C, "
                             f"{params.get('vdd_val')} V is not a requested unit")
        if key in units:
            raise SystemExit(f"{label}: unit {key} is measured twice")
        units[key] = c
    return units


def load_sweep(work: Path, name: str, read_report=load) -> dict:
    """A sweep report with at most one measurement per requested unit.

    The report must come from this solver setting's deck: the committed one or
    its old-decoder predecessor. An old-deck report loses its units at
    `ULP_CODES`; `<name>_ulp_fix` (the same units on the committed deck, if it
    was run) supplies them. Units in neither stay missing.
    """
    request = json.loads((HERE / f"{name}.request.json").read_text())
    requested = {(u["process"]["name"], u["params"]["code"]):
                 (u["temperature_c"], u["params"]["vdd_val"]) for u in request["corners"]["units"]}
    fixed_deck = sha(HERE / request["netlist"])
    old_deck = ULP_DECKS[("sweep", "sweep_refined").index(name)]

    report = read_report(work, name)
    deck = report.get("environment", {}).get("netlist_sha256")
    if deck not in (fixed_deck, old_deck):
        raise SystemExit(f"{name}: report is from another deck ({deck})")
    units = sweep_units(report, name, requested)
    old = deck == old_deck
    if old:
        units = {k: c for k, c in units.items() if k[1] not in ULP_CODES}
    fix = f"{name}_ulp_fix"
    if (work / fix / "report.json").exists() or (work / f"{fix}.report.json").exists():
        extra = read_report(work, fix)
        if not old or extra.get("environment", {}).get("netlist_sha256") != fixed_deck:
            raise SystemExit(f"{fix} only replaces old-deck units, with {request['netlist']} ones")
        units.update(sweep_units(extra, fix,
                                 {k: v for k, v in requested.items() if k[1] in ULP_CODES}))
    return {**report, "corners": list(units.values())}


def grade_sweep(report: dict) -> dict:
    """Per corner: f(code), the steps, and the verdicts.

    A step is keyed by its lower code: `max_step_code` 99 means the pair (99, 100)."""
    by = {}
    for r in rows(report):
        codes = by.setdefault(corner_name(r["corner"]), {})
        if usable(r):
            codes[r["code"]] = r
    out = {}
    for corner, codes in by.items():
        fs = {n: freq(r) for n, r in codes.items()}
        steps = {n: (fs[n] - fs[n + 1]) / fs[n] for n in sorted(fs) if n + 1 in fs}
        complete = sorted(codes) == list(range(CODES))
        largest = max(steps, key=steps.get, default=None)
        smallest = min(steps, key=steps.get, default=None)
        out[corner] = {
            "f": fs, "steps": steps,
            "codes_simulated": sorted(codes),
            "complete": complete,
            "all_same_direction": complete and all(s > 0 for s in steps.values()),
            "max_step": steps.get(largest), "max_step_code": largest,
            "min_step": steps.get(smallest), "min_step_code": smallest,
            "zero_steps": [n for n, s in steps.items() if s == 0],
            "over_limit": [n for n, s in steps.items() if not (0 < s <= STEP_LIMIT)],
            "f_check_max_rel": max((abs(freq(r) - freq_low(r)) / freq(r) for r in codes.values()),
                                   default=None),
            "worst_vc": (min((r["m"]["vc_min"] for r in codes.values()), default=None),
                         max((r["m"]["vc_max"] for r in codes.values()), default=None)),
        }
    return out


def pct(x):
    return None if x is None else 100 * x


def summarise(main: dict, refined: dict) -> dict:
    summary = {}
    for corner, g in main.items():
        rg = refined.get(corner, {})
        fs, rfs, rsteps = g["f"], rg.get("f", {}), rg.get("steps", {})
        checks = [x for x in (g["f_check_max_rel"], rg.get("f_check_max_rel")) if x is not None]
        summary[corner] = {
            "complete": g["complete"] and rg.get("complete", False),
            "f_min_mhz": min(fs.values()) / 1e6 if fs else None,
            "f_max_mhz": max(fs.values()) / 1e6 if fs else None,
            "monotone": g["all_same_direction"] and rg.get("all_same_direction", False),
            "max_step_pct": pct(g["max_step"]), "min_step_pct": pct(g["min_step"]),
            "max_step_code": g["max_step_code"], "min_step_code": g["min_step_code"],
            "max_step_refined_pct": pct(rg.get("max_step")),
            "min_step_refined_pct": pct(rg.get("min_step")),
            "max_step_refined_code": rg.get("max_step_code"),
            "min_step_refined_code": rg.get("min_step_code"),
            "zero_steps": sorted(set(g["zero_steps"]) | set(rg.get("zero_steps", []))),
            "over_limit": sorted(set(g["over_limit"]) | set(rg.get("over_limit", []))),
            # relative to the step, so undefined (and listed above) where it is zero
            "step_max_abs_diff_pct_of_step": pct(max(
                (abs(s - rsteps[n]) / abs(s) for n, s in g["steps"].items() if s and n in rsteps),
                default=None)),
            "f_max_abs_diff_pct": pct(max(
                (abs(f - rfs[n]) / f for n, f in fs.items() if n in rfs), default=None)),
            "crossing_check_max_pct": pct(max(checks, default=None)),
        }
    return summary


def tables(main: dict, refined: dict) -> dict:
    """Every frequency and step, per corner and solver setting, in MHz and percent.

    As in `grade_sweep`, step `n` is the one between codes n and n + 1."""
    out = {}
    for setting, grades in (("default", main), ("refined", refined)):
        for corner, g in grades.items():
            out.setdefault(corner, {})[setting] = {
                "f_mhz": {str(n): f / 1e6 for n, f in sorted(g["f"].items())},
                "steps_pct": {str(n): 100 * s for n, s in sorted(g["steps"].items())},
                "units": len(g["f"]), "complete": g["complete"],
            }
    return out


def cmd_sweep(work: Path) -> None:
    # a rejected input must not leave an earlier run's results to be consumed
    for name in ("sweep_grades.json", "sweep_tables.json", "cal_predictions.json",
                 "calibration.json", "mc_codes.json"):
        (work / name).unlink(missing_ok=True)
    main = grade_sweep(load_sweep(work, "sweep"))
    refined = grade_sweep(load_sweep(work, "sweep_refined"))
    summary = summarise(main, refined)
    (work / "sweep_grades.json").write_text(json.dumps({"main": summary}, indent=1) + "\n")
    (work / "sweep_tables.json").write_text(json.dumps(tables(main, refined), indent=1) + "\n")
    for c, s in summary.items():
        print(c, json.dumps(s))
    bad = [c for c in map(corner_name, REF_CORNERS) if not main.get(c, {}).get("complete")]
    if bad:
        raise SystemExit(f"sweep incomplete at {bad}: no calibration windows written")
    # calibration windows: T(code, corner) = s (T_typ(code) - b) + b, b fitted from the
    # two extreme corners whose s is known from the libraries
    typ = main[corner_name(TYP)]["f"]
    b = []
    for corner, s in ((FAST, 0.81), (SLOW, 1.21)):
        other = main[corner_name(corner)]["f"]
        b += [(1 / other[n] - s / typ[n]) / (1 - s) for n in typ]
    b = sorted(b)[len(b) // 2]
    pred = []
    for mos in MOS:
        for res in PASSIVE:
            for cap in PASSIVE:
                s = R_SHEET[res] / 260.0 * C_SCALE[cap]
                t = {n: s * (1 / typ[n] - b) + b for n in typ}
                best = min(t, key=lambda n: abs(t[n] - 1 / F_TARGET))
                pred.append({"corner": [mos, res, cap], "code": best,
                             "codes": [n for n in range(max(0, best - 8), min(CODES, best + 9))]})
    (work / "cal_predictions.json").write_text(json.dumps(pred, indent=1) + "\n")
    print("fitted fixed delay b = %.4f ns" % (b * 1e9))
    for p in pred:
        print(corner_name(p["corner"]), p["code"])


def cmd_cal(work: Path) -> None:
    """The code per corner, accepted only with a measured bracket of the target."""
    by = {}
    for r in rows(load(work, "cal")):
        if usable(r) and r["vdd"] == 1.2:
            by.setdefault(corner_name(r["corner"]), {})[r["code"]] = r
    windows = {corner_name(p["corner"]): p["codes"]
               for p in json.loads((work / "cal_predictions.json").read_text())}
    for name in ("calibration.json", "mc_codes.json"):
        (work / name).unlink(missing_ok=True)
    cal, retry, unresolved = [], [], []
    for mos in MOS:
        for res in PASSIVE:
            for cap in PASSIVE:
                name = f"{mos}-{res}-{cap}"
                fs = {n: freq(r) for n, r in by.get(name, {}).items()}
                best = min(fs, key=lambda n: abs(fs[n] - F_TARGET)) if fs else None
                codes = windows[name]
                if not (best is not None and best - 1 in fs and best + 1 in fs
                        and fs[best - 1] >= F_TARGET >= fs[best + 1]):
                    unresolved.append(name)
                    codes = list(range(max(0, min(codes) - 8), min(CODES, max(codes) + 9)))
                    retry.append({"corner": [mos, res, cap], "codes": codes})
                    continue
                retry.append({"corner": [mos, res, cap], "codes": codes})
                cal.append({"corner": [mos, res, cap], "code": best,
                            "f_mhz": fs[best] / 1e6,
                            "residual_pct": 100 * (fs[best] - F_TARGET) / F_TARGET,
                            "residual_mhz": (fs[best] - F_TARGET) / 1e6,
                            "spare_low": best, "spare_high": CODES - 1 - best,
                            "window": [min(fs), max(fs)],
                            "f_lo_mhz": fs[min(fs)] / 1e6, "f_hi_mhz": fs[max(fs)] / 1e6,
                            "f_prev_mhz": fs[best - 1] / 1e6,
                            "f_next_mhz": fs[best + 1] / 1e6,
                            "step_pct_here": 100 * (fs[best - 1] - fs[best]) / fs[best - 1]})
    if unresolved:
        (work / "cal_predictions.json").write_text(json.dumps(retry, indent=1) + "\n")
        raise SystemExit(f"no measured bracket of the target at {unresolved}: windows widened in "
                         "cal_predictions.json; rerun `make_requests.py cal` and the cal job "
                         "(a corner still unresolved over codes 0 to 255 is out of range)")
    (work / "calibration.json").write_text(json.dumps(cal, indent=1) + "\n")
    for c in cal:
        print(corner_name(c["corner"]), c["code"], "%.4f MHz" % c["f_mhz"])
    nom = next(c for c in cal if c["corner"] == list(TYP))
    centre = 16 * max(1, (nom["code"] + 8) // 16)   # the segment boundary nearest the code
    codes = [centre - 2, centre - 1, centre, centre + 1]
    (work / "mc_codes.json").write_text(json.dumps(codes) + "\n")
    print("monte carlo codes:", *codes)


def held(report: dict, expected: dict, name: str) -> list[dict]:
    """The report's rows, only if they are exactly the usable units expected.

    `expected` maps (corner, supply) to the code held there."""
    got = rows(report)
    keys = [(corner_name(r["corner"]), r["vdd"]) for r in got]
    if sorted(set(keys)) != sorted(expected):
        raise SystemExit(f"{name}: corners/supplies differ from the calibration")
    for key, r in zip(keys, got):
        if r["code"] != expected[key]:
            raise SystemExit(f"{name}: {key} ran code {r['code']}, calibration holds {expected[key]}")
        if not usable(r):
            raise SystemExit(f"{name}: {key} failed or is missing a measurement")
    return got


def stats(xs):
    n = len(xs)
    mu = sum(xs) / n
    return {"n": n, "mean": mu, "stddev": (sum((x - mu) ** 2 for x in xs) / (n - 1)) ** 0.5,
            "min": min(xs), "max": max(xs)}


def load_mc_codes(inputs: Path) -> list[int]:
    codes = json.loads((inputs / "mc_codes.json").read_text())
    if (not isinstance(codes, list) or len(codes) != 4 or any(type(code) is not int for code in codes)
            or min(codes) < 0 or max(codes) >= CODES
            or sorted(codes) != list(range(min(codes), min(codes) + 4))):
        raise SystemExit("mc_codes.json: expected four consecutive trim codes")
    return sorted(codes)


def paired_probes(tag: str, sample: int, rows_by_code: dict) -> tuple[dict, float]:
    """Preserve the measurements supporting a shared draw and check their spread."""
    readings = {}
    for code, row in rows_by_code.items():
        measurements = row["m"]
        probes = {key: measurements.get(key) for key in MC_PROBES}
        for key, value in probes.items():
            if not isinstance(value, (int, float)) or not math.isfinite(value):
                raise SystemExit(f"mc_{tag}: sample {sample}, code {code}: missing or invalid {key}")
        if not probes["i_rp"] or not probes["i_sw"] or probes["v_c2"] <= probes["v_c1"]:
            raise SystemExit(f"mc_{tag}: sample {sample}, code {code}: invalid replica measurements")
        readings[code] = probes

    max_spread = 0.0
    for key in MC_PROBES:
        values = [probes[key] for probes in readings.values()]
        scale = max(abs(value) for value in values)
        spread = (max(values) - min(values)) / scale if scale else 0.0
        if spread > MC_PROBE_TOLERANCE:
            raise SystemExit(f"mc_{tag}: sample {sample}: {key} cross-code spread "
                             f"{spread:.3g} exceeds {MC_PROBE_TOLERANCE:g}")
        max_spread = max(max_spread, spread)
    return readings, max_spread


def shared_seeds(tag: str, sample: int, rows_by_code: dict) -> dict:
    """The klt engine, process and mismatch seeds for this sample across all codes."""
    seeds = {}
    for code, row in rows_by_code.items():
        mc = row["monte_carlo"]
        where = f"mc_{tag}: sample {sample}, code {code}"
        if "seed_scope" in mc and mc["seed_scope"] != "shared":
            raise SystemExit(f"{where}: expected shared seed_scope")
        for field in ("seed", "process_seed", "mismatch_seed"):
            value = mc.get(field)
            if type(value) is not int:
                raise SystemExit(f"{where}: missing or invalid {field}")
            if field in seeds and seeds[field] != value:
                raise SystemExit(f"{where}: conflicting {field} ({value} vs {seeds[field]})")
            seeds[field] = value
    return seeds


def check_distinct_draws(samples: list[dict], reference_code: int) -> None:
    """Each mismatch probe signature must identify just one reference draw."""
    reference = {s["sample"]: s["probes_by_code"][reference_code] for s in samples}
    for sample in samples:
        index = sample["sample"]
        for code, readings in sample["probes_by_code"].items():
            for other, probes in reference.items():
                if other != index and all(math.isclose(readings[key], probes[key], rel_tol=MC_PROBE_TOLERANCE)
                                          for key in MC_PROBES):
                    raise SystemExit(f"mc_mismatch: sample {index}, code {code}: probes indistinguishable "
                                     f"from sample {other} at code {reference_code}")
    for field in ("seed", "mismatch_seed"):
        if len({s["seeds"][field] for s in samples}) != len(samples):
            raise SystemExit(f"mc_mismatch: repeated {field} across sample indices")


def final_grades(inputs: Path, hold: Path, read_report=load) -> dict:
    cal = json.loads((inputs / "calibration.json").read_text())
    record = {"calibration": cal}
    # --- supply error, real against ideal switches ---
    supply = {}
    for tag in SWITCH_MODES:
        by = {}
        for vdd in HOLD_VDDS:
            name = f"supply_{tag}_{vdd:.2f}v"
            expected = {(corner_name(c["corner"]), vdd): c["code"] for c in cal}
            got = held(read_report(hold, name), expected, name)
            if len(got) != len(expected):
                raise SystemExit(f"{name}: duplicate units")
            for r in got:
                by.setdefault(corner_name(r["corner"]), {})[r["vdd"]] = freq(r)
        supply[tag] = by
    rows_out = []
    for c in cal:
        name = corner_name(c["corner"])
        real, ideal = supply["real"][name], supply["ideal"][name]
        err = {tag: {v: (f[v] / f[1.2] - 1) * 100 for v in (1.08, 1.32)}
               for tag, f in (("real", real), ("ideal", ideal))}
        span = {tag: err[tag][1.32] - err[tag][1.08] for tag in err}
        rows_out.append({"corner": c["corner"], "code": c["code"],
                         "f_real_mhz": {v: real[v] / 1e6 for v in real},
                         "f_ideal_mhz": {v: ideal[v] / 1e6 for v in ideal},
                         "err_real_pct": err["real"], "err_ideal_pct": err["ideal"],
                         "span_real_pct": span["real"], "span_ideal_pct": span["ideal"],
                         "switch_share_pct": 100 * (span["real"] - span["ideal"]) / span["real"]
                         if span["real"] else None})
    record["supply"] = rows_out
    # --- mismatch at the segment boundary ---
    codes = load_mc_codes(inputs)
    indices = range(MC_SAMPLES)
    expected_indices = set(indices)
    mc_out = {"pairing": {"status": "verified", "relative_tolerance": MC_PROBE_TOLERANCE,
                          "max_relative_spread": {}}, "per_sample": {}, "probes": {}}
    for tag in MC_TAGS:
        by_code = {}
        for code in codes:
            name = f"mc_{tag}_{code}"
            got = held(read_report(hold, name), {(corner_name(TYP), 1.2): code}, name)
            samples = {r["mc"]: r for r in got}
            if (len(got) != MC_SAMPLES or samples.keys() != expected_indices
                    or any(type(index) is not int for index in samples)):
                raise SystemExit(f"{name}: expected sample indices 0 to {MC_SAMPLES - 1} once each")
            by_code[code] = samples
        fs, probes = [], {"r_kohm": [], "c_ff": [], "ron_kohm": []}
        steps_rev, steps_over = [], []
        spreads = []
        for k in indices:
            sample_rows = {code: samples[k] for code, samples in by_code.items()}
            raw_probes, spread = paired_probes(tag, k, sample_rows)
            seeds = shared_seeds(tag, k, sample_rows)
            spreads.append(spread)
            f = {n: freq(r) for n, r in sample_rows.items()}
            steps = {n: (f[n] - f[n + 1]) / f[n] for n in codes[:-1]}
            fs.append(f)
            steps_rev += [k] if any(s <= 0 for s in steps.values()) else []
            steps_over += [k] if any(s > STEP_LIMIT for s in steps.values()) else []
            r0 = raw_probes[codes[0]]
            probes["r_kohm"].append(1.2 / abs(r0["i_rp"]) / 1e3)
            probes["c_ff"].append(10e-9 * 100e-9 / (r0["v_c2"] - r0["v_c1"]) * 1e15)
            probes["ron_kohm"].append(0.1 / abs(r0["i_sw"]) / 1e3)
            mc_out["per_sample"].setdefault(tag, []).append(
                {"sample": k, "seeds": seeds, "f_mhz": {n: f[n] / 1e6 for n in codes},
                 "steps_pct": {n: 100 * s for n, s in steps.items()},
                 "r_kohm": probes["r_kohm"][-1], "c_ff": probes["c_ff"][-1],
                 "ron_kohm": probes["ron_kohm"][-1], "probes_by_code": raw_probes})
        if tag == "mismatch":
            check_distinct_draws(mc_out["per_sample"][tag], codes[0])
        mc_out["pairing"]["max_relative_spread"][tag] = max(spreads)
        mc_out[tag] = {
            "n": len(fs),
            "f_stddev_pct": {n: 100 * stats([f[n] for f in fs])["stddev"] / sum(f[n] for f in fs) * len(fs)
                             for n in fs[0]},
            "f_mean_mhz": {n: sum(f[n] for f in fs) / len(fs) / 1e6 for n in fs[0]},
            "steps_reversed_samples": steps_rev, "steps_over_limit_samples": steps_over,
            "probes": {k: stats(v) for k, v in probes.items()},
        }
    record["mismatch"] = mc_out
    return record


def cmd_final(work: Path) -> None:
    output = work / "final_grades.json"
    output.unlink(missing_ok=True)
    record = final_grades(work, work / "hold")
    output.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
    for r in record["supply"]:
        share = r["switch_share_pct"]
        share_text = f"{share:.2f} %" if share is not None else "undefined"
        print(corner_name(r["corner"]), r["code"], f"span real {r['span_real_pct']:.3f} % "
              f"ideal {r['span_ideal_pct']:.3f} % switch share {share_text}")
    mc_out = record["mismatch"]
    for tag in MC_TAGS:
        s = mc_out[tag]
        print(tag, "n", s["n"], "reversed", s["steps_reversed_samples"], "over", s["steps_over_limit_samples"])
        print("  max cross-code probe spread", mc_out["pairing"]["max_relative_spread"][tag])
        print("  f stddev %", {n: round(v, 4) for n, v in s["f_stddev_pct"].items()})
        print("  probes", {k: (round(v["mean"], 4), round(v["stddev"], 5)) for k, v in s["probes"].items()})


if __name__ == "__main__":
    {"sweep": cmd_sweep, "cal": cmd_cal, "final": cmd_final}[sys.argv[1]](Path(sys.argv[2]))
