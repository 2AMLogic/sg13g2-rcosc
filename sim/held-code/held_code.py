#!/usr/bin/env python3
"""Held-code frequency campaign on the integrated core and trim bank (#48).

Stages, each a `klt sim` deck-list request in its own work directory:

    grid CORE CODES.json W        decks: every corner at its held code over V and T
    collect W OUT.csv             raw crossings from the fleet's unit logs
    grade CSV CODES.json OUT      C5 verdicts against +/-2.5 % and +/-1.2 %

Code selection uses `sim/trim-bank/core_campaign.py` (`range`, `cal`,
`topup`), which reads the committed `design/rcosc_core.spice`.

The bench is `sim/trim-bank/core_campaign.py`'s: the same grouped bank, loads,
model sections, solver settings and `.ic` release. Only the core netlist, the
temperature and the measured window are arguments here.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import core_campaign as core  # noqa: E402

BASE_CORE = ROOT / "design/rcosc_core.spice"
VDDS = (1.08, 1.20, 1.32)
TEMPS = (-40, -15, 0, 25, 55, 85, 105, 125)
F_TARGET = 16e6
EDGES = [f"{edge}{n}" for edge in ("rise", "fall") for n in (10, 20, 30)]
LEVELS = ["vmax", "vmin"]


def point_id(corner, code, vdd, temp):
    return f"{'-'.join(corner)}-{code:03}-{vdd:.2f}-{temp:+04d}"


def parse_id(name):
    m = re.fullmatch(r"(\w+)-(\w+)-(\w+)-(\d+)-([\d.]+)-([+-]\d+)", name)
    return (m[1], m[2], m[3]), int(m[4]), float(m[5]), int(m[6])


def deck(core_text, corner, code, vdd=1.2, temp=25, stop="2.6u", refined=False,
         ctim=core.CTIM_LENGTH):
    """The integrated bench at one point."""
    solver = (
        "reltol=1e-5 abstol=1e-13 vntol=1e-9 chgtol=1e-16"
        if refined
        else "reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15"
    )
    step = "0.05n" if refined else "0.1n"
    half = f"{vdd / 2:g}"
    edges = core.crossings("out", float(half), float(half))
    return f"""* Held-code point {"/".join(corner)}, code {code}, {vdd:g} V, {temp} C
.temp {temp}
.option {solver}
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
set measureprec=12
tran {step} {stop} 0 {step}
{edges}
meas tran vmax MAX v(out) FROM=1u TO=1.9u
meas tran vmin MIN v(out) FROM=1u TO=1.9u
meas tran idd AVG i(vdd) FROM=1u TO=1.9u
quit
.endc
.end
"""


def write_request(work, entries, timeout=300):
    work.mkdir(parents=True, exist_ok=True)
    decks = []
    for name, text in entries:
        (work / f"{name}.spice").write_text(text)
        decks.append({"id": name, "deck": f"{name}.spice", "timeout_s": timeout})
    request = {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": decks,
               # The fleet ends a job at 3600 s; a unit takes about 15 s.
               "batch": {"job_timeout_s": 3600},
               "options": {"max_workers": 16}}
    (work / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{work}: {len(decks)} decks")


def frequency(row):
    return 20 / (float(row["rise30"]) - float(row["rise10"]))


def measure(log, name):
    hit = re.findall(rf"^{name}[ \t]*=[ \t]*(\S+)", log, re.MULTILINE)
    return float(hit[0]) if len(hit) == 1 else None


def collect(work, out):
    """Every deck of the request, with its crossings or an empty cell (no oscillation)."""
    request = json.loads((work / "request.json").read_text())
    rows, missing = [], []
    for entry in request["decks"]:
        name = entry["id"]
        unit = work / "out" / name
        if not (unit / "stdout.bin").exists():
            missing.append(name)
            continue
        stdout = (unit / "stdout.bin").read_bytes()
        log = stdout.decode(errors="replace")
        data = (work / entry["deck"]).read_bytes()
        if (unit / f"{name}.spice").exists() and (unit / f"{name}.spice").read_bytes() != data:
            raise ValueError(f"{name}: executed deck differs from the request")
        if re.search(r"Unknown model type .* - ignored|timestep too small", log, re.I):
            raise ValueError(f"{name}: ngspice diagnostic")
        rows.append({
            "id": name,
            "deck_sha256": hashlib.sha256(data).hexdigest(),
            "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
            **{k: measure(log, k) for k in EDGES + LEVELS + ["idd"]},
        })
    if missing:
        raise ValueError(f"{len(missing)} units not collected, e.g. {missing[:3]}")
    with out.open("w") as stream:
        writer = csv.DictWriter(stream, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{out}: {len(rows)} rows")


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def grade(rows, codes, bounds=(0.025, 0.012)):
    """C5 on a full grid: error against 16 MHz with each corner's code held."""
    expected = {point_id(c, n, v, t) for c, n in codes.items() for v, t in product(VDDS, TEMPS)}
    if {r["id"] for r in rows} != expected or len(rows) != len(expected):
        raise ValueError("grid does not match the held codes")
    points, silent, weak, unsteady = [], [], [], 0.0
    for row in rows:
        corner, code, vdd, temp = parse_id(row["id"])
        if any(not row[k] for k in EDGES):
            silent.append(row["id"])
            continue
        if float(row["vmax"]) < 0.9 * vdd or float(row["vmin"]) > 0.1 * vdd:
            weak.append(row["id"])
        first = float(row["rise20"]) - float(row["rise10"])
        second = float(row["rise30"]) - float(row["rise20"])
        unsteady = max(unsteady, abs(second / first - 1))
        points.append({"error": frequency(row) / F_TARGET - 1, "mhz": frequency(row) / 1e6,
                       "corner": "-".join(corner), "code": code, "vdd": vdd, "temp": temp})

    def extreme(select):
        return {"min": min(select, key=lambda p: p["error"]),
                "max": max(select, key=lambda p: p["error"])}

    result = {
        "points": len(rows),
        "oscillating": len(points),
        "no_oscillation": silent,
        "swing_below_10_90": weak,
        "max_ten_cycle_period_difference": unsteady,
        "extremes": extreme(points),
        "bounds": {},
        "at_1p20v_25c": extreme([p for p in points if p["vdd"] == 1.2 and p["temp"] == 25]),
        "supply_slice_25c": extreme([p for p in points if p["temp"] == 25]),
        "temperature_slice_1p20v": extreme([p for p in points if p["vdd"] == 1.2]),
    }
    for bound in bounds:
        failing = [p for p in points if abs(p["error"]) > bound]
        result["bounds"][f"{bound:g}"] = {
            "pass": not failing and not silent and not weak,
            "failing_points": len(failing) + len(silent),
            "corners_with_a_failure": len({p["corner"] for p in failing}),
            "failures": sorted(failing, key=lambda p: -abs(p["error"])),
        }
    return result


def grid_entries(core_text, codes, vdds=VDDS, temps=TEMPS, ctim=core.CTIM_LENGTH):
    for corner, code in codes.items():
        for vdd, temp in product(vdds, temps):
            yield point_id(corner, code, vdd, temp), deck(
                core_text, corner, code, vdd, temp, ctim=ctim)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    g = sub.add_parser("grid")
    g.add_argument("core", type=Path)
    g.add_argument("codes", type=Path, help="JSON {mos-res-cap: code}")
    g.add_argument("work", type=Path)
    g.add_argument("--ctim", default=core.CTIM_LENGTH)
    c = sub.add_parser("collect")
    c.add_argument("work", type=Path)
    c.add_argument("out", type=Path)
    r = sub.add_parser("grade")
    r.add_argument("rows", type=Path)
    r.add_argument("codes", type=Path)
    r.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "grade":
        codes = {tuple(k.split("-")): v for k, v in json.loads(args.codes.read_text()).items()}
        result = grade(read(args.rows), codes)
        args.out.write_text(json.dumps(result, indent=1) + "\n")
        for bound, v in result["bounds"].items():
            print(bound, "PASS" if v["pass"] else "FAIL", v["failing_points"])
        print(json.dumps(result["extremes"]))
    elif args.command == "grid":
        codes = {tuple(k.split("-")): v for k, v in json.loads(args.codes.read_text()).items()}
        write_request(args.work, grid_entries(args.core.read_text(), codes, ctim=args.ctim))
    else:
        collect(args.work, args.out)
