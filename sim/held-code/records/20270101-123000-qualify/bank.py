"""Real-bank held-code check at corners the earlier checks left without a result (#48).

    python3 bank.py cal WORK             # WORK/cal: a window of codes per corner at 1.20 V / 25 C
    python3 bank.py known WORK           # WORK/known: the grid of corners calibrated earlier
    python3 bank.py grid WORK CORNER...  # WORK/grid-CORNER: the other 23 points at each code that can win
    python3 bank.py report WORK QUALIFY OUT   # OUT/bank-cal.csv, bank-grid.csv, bank-summary.json

A subset, not the C5 campaign: the calibration is a window of codes, not all
256, and the corners are the ones named in WINDOWS and KNOWN. A code is held
only when the window brackets 16 MHz and the winner is not at its edge. Where
the intervals leave two codes able to win, the report grades each separately
and lists missing points even if only one code's grid was requested.

QUALIFY is the finished request of `qualify.py decks`: it holds the fs/bcs/bcs
points that were units of the qualification.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import held_code as h
import qualify

# corner: the window of calibration codes. Centres come from the capacitance the
# ideal-capacitor screen of record 20270101-090000-lowcmp2 trimmed to, fitted to
# the four codes the earlier real-bank check found; the windows are wide because
# that fit was up to six steps off.
WINDOWS = {"ss-wcs-wcs": range(24, 41), "ss-wcs-typ": range(42, 57), "tt-typ-typ": range(76, 91)}
# fs/bcs/bcs was calibrated over codes 152-170 in record 20270101-090000-lowcmp2,
# which could not tell 155 from 156. Seven of each code's 24 points are units of
# qualify.py (six limiting points, and the hold unit at 1.20 V / 25 C); the grid
# here adds the other 17.
KNOWN = {"fs-bcs-bcs": (155, 156)}
BOUNDS = (0.025, 0.012)
# design/rcosc_core.spice as named in record.md. Every submitted deck must hold it.
CORE_SHA256 = "d6f2a5c9850a79bd7b43b2865a2260bb22df6442381f5ae0803aadb30fade023"
CAL = (1.2, 25)


def qualified_ids():
    """Points that the qualification request of this record already measures."""
    plan = qualify.load_plan(Path(__file__).resolve().parent / qualify.PLAN)
    return ({qualify.name_of(*point[:4]) for point in plan["points"]}
            | {qualify.name_of(*point) for point in plan["limiting"]})


def corner_of(name):
    return tuple(name.split("-"))


def cal_entries(core_text):
    for name, codes in WINDOWS.items():
        for code in codes:
            yield h.point_id(corner_of(name), code, *CAL), h.deck(core_text, corner_of(name), code)


def collected(work):
    """Rows of one request, or None if it was never made. A unit the fleet did not
    return, or returned without a usable transcript, or whose deck is not this
    campaign's, is listed with the reason."""
    if not (work / "request.json").exists():
        return None, {}
    request = json.loads((work / "request.json").read_text())
    reported = h.reported_decks(work)
    rows, missing = [], {}
    for entry in request["decks"]:
        name = entry["id"]
        unit = work / "out" / name
        if not (unit / "unit.json").exists():
            missing[name] = "not_run"
            continue
        try:
            deck = (work / entry["deck"]).read_bytes()
            digest = h.collector.sha(deck)
            h.check_campaign(name, deck, h.deck(h.CORE_MARK, *h.parse_id(name)), CORE_SHA256, reported)
            row = h.unit_row(unit, name, digest)
            problems = h.steady.replay_problems(json.loads(row["evidence"]), deck.decode())
            if problems:
                raise ValueError("; ".join(problems))
            rows.append(row)
        except (OSError, ValueError, KeyError) as error:
            # The reason must not depend on where the archive was unpacked.
            missing[name] = str(error).replace(str(work), ".")[:200]
    return rows, missing


def selection(rows):
    """Per corner: the codes that can be nearest, and the held code if there is one."""
    table = {}
    for name, codes in WINDOWS.items():
        intervals, invalid = {}, []
        wanted = {h.point_id(corner_of(name), code, *CAL): code for code in codes}
        for row in rows:
            if row["id"] in wanted:
                status, interval = h.assess(row)
                if interval:
                    intervals[wanted[row["id"]]] = interval
                else:
                    invalid.append({"id": row["id"], "reason": status})
        missing = sorted(set(wanted.values()) - set(intervals) - {h.parse_id(i["id"])[1] for i in invalid})
        candidates = h.nearest_candidates(intervals) if not invalid and not missing else []
        bracketed = bool(intervals) and (min(high for _, high in intervals.values()) < h.F_TARGET
                                         < max(low for low, _ in intervals.values()))
        interior = bool(candidates) and codes[0] < candidates[0] and candidates[-1] < codes[-1]
        usable = bracketed and interior
        table[name] = dict(
            window=[codes[0], codes[-1]], bounded=len(intervals), invalid=invalid, not_run=missing,
            target_bracketed=bracketed, nearest_candidates=candidates,
            held_code=candidates[0] if usable and len(candidates) == 1 else None,
            grid_codes=candidates if usable else [],
            distance_khz={str(code): [round(x / 1e3, 4) for x in sorted(
                (0.0 if low <= h.F_TARGET <= high else min(abs(low - h.F_TARGET), abs(high - h.F_TARGET)),
                 max(abs(low - h.F_TARGET), abs(high - h.F_TARGET))))]
                for code, (low, high) in sorted(intervals.items()) if code in candidates})
    return table


def grid_ids(name, code):
    return [h.point_id(corner_of(name), code, vdd, temp)
            for vdd in h.VDDS for temp in h.TEMPS]


def grid_entries(core_text, entry, name):
    for code in entry["grid_codes"]:
        for point in grid_ids(name, code):
            if h.parse_id(point)[2:] != CAL:
                yield point, h.deck(core_text, *h.parse_id(point))


def known_entries(core_text):
    measured = qualified_ids()
    for name, codes in KNOWN.items():
        for code in codes:
            for point in grid_ids(name, code):
                if point not in measured:
                    yield point, h.deck(core_text, *h.parse_id(point))


def grade(name, code, rows):
    """All 24 points of one corner at one code against both bounds."""
    table = {row["id"]: row for row in rows}
    points, invalid, not_run = [], [], []
    expected = grid_ids(name, code)
    for point in expected:
        if point not in table:
            not_run.append(point)
            continue
        status, interval = h.assess(table[point])
        _, _, vdd, temp = h.parse_id(point)
        if interval:
            points.append(dict(id=point, vdd=vdd, temp=temp, status=status,
                               error_low=interval[0] / h.F_TARGET - 1,
                               error_high=interval[1] / h.F_TARGET - 1))
        else:
            invalid.append({"id": point, "reason": status})
    result = dict(code=code, expected=len(expected), bounded=len(points), invalid=invalid, not_run=not_run)
    centre = [p for p in points if (p["vdd"], p["temp"]) == CAL]
    if centre:
        result["calibration"] = [centre[0]["error_low"], centre[0]["error_high"]]
    if points:
        result["min"] = min(points, key=lambda p: p["error_low"])
        result["max"] = max(points, key=lambda p: p["error_high"])
        result["too_wide"] = sum(p["status"] == "too_wide" for p in points)
    for bound in BOUNDS:
        outside = [p["id"] for p in points if p["error_low"] > bound or p["error_high"] < -bound]
        straddling = [p["id"] for p in points if p["id"] not in outside
                      and (p["error_high"] > bound or p["error_low"] < -bound)]
        result[f"{bound:g}"] = dict(outside=outside, straddling=straddling,
                                    all_24_inside=len(points) == len(expected) and not outside and not straddling)
    return result


def qualified_rows(work):
    """One row per point from the qualification request, and what has none or is in doubt.

    Copies of a point must agree. Decks of two revisions read at different times
    and need not, and then neither copy is used.
    """
    found = qualify.collect(work, CORE_SHA256)[2]
    missing = {unit: reason for unit, reason in
               (found["failed"] | dict.fromkeys(found["not_run"], "not_run")).items()
               if unit.removeprefix("hold-").startswith(tuple(KNOWN))}
    rows, conflicts = {}, {}
    for row in found["rows"]:
        if rows.setdefault(row["id"], row)["evidence"] != row["evidence"]:
            conflicts[row["id"]] = "two units of this point disagree"
    return [row for name, row in rows.items() if name not in conflicts], missing | conflicts


def write_rows(path, rows):
    # Every run of every bisection is in the archive's transcripts.
    h.write_rows(path, [dict(row, evidence="") for row in sorted(rows, key=lambda r: r["id"])])


def report(work, qualified_work, out):
    cal, cal_missing = collected(work / "cal")
    known, known_missing = collected(work / "known")
    chosen = selection(cal)
    grid, grid_missing, requested = [], {}, []
    for name in WINDOWS:
        rows, missing = collected(work / f"grid-{name}")
        if rows is not None:
            requested.append(name)
            grid += rows
            grid_missing.update(missing)
    out.mkdir(parents=True, exist_ok=True)
    write_rows(out / "bank-cal.csv", cal)
    write_rows(out / "bank-grid.csv", grid + (known or []))
    corners = {}
    for name, entry in chosen.items():
        grades = [grade(name, code, cal + grid) for code in entry["grid_codes"]]
        corners[name] = dict(calibration=entry, conditional=len(entry["grid_codes"]) > 1, held=grades)
    qualified, unqualified = qualified_rows(qualified_work)
    known_missing.update(unqualified)
    for name, codes in KNOWN.items():
        corners[name] = dict(
            calibration=dict(source="record 20270101-090000-lowcmp2, window 152-170",
                             nearest_candidates=list(codes), held_code=None, grid_codes=list(codes)),
            conditional=True, held=[grade(name, code, qualified + (known or [])) for code in codes])
    summary = dict(status="provisional subset", calibration_units_without_a_row=cal_missing,
                   grid_requested_for=requested, grid_units_without_a_row=grid_missing,
                   known_requested=known is not None, known_units_without_a_row=known_missing,
                   corners=corners)
    (out / "bank-summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    for name, corner in corners.items():
        print(name, corner["calibration"]["nearest_candidates"],
              [(g["code"], g["bounded"], g.get("min", {}).get("error_low"), g.get("max", {}).get("error_high"))
               for g in corner["held"]], file=sys.stderr)


if __name__ == "__main__":
    command, work = sys.argv[1], Path(sys.argv[2])
    text = h.BASE_CORE.read_text()
    if command == "cal":
        h.write_request(work / "cal", cal_entries(text))
    elif command == "known":
        h.write_request(work / "known", known_entries(text))
    elif command == "grid":
        rows, _ = collected(work / "cal")
        chosen = selection(rows)
        for name in sys.argv[3:]:
            if not chosen[name]["grid_codes"]:
                raise SystemExit(f"{name}: the calibration window does not resolve a code to hold")
            h.write_request(work / f"grid-{name}", grid_entries(text, chosen[name], name))
    elif command == "report":
        report(work, Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        raise SystemExit(__doc__)
