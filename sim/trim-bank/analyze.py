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

import hashlib
import json
import math
import re
import shlex
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from make_requests import (BANK, BLOCK, FAST, MOS, PASSIVE, REF_CORNERS, RISE_A, RISE_B, SLOW, TYP,
                           ULP_CODES, sections)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
F_TARGET = 16e6
PERIODS = RISE_B - RISE_A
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
    return (r["status"] == "pass" and all(isinstance(m.get(k), (int, float)) and math.isfinite(m[k])
                                          for k in NEEDED)
            and m["th_b"] > m["th_a"] and m["tl_b"] > m["tl_a"])


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corner_name(c) -> str:
    return "-".join(c)


def check_requested_units(name: str, report: dict, request: dict) -> None:
    mc = request.get("monte_carlo")
    reported_mc = report.get("environment", {}).get("monte_carlo")
    if (mc is not None) != name.startswith("mc_"):
        raise SystemExit(f"{name}: unexpected Monte Carlo request mode")
    if mc is None:
        if reported_mc is not None:
            raise SystemExit(f"{name}: unexpected Monte Carlo report")
    elif not reported_mc or any(reported_mc.get(k) != v for k, v in mc.items()):
        raise SystemExit(f"{name}: Monte Carlo settings differ from the request")

    requested = {(u["process"]["name"], u["params"]["code"]): u for u in request["corners"]["units"]}
    for (corner, code), spec in requested.items():
        if type(code) is not int or not 0 <= code < CODES:
            raise SystemExit(f"{name}: invalid requested trim code {code}")
        if spec["process"]["sections"] != sections(*corner.split("-"), mismatch=name.startswith("mc_mismatch_")):
            raise SystemExit(f"{name}: unexpected model sections requested for {corner}, code {code}")
    seen = set()
    for unit in report["corners"]:
        params = unit.get("params") or {}
        key = (unit.get("process"), params.get("code"))
        spec = requested.get(key)
        if (spec is None or params != spec["params"] or unit.get("temperature_c") != spec["temperature_c"]
                or unit.get("temperature_c") != 25 or (unit.get("supply_v") or {}) != (spec.get("supply_v") or {})
                or unit.get("options", {}) != spec.get("options", {})
                or (unit.get("monte_carlo") is None) != (mc is None)):
            raise SystemExit(f"{name}: {key} is not a requested unit at the expected operating conditions")
        if mc is None and key in seen:
            raise SystemExit(f"{name}: unit {key} is measured twice")
        seen.add(key)


def report_deck(report: dict) -> str | None:
    env = report.get("environment") or {}
    closure = env.get("netlist_closure") or []
    return env.get("netlist_sha256") or (closure[0].get("sha256") if closure else None)


def requested_report(work: Path, name: str, netlist: str, *, old_deck=None, capture=None,
                     fallback_request=None) -> dict:
    """Read a report and its submitted request once, validating before either is archived."""
    request_path = HERE / f"{name}.request.json"
    if fallback_request and not request_path.exists():
        if capture:
            raise SystemExit(f"{name}: the exact submitted request is needed for provenance")
        request_path = HERE / f"{fallback_request}.request.json"
    request_raw = request_path.read_bytes()
    request = json.loads(request_raw)
    report_raw = report_path(work, name).read_bytes()
    report = json.loads(report_raw)
    env = report.get("environment") or {}
    deck = report_deck(report)
    if env.get("engine", request["engine"]) != request["engine"]:
        raise SystemExit(f"{name}: simulation engine differs from the request")
    if request["netlist"] != netlist or not deck or deck not in (sha(HERE / netlist), old_deck):
        raise SystemExit(f"{name}: report or request is from another deck (expected {netlist}, got {deck})")
    if env.get("netlist_closure") is not None and deck != old_deck:
        bank = "ideal_trim.spice" if netlist == "bench_ideal.spice" else BANK
        if [entry.get("sha256") for entry in env["netlist_closure"]] != [deck, sha(HERE / bank)]:
            raise SystemExit(f"{name}: netlist closure differs from {netlist} and {bank}")

    check_requested_units(name, report, request)
    if capture:
        capture(name, report, request_raw, report_raw)
    return report


def load_sweep(work: Path, name: str, read_report=requested_report) -> dict:
    """Discard the old decoder's bad units and accept only fixed-deck replacements."""
    refined = name == "sweep_refined"
    netlist = "bench_refined.spice" if refined else "bench.spice"
    old_deck = ULP_DECKS[1] if refined else ULP_DECKS[0]
    report = read_report(work, name, netlist, old_deck=old_deck)
    old = report_deck(report) == old_deck
    units = [u for u in report["corners"] if not old or u["params"]["code"] not in ULP_CODES]
    fix = f"{name}_ulp_fix"
    if report_path(work, fix).exists():
        if not old:
            raise SystemExit(f"{fix} only replaces old-deck units")
        # The refined correction may have been submitted as a subset of the full request.
        extra = read_report(work, fix, netlist, fallback_request=name)
        if any(u["params"]["code"] not in ULP_CODES for u in extra["corners"]):
            raise SystemExit(f"{fix}: expected only decoder correction codes")
        units.extend(extra["corners"])
    return {**report, "corners": units}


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


def bracketed_code(fs: dict) -> int | None:
    """The measured code nearest the target, the lower one on a tie, if both its
    neighbours are measured and bracket the target (inclusive); otherwise None."""
    best = min(fs, key=lambda n: (abs(fs[n] - F_TARGET), n), default=None)
    if (best is None or best - 1 not in fs or best + 1 not in fs
            or not fs[best - 1] >= F_TARGET >= fs[best + 1]):
        return None
    return best


def select_calibration(by: dict) -> tuple[list, list]:
    """Select each corner's `bracketed_code` and list the corners that have none."""
    cal, unresolved = [], []
    for corner in product(MOS, PASSIVE, PASSIVE):
        name = corner_name(corner)
        fs = by.get(name, {})
        best = bracketed_code(fs)
        if best is None:
            unresolved.append(name)
            continue
        lo, hi = min(fs), max(fs)
        cal.append({"corner": list(corner), "code": best, "f_mhz": fs[best] / 1e6,
                    "residual_pct": 100 * (fs[best] - F_TARGET) / F_TARGET,
                    "residual_mhz": (fs[best] - F_TARGET) / 1e6,
                    "spare_low": best, "spare_high": CODES - 1 - best, "window": [lo, hi],
                    "f_lo_mhz": fs[lo] / 1e6, "f_hi_mhz": fs[hi] / 1e6,
                    "f_prev_mhz": fs[best - 1] / 1e6, "f_next_mhz": fs[best + 1] / 1e6,
                    "step_pct_here": 100 * (fs[best - 1] - fs[best]) / fs[best - 1]})
    return cal, unresolved


def read_calibration(work: Path, read_report=requested_report, *, require_topup=False) -> tuple[dict, list, list]:
    reports = [read_report(work, "cal", "bench.spice")]
    if require_topup or report_path(work, "cal_topup").exists():
        reports.append(read_report(work, "cal_topup", "bench.spice"))
    measured = {}
    for report in reports:
        for r in rows(report):
            name, code = corner_name(r["corner"]), r["code"]
            if r["vdd"] != 1.2 or not 0 <= code < CODES:
                raise SystemExit(f"cal: {name}, code {code}: expected an operating code at 1.2 V")
            if usable(r):
                fs = measured.setdefault(name, {})
                if code in fs:
                    raise SystemExit(f"cal: {name}, code {code} has two usable measurements")
                fs[code] = freq(r)
    cal, unresolved = select_calibration(measured)
    return measured, cal, unresolved


def boundary_codes(cal: list) -> list[int]:
    nom = next(c for c in cal if c["corner"] == list(TYP))
    nearest = BLOCK * ((nom["code"] + BLOCK // 2) // BLOCK)
    centre = min(CODES - BLOCK, max(BLOCK, nearest))
    return [centre - 2, centre - 1, centre, centre + 1]


def cmd_cal(work: Path) -> None:
    """Write the measured selection or widen unresolved search windows."""
    for name in ("calibration.json", "mc_codes.json"):
        (work / name).unlink(missing_ok=True)
    _, cal, unresolved = read_calibration(work)
    if unresolved:
        path = work / "cal_predictions.json"
        retry = []
        for p in json.loads(path.read_bytes()):
            codes = p["codes"]
            if corner_name(p["corner"]) in unresolved:
                codes = list(range(max(0, min(codes) - 8), min(CODES, max(codes) + 9)))
            retry.append({"corner": p["corner"], "codes": codes})
        path.write_text(json.dumps(retry, indent=1) + "\n")
        raise SystemExit(f"no measured bracket of the target at {unresolved}: windows widened in "
                         "cal_predictions.json; rerun `make_requests.py cal` and the cal job "
                         "(a corner still unresolved over codes 0 to 255 is out of range)")
    (work / "calibration.json").write_text(json.dumps(cal, indent=1) + "\n")
    for c in cal:
        print(corner_name(c["corner"]), c["code"], "%.4f MHz" % c["f_mhz"])
    codes = boundary_codes(cal)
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


def mc_model_sections(hold: Path, name: str, report: dict, mismatch: bool) -> dict:
    """Check the .lib cards in each retained klt corner deck. Both arms use bench_mc.spice."""
    expected = [("cornerMOSlv.lib", section) if isinstance(section, str)
                else (Path(section["lib"]).name, section["section"])
                for section in sections(*TYP, mismatch=mismatch)]
    for family in report["environment"]["monte_carlo"].get("family_mismatch", []):
        if (family["family"] in ("mosfet", "resistor", "capacitor")
                and isinstance(family.get("active"), bool) and family["active"] != mismatch):
            raise SystemExit(f"{name}: reported {family['family']} mismatch activity contradicts the request")
    hashes, missing = {}, []
    directory = report_path(hold, name).parent
    campaign = hold.resolve()
    for unit in report["corners"]:
        sample = unit["monte_carlo"]["sample_index"]
        artifact = (unit.get("artifacts") or {}).get("deck")
        deck = (directory / artifact).resolve() if artifact else None
        if deck is None or not deck.is_relative_to(campaign) or not deck.is_file():
            missing.append(sample)
            continue
        raw = deck.read_bytes()
        cards = []
        for line in raw.decode().splitlines():
            if not re.match(r"^\s*\.lib(?:\s|$)", line, re.IGNORECASE):
                continue
            fields = shlex.split(line)
            if len(fields) != 3:
                raise SystemExit(f"{name}: sample {sample}: invalid .lib card")
            cards.append((Path(fields[1]).name, fields[2].lower()))
        if cards != expected:
            raise SystemExit(f"{name}: sample {sample}: model sections {cards} differ from {expected}")
        hashes[sample] = hashlib.sha256(raw).hexdigest()
    return {"expected_lib_cards": expected, "deck_sha256_by_sample": hashes,
            "missing_samples": sorted(missing)}


def grade_supply(cal: list, hold: Path, read_report) -> list:
    supply = {}
    for tag in SWITCH_MODES:
        by = {}
        for vdd in HOLD_VDDS:
            name = f"supply_{tag}_{vdd:.2f}v"
            expected = {(corner_name(c["corner"]), vdd): c["code"] for c in cal}
            netlist = "bench_ideal.spice" if tag == "ideal" else f"bench_{vdd:.2f}v.spice"
            got = held(read_report(hold, name, netlist), expected, name)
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
    return rows_out


def read_mc_samples(codes: list, hold: Path, read_report) -> tuple[dict, dict]:
    runs, evidence = {}, {}
    expected_indices = set(range(MC_SAMPLES))
    for tag in MC_TAGS:
        by_code = {}
        for code in codes:
            name = f"mc_{tag}_{code}"
            report = read_report(hold, name, "bench_mc.spice")
            got = held(report, {(corner_name(TYP), 1.2): code}, name)
            samples = {r["mc"]: r for r in got}
            if (len(got) != MC_SAMPLES or samples.keys() != expected_indices
                    or any(type(index) is not int for index in samples)):
                raise SystemExit(f"{name}: expected sample indices 0 to {MC_SAMPLES - 1} once each")
            evidence[name] = mc_model_sections(hold, name, report, tag == "mismatch")
            by_code[code] = samples
        runs[tag] = by_code
    return runs, evidence


def grade_mismatch(codes: list, hold: Path, read_report) -> dict:
    runs, evidence = read_mc_samples(codes, hold, read_report)
    verified = all(not e["missing_samples"] for e in evidence.values())
    status = "verified" if verified else "unverified"
    mc_out = {"pairing": {"status": status, "relative_tolerance": MC_PROBE_TOLERANCE,
                          "max_relative_spread": {}}, "per_sample": {}, "probes": {},
              "model_sections": {"status": status, "reports": evidence}}
    if not verified:
        mc_out["pairing"]["reason"] = "Missing per-sample model-section evidence"
    step_field = "steps_pct" if verified else "same_index_steps_pct"
    for tag, by_code in runs.items():
        fs, probes = [], {"r_kohm": [], "c_ff": [], "ron_kohm": []}
        steps_rev, steps_over = [], []
        spreads = []
        for k in range(MC_SAMPLES):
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
                 step_field: {n: 100 * s for n, s in steps.items()},
                 "r_kohm": probes["r_kohm"][-1], "c_ff": probes["c_ff"][-1],
                 "ron_kohm": probes["ron_kohm"][-1], "probes_by_code": raw_probes})
        if tag == "mismatch":
            check_distinct_draws(mc_out["per_sample"][tag], codes[0])
        else:
            for code in codes:
                for probe in MC_PROBES:
                    values = [s["probes_by_code"][code][probe] for s in mc_out["per_sample"][tag]]
                    if not math.isclose(min(values), max(values), rel_tol=MC_PROBE_TOLERANCE):
                        raise SystemExit(f"mc_control_{code}: nominal {probe} varies across samples")
        mc_out["pairing"]["max_relative_spread"][tag] = max(spreads)
        mc_out[tag] = {
            "n": len(fs),
            "f_stddev_pct": {n: 100 * stats([f[n] for f in fs])["stddev"] / sum(f[n] for f in fs) * len(fs)
                             for n in fs[0]},
            "f_mean_mhz": {n: sum(f[n] for f in fs) / len(fs) / 1e6 for n in fs[0]},
            "probes": {k: stats(v) for k, v in probes.items()},
        }
        if verified:
            mc_out[tag].update(steps_reversed_samples=steps_rev, steps_over_limit_samples=steps_over)
    return mc_out


def grade_held_runs(cal: list, codes: list, hold: Path, read_report) -> dict:
    return {"calibration": cal, "supply": grade_supply(cal, hold, read_report),
            "mismatch": grade_mismatch(codes, hold, read_report)}


def final_grades(inputs: Path, hold: Path, read_report=requested_report) -> dict:
    cal = json.loads((inputs / "calibration.json").read_bytes())
    if report_path(inputs, "cal").exists():
        _, measured_cal, unresolved = read_calibration(inputs, read_report)
        if unresolved:
            raise SystemExit(f"no measured calibration bracket for {unresolved}")
        if cal != measured_cal:
            raise SystemExit("calibration.json differs from the measured calibration; rerun analyze.py cal")
    codes = load_mc_codes(inputs)
    if codes != boundary_codes(cal):
        raise SystemExit("mc_codes.json: codes differ from the calibrated segment boundary")
    return grade_held_runs(cal, codes, hold, read_report)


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
        if mc_out["model_sections"]["status"] == "verified":
            print(tag, "n", s["n"], "reversed", s["steps_reversed_samples"], "over", s["steps_over_limit_samples"])
        else:
            print(tag, "n", s["n"], "step verdict withheld: model sections unverified")
        print("  max cross-code probe spread", mc_out["pairing"]["max_relative_spread"][tag])
        print("  f stddev %", {n: round(v, 4) for n, v in s["f_stddev_pct"].items()})
        print("  probes", {k: (round(v["mean"], 4), round(v["stddev"], 5)) for k, v in s["probes"].items()})


if __name__ == "__main__":
    {"sweep": cmd_sweep, "cal": cmd_cal, "final": cmd_final}[sys.argv[1]](Path(sys.argv[2]))
