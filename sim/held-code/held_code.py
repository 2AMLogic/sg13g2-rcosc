#!/usr/bin/env python3
"""Calibrate across all 256 codes, hold one code per corner, and grade settled cycles.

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
import settling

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


def deck(core_text, corner, code, vdd=1.2, temp=25, ctim=core.CTIM_LENGTH, delays=settling.DELAYS_US):
    return (bench(core_text, corner, code, vdd, temp, ctim)
            + settling.measurements(vdd, "0.1n", delays) + "quit\n.endc\n.end\n")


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


# Blanks have meaning only when the final attempt lacked cycles or failed settling.
COMPARED = (*settling.PROBES, *settling.INTERVALS)
FIELDS = (*settling.PROBES[:3], *settling.INTERVALS, *settling.RISES, *settling.LEVELS, "idd")


def window_status(row):
    """Check the counts, horizon and period agreement before accepting any frequency."""
    if "delay_us" not in row:
        raise ValueError("settling evidence is missing from the row")
    delay = int(row["delay_us"])
    end = settling.finite(row["endtime"])
    early, late = int(row["early_rises"]), int(row["late_rises"])
    if (delay < 4 or delay & (delay - 1) or not 0 <= late <= early
            or not math.isclose(end, (2 * delay + 4) * 1e-6, rel_tol=1e-9)):
        raise ValueError("invalid transient coverage")
    if late < 21:
        return "no_oscillation" if late == 0 else "insufficient_cycles"
    spread = settling.period_spread(row)
    if not (float(row["early0"]) >= delay * 1e-6 and
            2 * delay * 1e-6 <= float(row["rise0"]) < float(row["rise20"]) <= end):
        raise ValueError("crossings outside the measurement window")
    if float(row["early20"]) > float(row["rise0"]) or spread > settling.TOLERANCE:
        return "unsettled"
    return "settled"


def read_windows(log, delays=settling.DELAYS_US):
    blocks = re.split(r"^HELD_WINDOW ", log, flags=re.MULTILINE)[1:]
    if not 1 <= len(blocks) <= len(delays):
        raise ValueError("missing or unexpected settling attempts")
    for index, block in enumerate(blocks):
        header, body = block.split("\n", 1)
        delay, end, early, late = header.split()
        if int(delay) != delays[index]:
            raise ValueError("out-of-sequence settling attempt")
        row = dict(delay_us=int(delay), endtime=float(end),
                   early_rises=int(early), late_rises=int(late))
        if row["late_rises"] >= 21:
            row.update(collector.finite_measurements(body, COMPARED))
        status = window_status(row)
        done = re.findall(r"^HELD_DONE$", body, re.M)
        if status == "settled":
            if index != len(blocks) - 1 or len(done) != 1:
                raise ValueError("incomplete or unexpected settled measurement")
            row.update(collector.finite_measurements(body, FIELDS))
        elif done or index == len(blocks) - 1 and row["delay_us"] != delays[-1]:
            raise ValueError("unconverged run ended before its last attempt")
    return row


def frequency(row):
    return settling.WINDOW / (float(row["rise20"]) - float(row["rise0"]))


def assess(row, vdd):
    """Recheck the retained evidence, including every cycle at the actual supply."""
    status = window_status(row)
    if status != "settled":
        if int(row["delay_us"]) < settling.DELAYS_US[-1]:
            raise ValueError("unconverged transient requires extension")
        return status
    rises = [settling.finite(row[k]) for k in settling.RISES]
    if any(b <= a for a, b in zip(rises, rises[1:])):
        raise ValueError("unordered rising crossings")
    settling.finite(row["idd"])
    weak = False
    for i in range(settling.WINDOW):
        lo, hi = (settling.finite(row[f"{level}{i}"]) for level in ("lo", "hi"))
        if lo > hi:
            raise ValueError("inverted cycle extrema")
        weak |= lo > 0.1 * vdd or hi < 0.9 * vdd
    return "swing_below_10_90" if weak else "settled"


def unit_row(directory, name, digest):
    stdout, stderr = collector.checked_streams(directory, name, digest)
    # An unsuccessful window is a circuit result only after the final attempt
    # specified in this worker's verified deck.
    ranges = re.findall(r"^foreach delay ([0-9 ]+)$", (directory / f"{name}.spice").read_text(), re.M)
    if len(ranges) != 1:
        raise ValueError(f"{name}: missing settling schedule")
    delays = tuple(map(int, ranges[0].split()))
    if not delays or delays != settling.delay_schedule(delays[-1]):
        raise ValueError(f"{name}: invalid settling schedule")
    row = read_windows(stdout.decode(errors="replace"), delays)
    assess(row, parse_id(name)[2])
    return dict(id=name, deck_sha256=digest, stdout_sha256=collector.sha(stdout),
                stderr_sha256=collector.sha(stderr), **row)


def write_rows(out, rows):
    fields = ("id", "deck_sha256", "stdout_sha256", "stderr_sha256",
              "delay_us", "endtime", "early_rises", "late_rises", *FIELDS)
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
    expected = {point_id(c, n, 1.2, 25) for c in core.CORNERS for n in range(core.CODES)}
    require_points(rows, expected)
    nearest = {}
    for row in rows:
        corner, code, vdd, _ = parse_id(row["id"])
        if assess(row, vdd) != "settled":
            raise ValueError(f"{row['id']}: calibration frequency does not qualify")
        rank = (abs(frequency(row) - F_TARGET), code)
        if corner not in nearest or rank < nearest[corner]:
            nearest[corner] = rank
    codes = {corner: nearest[corner][1] for corner in core.CORNERS}
    validate_codes(codes)
    return codes


def extrema(points):
    if points:
        return {"min": min(points, key=lambda p: p["error"]),
                "max": max(points, key=lambda p: p["error"])}
    return None


def grade(rows, codes, bounds=(0.025, 0.012)):
    validate_codes(codes)
    require_points(rows, {point_id(c, n, v, t) for c, n in codes.items()
                          for v, t in product(VDDS, TEMPS)})
    qualified, invalid = [], []
    for row in rows:
        corner, code, vdd, temp = parse_id(row["id"])
        status = assess(row, vdd)
        point = dict(id=row["id"], corner="-".join(corner), code=code, vdd=vdd, temp=temp)
        if status == "settled":
            hz = frequency(row)
            qualified.append(dict(point, error=hz / F_TARGET - 1, mhz=hz / 1e6))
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
        outside = [dict(p, reason="frequency") for p in qualified if abs(p["error"]) > bound]
        failures = invalid + sorted(outside, key=lambda p: -abs(p["error"]))
        result["bounds"][f"{bound:g}"] = {
            "pass": not failures, "failing_points": len(failures),
            "corners_with_a_failure": len({p["corner"] for p in failures}),
            "failures": failures,
        }
    return result


def grid_entries(core_text, codes, ctim=core.CTIM_LENGTH, delays=settling.DELAYS_US):
    validate_codes(codes)
    for corner, code in codes.items():
        for vdd, temp in product(VDDS, TEMPS):
            yield point_id(corner, code, vdd, temp), deck(core_text, corner, code, vdd, temp, ctim, delays)


def calibration_entries(core_text, ctim=core.CTIM_LENGTH, delays=settling.DELAYS_US):
    for corner in core.CORNERS:
        for code in range(core.CODES):
            yield point_id(corner, code, 1.2, 25), deck(core_text, corner, code, ctim=ctim, delays=delays)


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
        p.add_argument("--max-delay-us", type=int, default=settling.DELAYS_US[-1])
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
        delays = settling.delay_schedule(args.max_delay_us)
        write_request(args.work, calibration_entries(args.core.read_text(), args.ctim, delays), args.timeout_s)
    elif args.command == "grid":
        delays = settling.delay_schedule(args.max_delay_us)
        entries = grid_entries(args.core.read_text(), read_codes(args.codes), args.ctim, delays)
        write_request(args.work, entries, args.timeout_s)
    else:
        collect(args.work, args.out)
