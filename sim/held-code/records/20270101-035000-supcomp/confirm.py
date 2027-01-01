"""Five-corner confirmation of the supply-compensated core on the real trim bank.

    python3 confirm.py decks WORK          # WORK/priority and WORK/rest requests
    python3 confirm.py report WORK OUT     # collect whatever completed; csv + summary.json

Grid codes were predicted from an ideal-capacitor screen and are checked
against the calibration points. A subset of the #48 campaign, not a grade.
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


def report(work, out):
    rows, missing, not_run = [], [], 0
    for label in ("priority", "rest"):
        d = work / label
        entries = json.loads((d / "request.json").read_text())["decks"]
        if not (d / "out").is_dir():  # request never submitted
            not_run += len(entries)
            continue
        for entry in entries:
            name = entry["id"]
            try:
                digest = h.collector.sha((d / entry["deck"]).read_bytes())
                rows.append(h.unit_row(d / "out" / name, name, digest))
            except (OSError, ValueError, KeyError) as error:
                missing.append({"id": name, "reason": str(error)[:200]})
    out.mkdir(parents=True, exist_ok=True)
    h.write_rows(out / "points.csv", [dict(r, evidence="") for r in rows])  # runs: evidence.tar.xz
    table = {}
    for row in rows:
        status, interval = h.assess(row)
        corner, code, vdd, temp = h.parse_id(row["id"])
        table[("-".join(corner), code, vdd, temp)] = (status, interval)
    corners = {}
    for name, held in CODES.items():
        cal = {code: i for (c, code, v, t), (_, i) in table.items()
               if c == name and (v, t) == (1.2, 25) and i}
        grid = [(v, t, i[0] / h.F_TARGET - 1, i[1] / h.F_TARGET - 1)
                for (c, code, v, t), (_, i) in table.items() if c == name and code == held and i]
        # Drift from the corner's own 1.2 V / 25 C midpoint: removes the calibration offset.
        mid = {(v, t): (i[0] + i[1]) / 2 for (c, code, v, t), (_, i) in table.items()
               if c == name and code == held and i}
        drift = [100 * (f / mid[(1.2, 25)] - 1) for f in mid.values()] if (1.2, 25) in mid else []
        corners[name] = dict(
            calibration_error_pct=100 * (mid[(1.2, 25)] / h.F_TARGET - 1) if drift else None,
            drift_pct=[min(drift), max(drift)] if drift else None,
            held_code=held,
            nearest_candidates=h.nearest_candidates(cal) if cal else [],
            target_bracketed=bool(cal) and min(i[1] for i in cal.values()) < h.F_TARGET
            < max(i[0] for i in cal.values()),
            grid_points=len(grid),
            min=min(([g[2], g[0], g[1]] for g in grid), default=None),
            max=max(([g[3], g[0], g[1]] for g in grid), default=None),
            outside_2p5=sum(g[2] > .025 or g[3] < -.025 for g in grid),
            straddling_2p5=sum(not (g[2] > .025 or g[3] < -.025) and (g[3] > .025 or g[2] < -.025) for g in grid),
            outside_1p2=sum(g[2] > .012 or g[3] < -.012 for g in grid))
    summary = dict(status="provisional subset", rows=len(rows), missing=missing, not_run=not_run, corners=corners)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(corners, indent=1), len(rows), "rows,", len(missing), "missing,", not_run, "not run")


if __name__ == "__main__":
    command, work = sys.argv[1], Path(sys.argv[2])
    decks(work) if command == "decks" else report(work, Path(sys.argv[3]))
