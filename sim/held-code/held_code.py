#!/usr/bin/env python3
"""Calibrate across all 256 codes, hold one code per corner, and grade steady-state bounds.

See README.md for the two-core campaign and replay commands.
"""

import argparse
import csv
import json
import math
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import collect_core as collector
import core_campaign as core
import steady

BASE_CORE = ROOT / "design/rcosc_core.spice"
VDDS = (1.08, 1.20, 1.32)
TEMPS = (-40, -15, 0, 25, 55, 85, 105, 125)
F_TARGET = 16e6


def point_id(corner, code, vdd, temp):
    return f"{'-'.join(corner)}-{code:03}-{vdd:.2f}-{temp:+04d}"


def parse_id(name):
    m = re.fullmatch(r"(\w+)-(\w+)-(\w+)-(\d+)-([\d.]+)-([+-]\d+)", name)
    if not m:
        raise ValueError(f"invalid point id {name!r}")
    return (m[1], m[2], m[3]), int(m[4]), float(m[5]), int(m[6])


def bench(core_text, corner, code, vdd, temp, ctim):
    return f"""* Held-code point {"/".join(corner)}, code {code}, {vdd:g} V, {temp} C
.temp {temp}
.option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15
{core.model_cards(corner, False)}
{core_text}
Vdd vdd 0 {vdd:g}
Xcore vdd 0 out vc rcosc_core ctim_l={ctim}
Cload out 0 20f
Cpar vc 0 {core.CPAR_VC:.6g}
.ic v(vc)=0
{core.nominal_bank(code, False)}
.save v(out) v(vc) i(vdd)
.control
{core.PRELOADS}
set num_threads=1
"""


def screen_deck(core_text, corner, code, vdd, temp, stop):
    """Original 10–30 crossing window used only by the historical attribution screen."""
    return bench(core_text, corner, code, vdd, temp, core.CTIM_LENGTH) + f"""set measureprec=12
tran 0.1n {stop} 0 0.1n
{core.crossings("out", vdd / 2, vdd / 2)}
meas tran vmax MAX v(out) FROM=1u TO=1.9u
meas tran vmin MIN v(out) FROM=1u TO=1.9u
meas tran idd AVG i(vdd) FROM=1u TO=1.9u
quit
.endc
.end
"""


def has_floating_node(code):
    """Every code but the last leaves at least one unit switched off."""
    return code < core.CODES - 1


def deck(core_text, corner, code, vdd=1.2, temp=25, ctim=core.CTIM_LENGTH):
    text = bench(core_text, corner, code, vdd, temp, ctim)
    floating = has_floating_node(code)
    if floating:
        text = text.replace(".ic v(vc)=0", f".param x0={steady.X_LOW:g}\n.ic v(vc)=0 v(boff)={{x0}}")
        text = text.replace(".save v(out) v(vc) i(vdd)", ".save v(out) v(boff)")
    return text + steady.control(vdd, floating=floating) + "quit\n.endc\n.end\n"


def write_request(work, entries, timeout=3000):
    work.mkdir(parents=True, exist_ok=True)
    decks = []
    for name, text in entries:
        (work / f"{name}.spice").write_text(text)
        decks.append({"id": name, "deck": f"{name}.spice", "timeout_s": timeout})
    request = {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": decks,
               "batch": {"job_timeout_s": 3600},
               "options": {"max_workers": 16}}
    (work / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{work}: {len(decks)} decks")


# Every attempted run is retained, so the collector's interval can be recomputed.
FIELDS = ("status", "f_low", "f_high", "swing", "node_low", "node_high", "evidence")


def assess(row):
    """Recompute the interval from the retained runs; reject a row that disagrees."""
    corner, code, vdd, _ = parse_id(row["id"])
    result = steady.bound(json.loads(row["evidence"]), vdd, has_floating_node(code))
    for key in ("status", "f_low", "f_high", "swing"):
        if str(row.get(key, "")) != str(result.get(key, "")):
            raise ValueError(f"{row['id']}: {key} disagrees with the retained runs")
    if "f_low" not in result:
        return result["status"], None
    if not result["swing"]:
        return "swing_below_10_90", None
    return result["status"], (result["f_low"], result["f_high"])


def make_row(name, log):
    _, code, vdd, _ = parse_id(name)
    floating = has_floating_node(code)
    runs = steady.read_runs(log, floating)
    result = steady.bound(runs, vdd, floating)
    return dict(id=name, evidence=json.dumps(runs, separators=(",", ":")),
                **{key: result.get(key, "") for key in FIELDS if key != "evidence"})


def unit_row(directory, name, digest):
    stdout, stderr = collector.checked_streams(directory, name, digest)
    row = make_row(name, stdout.decode(errors="replace"))
    return dict(row, deck_sha256=digest, stdout_sha256=collector.sha(stdout),
                stderr_sha256=collector.sha(stderr))


def write_rows(out, rows):
    fields = ("id", "deck_sha256", "stdout_sha256", "stderr_sha256", *FIELDS)
    with out.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def collect(work, out):
    request = json.loads((work / "request.json").read_text())
    units = collector.successful_units(work)
    rows = []
    for entry in request["decks"]:
        name = entry["id"]
        if name not in units:
            raise ValueError(f"{name}: duplicate request or missing unit")
        digest = collector.sha((work / entry["deck"]).read_bytes())
        collector.check_result(units.pop(name), name, digest)
        rows.append(unit_row(work / "out" / name, name, digest))
    if units or not rows:
        raise ValueError("unexpected or empty unit coverage")
    write_rows(out, rows)
    print(f"{out}: {len(rows)} rows")


def validate_codes(codes):
    if set(codes) != set(core.CORNERS):
        raise ValueError("code map must cover all 45 joint corners")
    if any(type(code) is not int or not 0 < code < core.CODES - 1 for code in codes.values()):
        raise ValueError("held codes must be interior integers (1–254)")


def require_points(rows, expected):
    if len(rows) != len(expected) or {r["id"] for r in rows} != expected:
        raise ValueError(f"expected {len(expected)} distinct campaign points")


def select_codes(rows):
    """Nearest code to the target, only where the intervals are narrow enough to decide."""
    expected = {point_id(c, n, 1.2, 25) for c in core.CORNERS for n in range(core.CODES)}
    require_points(rows, expected)
    distances = {}
    for row in rows:
        corner, code, _, _ = parse_id(row["id"])
        status, interval = assess(row)
        if interval is None:
            raise ValueError(f"{row['id']}: calibration frequency does not qualify ({status})")
        low, high = (f - F_TARGET for f in interval)
        nearest = 0 if low <= 0 <= high else min(abs(low), abs(high))
        distances.setdefault(corner, {})[code] = (nearest, max(abs(low), abs(high)))
    codes, unresolved = {}, []
    for corner in core.CORNERS:
        by_code = distances[corner]
        best = min(by_code, key=lambda n: (sum(by_code[n]), n))
        rivals = [n for n, (near, far) in by_code.items() if n != best
                  and (near < by_code[best][1] and (near, far) != by_code[best])]
        if rivals:
            unresolved.append(f"{'-'.join(corner)}: {best} or {sorted(rivals)}")
        codes[corner] = best
    if unresolved:
        raise ValueError("code selection not resolved by the intervals: " + "; ".join(unresolved))
    validate_codes(codes)
    return codes


def extrema(points):
    """Outer edges of the measured intervals: lowest lower edge, highest upper edge."""
    if points:
        return {"min": min(points, key=lambda p: p["error_low"]),
                "max": max(points, key=lambda p: p["error_high"])}
    return None


def grade(rows, codes, bounds=(0.025, 0.012)):
    """A point passes only if its whole interval is inside the bound."""
    validate_codes(codes)
    require_points(rows, {point_id(c, n, v, t) for c, n in codes.items()
                          for v, t in product(VDDS, TEMPS)})
    qualified, invalid = [], []
    for row in rows:
        corner, code, vdd, temp = parse_id(row["id"])
        status, interval = assess(row)
        point = dict(id=row["id"], corner="-".join(corner), code=code, vdd=vdd, temp=temp)
        if interval:
            low, high = (f / F_TARGET - 1 for f in interval)
            qualified.append(dict(point, error_low=low, error_high=high))
        else:
            invalid.append(dict(point, reason=status))
    result = {
        "points": len(rows), "qualifying_points": len(qualified),
        "extremes": extrema(qualified),
        "at_1p20v_25c": extrema([p for p in qualified if p["vdd"] == 1.2 and p["temp"] == 25]),
        "supply_slice_25c": extrema([p for p in qualified if p["temp"] == 25]),
        "temperature_slice_1p20v": extrema([p for p in qualified if p["vdd"] == 1.2]),
        "bounds": {},
    }
    for bound in bounds:
        outside, undecided = [], []
        for p in qualified:
            if p["error_low"] > bound or p["error_high"] < -bound:
                outside.append(dict(p, reason="frequency"))
            elif p["error_high"] > bound or p["error_low"] < -bound:
                undecided.append(dict(p, reason="interval_straddles_bound"))
        failures = invalid + undecided + sorted(
            outside, key=lambda p: -max(abs(p["error_low"]), abs(p["error_high"])))
        result["bounds"][f"{bound:g}"] = {
            "pass": not failures, "failing_points": len(failures), "measured_misses": len(outside),
            "corners_with_a_failure": len({p["corner"] for p in failures}),
            "failures": failures,
        }
    return result


def grid_entries(core_text, codes, ctim=core.CTIM_LENGTH):
    validate_codes(codes)
    for corner, code in codes.items():
        for vdd, temp in product(VDDS, TEMPS):
            yield point_id(corner, code, vdd, temp), deck(core_text, corner, code, vdd, temp, ctim)


def calibration_entries(core_text, ctim=core.CTIM_LENGTH):
    for corner in core.CORNERS:
        for code in range(core.CODES):
            yield point_id(corner, code, 1.2, 25), deck(core_text, corner, code, ctim=ctim)


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def read_codes(path):
    return {tuple(k.split("-")): v for k, v in json.loads(path.read_text()).items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for stage in ("calibrate", "grid"):
        p = sub.add_parser(stage)
        p.add_argument("core", type=Path)
        if stage == "grid":
            p.add_argument("codes", type=Path)
        p.add_argument("work", type=Path)
        p.add_argument("--ctim", default=core.CTIM_LENGTH)
        p.add_argument("--timeout-s", type=int, default=3000)
    c = sub.add_parser("collect")
    c.add_argument("work", type=Path)
    c.add_argument("out", type=Path)
    s = sub.add_parser("select")
    s.add_argument("rows", type=Path)
    s.add_argument("out", type=Path)
    r = sub.add_parser("grade")
    r.add_argument("rows", type=Path)
    r.add_argument("codes", type=Path)
    r.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "grade":
        result = grade(read(args.rows), read_codes(args.codes))
        args.out.write_text(json.dumps(result, indent=1) + "\n")
        for bound, outcome in result["bounds"].items():
            print(bound, "PASS" if outcome["pass"] else "FAIL", outcome["failing_points"])
        print(json.dumps(result["extremes"]))
    elif args.command == "select":
        codes = select_codes(read(args.rows))
        args.out.write_text(json.dumps({"-".join(c): n for c, n in codes.items()}, indent=1) + "\n")
    elif args.command == "calibrate":
        write_request(args.work, calibration_entries(args.core.read_text(), args.ctim), args.timeout_s)
    elif args.command == "grid":
        entries = grid_entries(args.core.read_text(), read_codes(args.codes), args.ctim)
        write_request(args.work, entries, args.timeout_s)
    else:
        collect(args.work, args.out)
