"""Five-corner confirmation of the supply-compensated core on the real trim bank.

    python3 confirm.py decks WORK          # WORK/priority and WORK/rest requests
    python3 confirm.py report WORK OUT     # collect whatever completed; csv + summary.json

Grid codes were predicted from an ideal-capacitor screen and are checked
against the calibration points. A subset of the #48 campaign, not a grade.

Every point the two requests attempt is accounted for. A point that was
measured but has no usable interval (no oscillation, too few cycles,
unbracketed, swing below 10/90 %) is reported as invalid with its reason, and a
point whose unit cannot be read is reported the same way: neither is dropped, so
a corner's bounded count can never silently shrink. The 1.20 V / 25 C point of
the held code serves as both a calibration candidate and a grid point, so it is
counted in each.
"""
import json
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import held_code as h

# corner: predicted held code
CODES = {"ss-wcs-typ": 47, "ss-bcs-wcs": 93, "fs-wcs-wcs": 34, "sf-typ-typ": 86, "tt-typ-typ": 86}
CAL_OFFSETS = range(-4, 4)


def points():
    """(priority, corner, code, vdd, temp) for the calibration and grid decks."""
    for name, code in CODES.items():
        corner = tuple(name.split("-"))
        for offset in CAL_OFFSETS:
            if offset:
                yield True, corner, code + offset, 1.2, 25
        for vdd, temp in product(h.VDDS, h.TEMPS):
            first = (vdd != 1.2 and temp in (-40, 25, 125)) or (vdd, temp) == (1.2, 25)
            yield first, corner, code, vdd, temp


def decks(work):
    text = h.BASE_CORE.read_text()
    for label, wanted in (("priority", True), ("rest", False)):
        h.write_request(work / label, [(h.point_id(*p), h.deck(text, *p))
                                       for first, *p in points() if first is wanted])


def collect(work):
    """Rows for the readable units, and id -> (interval or None, reason) for every
    point the requests attempted."""
    rows, state = [], {}
    for label in ("priority", "rest"):
        d = work / label
        entries = json.loads((d / "request.json").read_text())["decks"]
        submitted = (d / "out").is_dir()  # a request that was never submitted has no out/
        for entry in entries:
            name = entry["id"]
            if name in state:
                raise ValueError(f"{name}: duplicate point across the requests")
            if not submitted:
                state[name] = (None, "not_run")
                continue
            try:
                row = h.unit_row(d / "out" / name, name,
                                 h.collector.sha((d / entry["deck"]).read_bytes()), recorded=True)
                status, interval = h.assess(row)
            except (OSError, ValueError, KeyError) as error:
                state[name] = (None, f"unreadable: {str(error)[:200]}")
                continue
            rows.append(row)
            state[name] = (interval, None if interval else status)
    return rows, state


def tally(ids, state):
    """Bounded intervals by key, plus the invalid and never-submitted point ids."""
    bounded, invalid, not_run = {}, [], []
    for key, name in sorted(ids.items(), key=lambda item: item[1]):
        interval, reason = state[name]
        if interval:
            bounded[key] = interval
        elif reason == "not_run":
            not_run.append(name)
        else:
            invalid.append({"id": name, "reason": reason})
    return bounded, invalid, not_run


def corner_summary(name, held, state):
    corner = tuple(name.split("-"))
    cal_ids = {code: h.point_id(corner, code, 1.2, 25) for code in (held + o for o in CAL_OFFSETS)}
    grid_ids = {(vdd, temp): h.point_id(corner, held, vdd, temp)
                for vdd, temp in product(h.VDDS, h.TEMPS)}
    cal, cal_invalid, cal_not_run = tally(cal_ids, state)
    grid, grid_invalid, grid_not_run = tally(grid_ids, state)
    # An attempted candidate without a usable interval could still have been the
    # nearest code, so the selection is unresolved however few candidates remain.
    candidates = h.nearest_candidates(cal) if cal else []
    errors = {k: (i[0] / h.F_TARGET - 1, i[1] / h.F_TARGET - 1) for k, i in grid.items()}
    # Drift from the corner's own 1.2 V / 25 C midpoint: removes the calibration offset.
    mid = {k: (i[0] + i[1]) / 2 for k, i in grid.items()}
    drift = [100 * (f / mid[(1.2, 25)] - 1) for f in mid.values()] if (1.2, 25) in mid else []
    return dict(
        held_code=held,
        calibration_error_pct=100 * (mid[(1.2, 25)] / h.F_TARGET - 1) if drift else None,
        drift_pct=[min(drift), max(drift)] if drift else None,
        nearest_candidates=candidates,
        nearest_resolved=len(candidates) == 1 and not (cal_invalid or cal_not_run),
        target_bracketed=bool(cal) and min(i[1] for i in cal.values()) < h.F_TARGET
        < max(i[0] for i in cal.values()),
        calibration=dict(attempted=len(cal_ids), bounded=len(cal),
                         invalid=cal_invalid, not_run=len(cal_not_run)),
        grid=dict(attempted=len(grid_ids), bounded=len(grid),
                  invalid=grid_invalid, not_run=len(grid_not_run)),
        min=min(([low, *k] for k, (low, _) in errors.items()), default=None),
        max=max(([high, *k] for k, (_, high) in errors.items()), default=None),
        outside_2p5=sum(low > .025 or high < -.025 for low, high in errors.values()),
        straddling_2p5=sum(not (low > .025 or high < -.025) and (high > .025 or low < -.025)
                           for low, high in errors.values()),
        outside_1p2=sum(low > .012 or high < -.012 for low, high in errors.values()))


def report(work, out):
    rows, state = collect(work)
    out.mkdir(parents=True, exist_ok=True)
    h.write_rows(out / "points.csv", [dict(r, evidence="") for r in rows])  # runs: evidence.tar.xz
    corners = {name: corner_summary(name, held, state) for name, held in CODES.items()}
    invalid = sorted(({"id": name, "reason": reason} for name, (interval, reason) in state.items()
                      if not interval and reason != "not_run"), key=lambda item: item["id"])
    summary = dict(status="provisional subset",
                   attempted=len(state),
                   measured=len(rows),
                   bounded=sum(1 for interval, _ in state.values() if interval),
                   invalid=invalid,
                   not_run=sum(1 for _, reason in state.values() if reason == "not_run"),
                   corners=corners)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(corners, indent=1), summary["attempted"], "attempted,", summary["bounded"],
          "bounded,", len(invalid), "invalid,", summary["not_run"], "not run")


if __name__ == "__main__":
    command, work = sys.argv[1], Path(sys.argv[2])
    decks(work) if command == "decks" else report(work, Path(sys.argv[3]))
