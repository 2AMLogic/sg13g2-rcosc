"""Recompute every figure of this record from the archives beside it.

    python3 replay.py            # check summary.json
    python3 replay.py --write    # rewrite it

The calibration is collected again from its archive and, at each corner it
completed, the nearest and possible codes are recomputed over all 256 and
compared with the six-code window's. Every archived unit must match a successful
entry of `reports.json.xz` from a worker with the pinned PDK. The tight repeats
must overlap the calibration, and the grid's trim points what the two allow
together; at a corner without calibration the repeats must overlap the grid. The
grid must reproduce the grade at both bounds with the codes
the window named (`window-codes-revised.json`), as the previous record graded
them, because the calibration is three corners short of all 45.
"""

import json
import lzma
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import balance as b


def compact(out):
    """grade() without the long lists of points, which replay from the archive."""
    bounds = {k: dict(v, misses=len(v["misses"]), straddling=len(v["straddling"])) for k, v in out["bounds"].items()}
    return dict(out, bounds=bounds, missing=len(out["missing"]), swing_not_verified=len(out["swing_not_verified"]))


def check_fleet(stage, report, units, planned):
    """Match every archived unit to its fleet result, and name the decks that returned nothing."""
    wanted = [b.unit_id(*unit) for unit in planned]
    entries = {row["id"]: row for row in report["units"]}
    if len(entries) != len(report["units"]) or report["decks"] != len(wanted):
        raise ValueError(f"{stage}: the fleet report repeats a unit or is of another request")
    if odd := sorted(set(entries) ^ set(units)):
        raise ValueError(f"{stage}: {odd[0]} is not in both the archive and the fleet report ({len(odd)} such)")
    stamp = b.h.collector.WORKER_PDK["stamp_sha256"]
    for name, unit in units.items():
        row = entries[name]
        if row["status"] != "pass" or row["exit_code"] != 0 or row["timed_out"] is not False or row["diagnostics"]:
            raise ValueError(f"{stage}: {name} did not succeed on the fleet")
        if row["worker_pdk"] != stamp:
            raise ValueError(f"{stage}: {name} ran on another worker PDK")
        for key in ("deck_sha256", "stdout_sha256"):
            if row[key] != unit[key]:
                raise ValueError(f"{stage}: {name}: {key} differs between the archive and the fleet report")
    return dict(decks=len(wanted), returned=len(units), missing=[name for name in wanted if name not in units])


def check_trims(calibration, repeats, grid, codes):
    """Measurements of one trim point must agree: calibration, tight repeat and grid.

    Where the calibration is missing, the repeat is compared with the grid. Trim
    points with neither a calibration nor a repeat are returned as unchecked.
    """
    allowed, calibrated, fallback, unchecked = {}, {}, [], []
    for corner, possible in codes.items():
        for code in possible:
            name = b.h.point_id(corner, code, 1.2, 25)
            if name in calibration:
                allowed[name] = calibration[name]
                if name in repeats:
                    low, high = b.overlap(name, calibration[name], repeats[name])
                    allowed[name] = dict(repeats[name], f_low=low, f_high=high,
                                         f_hz=min(high, max(low, repeats[name]["f_hz"])))
                calibrated.setdefault(corner, []).append(code)
            elif name in repeats:
                b.overlap(name, grid[name], repeats[name])
                fallback.append(name)
            else:
                unchecked.append(name)
    b.check_trim(grid, calibrated, allowed)
    return dict(repeats_against_calibration=sum(name in repeats for name in allowed),
                grid_against_calibration=sum(name in grid for name in allowed),
                repeats_against_grid=fallback, unchecked=unchecked)


def by_corner(calibration):
    """Nearest and possible codes over all 256, for the corners the calibration completed."""
    nearest, possible, incomplete = {}, {}, []
    for corner in b.core.CORNERS:
        table = {k: calibration.get(b.h.point_id(corner, k, 1.2, 25)) for k in range(b.core.CODES)}
        if not all(table.values()):
            incomplete.append("-".join(corner))
            continue
        nearest[corner] = min(table, key=lambda k: (abs(table[k]["f_hz"] - b.h.F_TARGET), k))
        possible[corner] = b.h.nearest_candidates({k: (r["f_low"], r["f_high"]) for k, r in table.items()})
    return nearest, possible, incomplete


def corner_table(calibration, grid, nearest, possible, repeats):
    """One row per corner: the trim point of each code that can be nearest."""
    table = {}
    for corner in b.core.CORNERS:
        rows = []
        for code in possible[corner]:
            name = b.h.point_id(corner, code, 1.2, 25)
            cal, rep = calibration.get(name), repeats.get(name)
            if cal is None:  # not calibrated over all codes: the grid's own trim point
                cal = grid.get(name)
                if cal is None:
                    continue
            row = dict(code=code, trim_hz=cal["f_hz"], trim_low=cal["f_low"], trim_high=cal["f_high"],
                       error=cal["f_hz"] / b.h.F_TARGET - 1, source="calibration" if name in calibration else "grid")
            if rep:
                row.update(repeat_hz=rep["f_hz"], repeat_low=rep["f_low"], repeat_high=rep["f_high"],
                           repeat_minus_calibration_ppm=(rep["f_hz"] - cal["f_hz"]) / b.h.F_TARGET * 1e6)
            rows.append(row)
        table["-".join(corner)] = dict(nearest=nearest.get(corner), possible=possible[corner], trim=rows)
    return table


def held_table(rows, possible):
    """One row per corner and candidate: the lowest and highest held error of its 24 points."""
    table = {}
    for corner, codes in possible.items():
        for code in codes:
            s = b.screen(rows, corner, code)
            table[f"{'-'.join(corner)}-{code:03}"] = dict(
                corner="-".join(corner), code=code, missing=s["missing"], weak=s["weak"],
                min=min(s["points"], key=lambda p: p["error"]) if s["points"] else None,
                max=max(s["points"], key=lambda p: p["error"]) if s["points"] else None,
                verdicts={k: v["verdict"] for k, v in s["bounds"].items()},
                misses_012=s["bounds"]["0.012"]["misses"], straddling_012=s["bounds"]["0.012"]["straddling"])
    return table


def calibration_summary(calibration, nearest, possible):
    """Coverage, the steps between codes, the interval widths and the trim residuals."""
    rows = list(calibration.values())
    steps, residuals = [], {}
    for corner in possible:
        table = {c: calibration[b.h.point_id(corner, c, 1.2, 25)] for c in range(b.core.CODES)}
        steps += [table[c]["f_hz"] - table[c + 1]["f_hz"] for c in range(b.core.CODES - 1)]
        residuals["-".join(corner)] = table[nearest[corner]]["f_hz"] / b.h.F_TARGET - 1
    return dict(
        points=len(rows), swing=all(r["swing"] for r in rows), monotone=all(s > 0 for s in steps),
        smallest_step_hz=min(steps), largest_step_hz=max(steps),
        widest_half_ppm=max((r["f_high"] - r["f_low"]) / 2 / b.h.F_TARGET for r in rows) * 1e6,
        narrowest_half_ppm=min((r["f_high"] - r["f_low"]) / 2 / b.h.F_TARGET for r in rows) * 1e6,
        highest_mhz=max(rows, key=lambda r: r["f_hz"])["f_hz"] / 1e6,
        lowest_mhz=min(rows, key=lambda r: r["f_hz"])["f_hz"] / 1e6,
        trim_residual=dict(min=min(residuals.items(), key=lambda kv: kv[1]),
                           max=max(residuals.items(), key=lambda kv: kv[1])))


def core_result(name, core_path, curves, swing, reports):
    """Reproduce the grade of one core from its archives, and compare with the stored file."""
    text = (HERE / core_path).read_text()
    same = b.identity(text, curves, swing)
    window = {tuple(c.split("-")): v for c, v in json.loads((HERE / f"window-codes-{name}.json").read_text()).items()}
    runs = b.check_decks(b.load_runs(HERE / f"calibration-{name}.jsonl.xz"), b.calibration_units(), text, curves, swing)
    fleet = dict(calibration=check_fleet("calibration", reports[f"{name}/cal"], runs, b.calibration_units()))
    calibration = b.evidence(b.points(runs, curves))
    nearest, possible, incomplete = by_corner(calibration)
    confirmed = all(possible[c] == window[c] for c in possible)
    grid_runs = b.check_decks(b.load_runs(HERE / f"grid-{name}.jsonl.xz"), b.grid_units(window), text, curves, swing)
    fleet["grid"] = check_fleet("grid", reports[f"{name}/grid-all"], grid_runs, b.grid_units(window))
    grid = b.points(grid_runs, curves)
    over_all_codes = {"-".join(c): k for c, k in nearest.items()}
    for c in window:  # a corner the calibration did not complete: the grid's own trim point names the nearest
        if c not in nearest:
            nearest[c] = min(window[c], key=lambda k: (abs(grid[b.h.point_id(c, k, 1.2, 25)]["f_hz"] - b.h.F_TARGET), k))
    tight = b.check_decks(b.load_runs(HERE / f"ties-{name}.jsonl.xz"), b.tie_units(window), text, curves, swing, tight=True)
    fleet["ties"] = check_fleet("ties", reports[f"{name}/ties"], tight, b.tie_units(window))
    repeats = b.points(tight, curves)
    trims = check_trims(calibration, repeats, grid, window)
    out = dict(identity=same, **b.grade(grid, window))
    if not out["missing"]:
        out["effects"] = b.effects(grid, window)
    out = json.loads(json.dumps(out))
    if out != json.loads((HERE / f"grade-{name}.json").read_text()):
        raise ValueError(f"grade-{name}.json does not replay")
    corners = corner_table(calibration, grid, nearest, window, repeats)
    diffs = [r["repeat_minus_calibration_ppm"] for k in corners.values() for r in k["trim"]
             if "repeat_minus_calibration_ppm" in r]
    result = dict(
        identity=same, fleet=fleet, trim_checks=trims, calibration_decks=len(runs),
        calibration=calibration_summary(calibration, nearest, possible),
        calibration_incomplete=incomplete, window_confirmed=confirmed,
        nearest_over_all_codes=over_all_codes,
        open_after_calibration=sorted("-".join(c) for c, k in possible.items() if len(k) > 1),
        open_by_window=sorted("-".join(c) for c, k in window.items() if len(k) > 1),
        repeats=dict(points=len(repeats), compared=len(diffs),
                     ppm=dict(min=min(diffs), max=max(diffs)),
                     half_ppm=dict(min=min((r["f_high"] - r["f_hz"]) / b.h.F_TARGET * 1e6 for r in repeats.values()),
                                   max=max((r["f_high"] - r["f_hz"]) / b.h.F_TARGET * 1e6 for r in repeats.values()))),
        codes=corners, grid=compact(out), held=held_table(grid, window), effects=out.get("effects"))
    # Tuples become lists on disk; compare like with like.
    return json.loads(json.dumps(result))


def summary():
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(HERE / "leak.tar.xz") as archive:
            archive.extractall(tmp, filter="data")
        curves = b.load_curves(Path(tmp) / "leak")
        reports = json.loads(lzma.decompress((HERE / "reports.json.xz").read_bytes()))
        return {name: core_result(name, core, curves, b.SWING[name], reports) for name, core in CORES
                if (HERE / f"grid-{name}.jsonl.xz").exists()}


CORES = (("revised", "core-revised.spice"),)

if __name__ == "__main__":
    made, path = summary(), HERE / "summary.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(made, indent=1) + "\n")
    elif json.loads(path.read_text()) != made:
        raise SystemExit("summary.json does not replay")
    print("summary.json", "written" if "--write" in sys.argv else "replays")
