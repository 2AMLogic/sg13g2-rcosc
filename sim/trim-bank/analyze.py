#!/usr/bin/env python3
"""Grade the #5 trim-bank runs and write `records/<id>/` (record 0005).

    python3 sim/trim-bank/analyze.py sweep WORK     # grade the code sweeps, write the
                                                    # calibration windows (cal_predictions.json)
    python3 sim/trim-bank/analyze.py cal WORK       # calibrated code per corner (calibration.json)
                                                    # and the Monte Carlo codes (mc_codes.json)
    python3 sim/trim-bank/analyze.py final WORK     # supply error, mismatch, the record

WORK holds the `klt sim` reports (`<name>.report.json`) and outdirs.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
F_TARGET = 16e6
PERIODS = 20           # between RISE=10 and RISE=30
STEP_LIMIT = 0.005
CODES = 256
MOS = ("tt", "ff", "ss", "fs", "sf")
PASSIVE = ("typ", "bcs", "wcs")
R_SHEET = {"typ": 260.0, "bcs": 234.0, "wcs": 286.0}
C_SCALE = {"typ": 1.0, "bcs": 0.9, "wcs": 1.1}


def load(work: Path, name: str) -> dict:
    return json.loads((work / f"{name}.report.json").read_text())


def rows(report: dict) -> list[dict]:
    """One row per unit: corner, code, supply, measurements."""
    out = []
    for c in report["corners"]:
        proc = c.get("process", "")
        params = c.get("params", {})
        meas = {m["name"]: m.get("value") for m in c.get("measurements", [])}
        out.append({"corner": tuple(proc.split("-")) if "-" in proc else (proc, "typ", "typ"),
                    "code": int(params["code"]), "vdd": float(params.get("vdd_val", 1.2)),
                    "status": c.get("status"), "m": meas,
                    "mc": c.get("monte_carlo", {}).get("sample_index")})
    return out


def freq(r: dict) -> float:
    """Frequency from the 2/3 VDD crossings, with the 1/3 VDD crossings as a check."""
    a, b = r["m"]["th_a"], r["m"]["th_b"]
    return PERIODS / (b - a)


def freq_low(r: dict) -> float:
    return PERIODS / (r["m"]["tl_b"] - r["m"]["tl_a"])


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corner_name(c) -> str:
    return "-".join(c)


def grade_sweep(report: dict) -> dict:
    """Per corner: f(code), the steps, and the verdicts."""
    by = {}
    for r in rows(report):
        by.setdefault(corner_name(r["corner"]), {})[r["code"]] = r
    out = {}
    for corner, codes in by.items():
        fs = {n: freq(r) for n, r in codes.items()}
        steps = {n: (fs[n] - fs[n + 1]) / fs[n] for n in sorted(fs) if n + 1 in fs}
        ok_status = all(codes[n]["status"] == "pass" for n in codes)
        out[corner] = {
            "f": fs, "steps": steps,
            "codes_simulated": sorted(codes),
            "complete": sorted(codes) == list(range(CODES)) and ok_status,
            "all_same_direction": all(s > 0 for s in steps.values()),
            "max_step": max(steps.values()), "min_step": min(steps.values()),
            "over_limit": [n for n, s in steps.items() if not (0 < s <= STEP_LIMIT)],
            "f_check_max_rel": max(abs(freq(r) - freq_low(r)) / freq(r) for r in codes.values()),
            "worst_vc": (min(r["m"]["vc_min"] for r in codes.values()),
                         max(r["m"]["vc_max"] for r in codes.values())),
        }
    return out


def cmd_sweep(work: Path) -> None:
    main = grade_sweep(load(work, "sweep"))
    refined = grade_sweep(load(work, "sweep_refined"))
    summary = {}
    for corner, g in main.items():
        rg = refined.get(corner, {})
        summary[corner] = {
            "complete": g["complete"] and rg.get("complete", False),
            "f_min_mhz": min(g["f"].values()) / 1e6, "f_max_mhz": max(g["f"].values()) / 1e6,
            "monotone": g["all_same_direction"] and rg.get("all_same_direction", False),
            "max_step_pct": 100 * g["max_step"], "min_step_pct": 100 * g["min_step"],
            "max_step_refined_pct": 100 * rg.get("max_step", float("nan")),
            "over_limit": g["over_limit"] + rg.get("over_limit", []),
            "step_max_abs_diff_pct_of_step": 100 * max(
                abs(g["steps"][n] - rg["steps"][n]) / g["steps"][n]
                for n in g["steps"] if n in rg.get("steps", {})),
            "f_max_abs_diff_pct": 100 * max(abs(g["f"][n] - rg["f"][n]) / g["f"][n]
                                           for n in g["f"] if n in rg.get("f", {})),
            "crossing_check_max_pct": 100 * max(g["f_check_max_rel"], rg.get("f_check_max_rel", 0)),
        }
    (HERE / "sweep_grades.json").write_text(json.dumps({"main": summary}, indent=1) + "\n")
    for c, s in summary.items():
        print(c, json.dumps(s))
    # calibration windows: T(code, corner) = s (T_typ(code) - b) + b, b fitted from the
    # two extreme corners whose s is known from the libraries
    typ = main["tt-typ-typ"]["f"]
    b = []
    for corner, s in (("ff-bcs-bcs", 0.81), ("ss-wcs-wcs", 1.21)):
        other = main[corner]["f"]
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
    (HERE / "cal_predictions.json").write_text(json.dumps(pred, indent=1) + "\n")
    print("fitted fixed delay b = %.4f ns" % (b * 1e9))
    for p in pred:
        print(corner_name(p["corner"]), p["code"])


def cmd_cal(work: Path) -> None:
    by = {}
    for r in rows(load(work, "cal")):
        by.setdefault(corner_name(r["corner"]), {})[r["code"]] = r
    cal = []
    for mos in MOS:
        for res in PASSIVE:
            for cap in PASSIVE:
                name = f"{mos}-{res}-{cap}"
                codes = by[name]
                fs = {n: freq(r) for n, r in codes.items() if r["status"] == "pass"}
                best = min(fs, key=lambda n: abs(fs[n] - F_TARGET))
                lo, hi = min(fs), max(fs)
                interior = lo < best < hi
                cal.append({"corner": [mos, res, cap], "code": best,
                            "f_mhz": fs[best] / 1e6,
                            "residual_pct": 100 * (fs[best] - F_TARGET) / F_TARGET,
                            "residual_mhz": (fs[best] - F_TARGET) / 1e6,
                            "spare_low": best, "spare_high": CODES - 1 - best,
                            "window": [lo, hi], "interior": interior,
                            "f_lo_mhz": fs[lo] / 1e6, "f_hi_mhz": fs[hi] / 1e6,
                            "f_prev_mhz": fs.get(best - 1, float("nan")) / 1e6,
                            "f_next_mhz": fs.get(best + 1, float("nan")) / 1e6,
                            "step_pct_here": 100 * (fs.get(best - 1, fs[best]) - fs[best]) / fs.get(best - 1, fs[best])})
    (HERE / "calibration.json").write_text(json.dumps(cal, indent=1) + "\n")
    for c in cal:
        print(corner_name(c["corner"]), c["code"], "%.4f MHz" % c["f_mhz"], "interior" if c["interior"] else "EDGE")
    nom = next(c for c in cal if c["corner"] == ["tt", "typ", "typ"])
    k = nom["code"] // 16
    centre = 16 * k   # the segment boundary nearest the nominal calibration code
    (HERE / "mc_codes.json").write_text(json.dumps([centre - 2, centre - 1, centre, centre + 1]) + "\n")
    print("monte carlo codes:", centre - 2, centre - 1, centre, centre + 1)


def stats(xs):
    n = len(xs)
    mu = sum(xs) / n
    return {"n": n, "mean": mu, "stddev": (sum((x - mu) ** 2 for x in xs) / (n - 1)) ** 0.5,
            "min": min(xs), "max": max(xs)}


def cmd_final(work: Path) -> None:
    cal = json.loads((HERE / "calibration.json").read_text())
    record = {"calibration": cal}
    # --- supply error, real against ideal switches ---
    supply = {}
    for tag in ("real", "ideal"):
        by = {}
        for vdd in (1.08, 1.2, 1.32):
            for r in rows(load(work, f"supply_{tag}_{vdd:.2f}v")):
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
    mc = {}
    for tag in ("mismatch", "control"):
        mc[tag] = {}
        for code in json.loads((HERE / "mc_codes.json").read_text()):
            for r in rows(load(work, f"mc_{tag}_{code}")):
                mc[tag].setdefault(r["mc"], {})[code] = r
    mc_out = {"per_sample": {}, "probes": {}}
    for tag, samples in mc.items():
        fs, probes = [], {"r_kohm": [], "c_ff": [], "ron_kohm": []}
        steps_rev, steps_over = [], []
        for k in sorted(samples):
            codes = samples[k]
            f = {n: freq(r) for n, r in codes.items()}
            steps = {n: (f[n] - f[n + 1]) / f[n] for n in sorted(f) if n + 1 in f}
            fs.append(f)
            steps_rev += [k] if any(s <= 0 for s in steps.values()) else []
            steps_over += [k] if any(s > STEP_LIMIT for s in steps.values()) else []
            r0 = next(iter(codes.values()))["m"]
            probes["r_kohm"].append(1.2 / abs(r0["i_rp"]) / 1e3)
            probes["c_ff"].append(10e-9 * 100e-9 / (r0["v_c2"] - r0["v_c1"]) * 1e15)
            probes["ron_kohm"].append(0.1 / abs(r0["i_sw"]) / 1e3)
            mc_out["per_sample"].setdefault(tag, []).append(
                {"sample": k, "f_mhz": {n: f[n] / 1e6 for n in sorted(f)},
                 "steps_pct": {n: 100 * s for n, s in steps.items()},
                 "r_kohm": probes["r_kohm"][-1], "c_ff": probes["c_ff"][-1],
                 "ron_kohm": probes["ron_kohm"][-1]})
        mc_out[tag] = {
            "n": len(fs),
            "f_stddev_pct": {n: 100 * stats([f[n] for f in fs])["stddev"] / sum(f[n] for f in fs) * len(fs)
                             for n in fs[0]},
            "f_mean_mhz": {n: sum(f[n] for f in fs) / len(fs) / 1e6 for n in fs[0]},
            "steps_reversed_samples": steps_rev, "steps_over_limit_samples": steps_over,
            "probes": {k: stats(v) for k, v in probes.items()},
        }
    record["mismatch"] = mc_out
    (HERE / "final_grades.json").write_text(json.dumps(record, indent=1) + "\n")
    for r in rows_out:
        print(corner_name(r["corner"]), r["code"], "span real %.3f %% ideal %.3f %% switch share %.2f %%" % (
            r["span_real_pct"], r["span_ideal_pct"], r["switch_share_pct"]))
    for tag in ("mismatch", "control"):
        s = mc_out[tag]
        print(tag, "n", s["n"], "reversed", s["steps_reversed_samples"], "over", s["steps_over_limit_samples"])
        print("  f stddev %", {n: round(v, 4) for n, v in s["f_stddev_pct"].items()})
        print("  probes", {k: (round(v["mean"], 4), round(v["stddev"], 5)) for k, v in s["probes"].items()})


if __name__ == "__main__":
    {"sweep": cmd_sweep, "cal": cmd_cal, "final": cmd_final}[sys.argv[1]](Path(sys.argv[2]))
