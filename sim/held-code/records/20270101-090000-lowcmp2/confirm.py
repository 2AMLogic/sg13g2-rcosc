"""Real-bank check of the core with a two-stage low comparator (#48). A subset, not a grade.

    python3 confirm.py decks WORK          # WORK/first, limiting, repeat: request.json and decks
    python3 confirm.py report WORK OUT     # OUT/points.csv and OUT/summary.json

Three independent requests, each one wait for the batch fleet: `first` holds
seven corners chosen before the 45-corner screen of this core had run,
`limiting` the corner that screen then found highest, and `repeat` asks again
for one corner of `first` whose points the fleet never ran. Per corner a
request holds:

* a window of calibration candidates at 1.20 V / 25 C, and
* six limiting points (1.08 and 1.32 V at -40, 25 and 125 C) at each of three
  codes around the window's centre, run before the calibration is known.

`report` selects, per corner, the code whose steady-state interval is nearest
16 MHz in the window, and only when that choice is resolved: every candidate
measured, exactly one possible winner, intervals on both sides of the target
and the winner not at the window's edge. The calibration over codes 0-255 is
not run, so the selection is "nearest in the window". A held result requires
at least one bounded limiting point at that code. Only a complete sweep can
be called inside a bound. The report separates scheduled codes from actual
runs and retains the IDs of missing points, including at unselected codes.

Separately, `drift_at_limiting_codes` gives, for each of the three codes whose
seven points all measured, the frequency of the six limiting points relative to
that code's own 1.20 V / 25 C point. It is a drift at a code that need not be
the calibrated one, not an error against 16 MHz.
"""
import json
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import held_code as h

# corner: (centre, half width) of the calibration window. The centre is predicted
# from the capacitance the ideal-capacitor screen trimmed to; the two ff corners
# have no earlier real-bank code to anchor that prediction, so theirs are wider.
CENTRES = {"tt-typ-typ": (83, 5), "ss-wcs-typ": (46, 5), "ss-bcs-wcs": (96, 5),
           "fs-wcs-wcs": (32, 5), "sf-typ-typ": (83, 5), "ff-wcs-typ": (50, 7),
           "ff-bcs-bcs": (164, 9), "fs-bcs-bcs": (161, 9)}
# request (a directory under WORK): its corners. A request that was not run, or not
# run to the end, leaves its points "not_run".
REQUESTS = {"first": tuple(CENTRES)[:7], "limiting": ("fs-bcs-bcs",), "repeat": ("ss-bcs-wcs",)}
GRID_OFFSETS = (-1, 0, 1)
LIMITING = tuple(product((1.08, 1.32), (-40, 25, 125)))
BOUNDS = (0.025, 0.012)


def window(name):
    centre, half = CENTRES[name]
    return range(centre - half, centre + half + 1)


def grid_codes(name):
    return [CENTRES[name][0] + offset for offset in GRID_OFFSETS]


def cal_ids(name):
    corner = tuple(name.split("-"))
    return {code: h.point_id(corner, code, 1.2, 25) for code in window(name)}


def grid_ids(name, code):
    """The six limiting points, plus the calibration point of the same code."""
    corner = tuple(name.split("-"))
    return {(vdd, temp): h.point_id(corner, code, vdd, temp) for vdd, temp in ((1.2, 25), *LIMITING)}


def attempted(request):
    ids = []
    for name in REQUESTS[request]:
        ids += cal_ids(name).values()
        ids += [point for code in grid_codes(name) for key, point in grid_ids(name, code).items()
                if key != (1.2, 25)]
    if len(set(ids)) != len(ids):
        raise ValueError("a point is attempted twice")
    return ids


def decks(work):
    text = h.BASE_CORE.read_text()
    for request in REQUESTS:
        h.write_request(work / request,
                        [(name, h.deck(text, *h.parse_id(name))) for name in attempted(request)])


def read_state(top):
    """Merge requests by point ID and submitted deck, filling only unrun units."""
    state, digests = {}, {}
    for request in REQUESTS:
        work = top / request
        entries = json.loads((work / "request.json").read_text())["decks"]
        if [entry["id"] for entry in entries] != attempted(request):
            raise ValueError("the request does not match the points this script attempts")
        for entry in entries:
            name = entry["id"]
            # The first submission fixes the circuit even when no worker ran it.
            digest = h.collector.sha((work / entry["deck"]).read_bytes())
            if digests.setdefault(name, digest) != digest:
                raise ValueError(f"{name}: repeat deck differs from the original submission")
            if name not in state or state[name][2] == "not_run":
                state[name] = read_unit(work, name, digest)
    return state


def read_unit(work, name, digest):
    """Return (row, interval, reason), distinguishing missing and invalid units."""
    unit = work / "out" / name
    if not unit.is_dir():
        return None, None, "not_run"
    try:
        row = h.unit_row(unit, name, digest, recorded=True)
        status, interval = h.assess(row)
    except (OSError, ValueError, KeyError) as error:
        # The reason must not depend on where the archive was unpacked.
        return None, None, f"unreadable: {str(error).replace(str(work), '.')[:200]}"
    return row, interval, None if interval else status


def tally(ids, state):
    """Bounded intervals by key, plus the invalid point ids."""
    bounded, invalid = {}, []
    for key, name in sorted(ids.items(), key=lambda item: item[1]):
        _, interval, reason = state[name]
        if interval:
            bounded[key] = interval
        else:
            invalid.append({"id": name, "reason": reason})
    return bounded, invalid


def selection(name, state):
    """The window's calibration evidence and, when resolved, the code to hold."""
    cal, invalid = tally(cal_ids(name), state)
    candidates = h.nearest_candidates(cal) if cal else []
    bracketed = bool(cal) and (min(high for _, high in cal.values()) < h.F_TARGET
                               < max(low for low, _ in cal.values()))
    codes = window(name)
    resolved = (len(candidates) == 1 and not invalid and bracketed
                and codes[0] < candidates[0] < codes[-1])
    return dict(window=[codes[0], codes[-1]], attempted=len(codes), bounded=len(cal),
                invalid=invalid, nearest_candidates=candidates, target_bracketed=bracketed,
                resolved=resolved, held_code=candidates[0] if resolved else None), cal


def drift(name, state):
    """Per limiting-point code with all seven points measured: the extremes of the six
    limiting points relative to the same code's 1.20 V / 25 C interval."""
    result = {}
    for code in grid_codes(name):
        grid, invalid = tally(grid_ids(name, code), state)
        if invalid:
            continue
        ref_low, ref_high = grid.pop((1.2, 25))
        spans = {k: (low / ref_high - 1, high / ref_low - 1) for k, (low, high) in grid.items()}
        result[str(code)] = dict(
            error_at_1p20v_25c=[ref_low / h.F_TARGET - 1, ref_high / h.F_TARGET - 1],
            min=min([low, *k] for k, (low, _) in spans.items()),
            max=max([high, *k] for k, (_, high) in spans.items()))
    return result


def limiting_coverage(name, code, state):
    """Count off-nominal units only. A run can be invalid or lack an interval."""
    ids = grid_ids(name, code)
    points = [ids[key] for key in LIMITING]
    missing = sorted(point for point in points if state[point][2] == "not_run")
    return dict(attempted=len(points), run=len(points) - len(missing),
                bounded=sum(state[point][1] is not None for point in points), missing_ids=missing)


def corner_summary(name, state):
    chosen, cal = selection(name, state)
    coverage = {code: limiting_coverage(name, code, state) for code in grid_codes(name)}
    result = dict(calibration=chosen, limiting_points_planned_at_codes=list(coverage),
                  limiting_points_run_at_codes=[code for code, counts in coverage.items() if counts["run"]],
                  limiting_points_by_code=coverage,
                  drift_at_limiting_codes=drift(name, state))
    held = chosen["held_code"]
    if held not in coverage or not coverage[held]["bounded"]:
        return dict(result, held=None)
    ids = grid_ids(name, held)
    grid, invalid = tally(ids, state)
    errors = {k: (low / h.F_TARGET - 1, high / h.F_TARGET - 1) for k, (low, high) in grid.items()}
    outcome = dict(attempted=len(ids), bounded=len(grid), invalid=invalid,
                   calibration_error=[f / h.F_TARGET - 1 for f in cal[held]],
                   min=min([low, *k] for k, (low, _) in errors.items()),
                   max=max([high, *k] for k, (_, high) in errors.items()))
    for bound in BOUNDS:
        outside = sum(low > bound or high < -bound for low, high in errors.values())
        straddling = sum(not (low > bound or high < -bound) and (high > bound or low < -bound)
                         for low, high in errors.values())
        # Inside only when each of the seven points has an interval wholly inside.
        outcome[f"{bound:g}"] = dict(outside=outside, straddling=straddling,
                                     all_7_inside=len(grid) == len(ids) and not outside and not straddling)
    return dict(result, held=outcome)


def report(work, out):
    state = read_state(work)
    corners = {name: corner_summary(name, state) for name in CENTRES}
    used = {point for name in CENTRES for point in cal_ids(name).values()}
    for name, corner in corners.items():
        held = corner["calibration"]["held_code"]
        if held in grid_codes(name):
            used.update(grid_ids(name, held).values())
    rows = [row for row, _, _ in state.values() if row]
    out.mkdir(parents=True, exist_ok=True)
    h.write_rows(out / "points.csv", [dict(r, evidence="") for r in sorted(rows, key=lambda r: r["id"])])
    invalid = sorted(({"id": name, "reason": reason} for name, (_, interval, reason) in state.items()
                      if not interval and reason != "not_run"), key=lambda item: item["id"])
    unused = [name for name in state if name not in used]
    summary = dict(status="provisional subset", attempted=len(state), measured=len(rows),
                   bounded=sum(1 for _, interval, _ in state.values() if interval), invalid=invalid,
                   not_run=sum(1 for _, _, reason in state.values() if reason == "not_run"),
                   at_codes_not_held=dict(attempted=len(unused),
                                          bounded=sum(1 for name in unused if state[name][1])),
                   corners_without_a_result=sorted(n for n, c in corners.items() if not c["held"]),
                   corners=corners)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(summary["attempted"], "attempted,", summary["bounded"], "bounded,", len(invalid),
          "invalid,", summary["not_run"], "not run", file=sys.stderr)


if __name__ == "__main__":
    command, work = sys.argv[1], Path(sys.argv[2])
    if command == "decks":
        decks(work)
    elif command == "report":
        report(work, Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
