"""Recompute every figure of this record from the archives.

    python3 replay.py            # check summary.json
    python3 replay.py --write    # rewrite it

The present core's calibration at 42 corners, its tight repeats, its grid and the
leakage curves come from the previous record. Check the regenerated decks
and use that record's reports for the inherited calibration, repeats and grid.
The leakage transcripts carry their own worker stamps. Check the added fleet
units against this record's reports. Local checks have no worker stamp.
"""

import importlib.util
import json
import lzma
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "20270102-093500-campaign"
sys.path.insert(0, str(HERE.parents[1]))
import balance as b
import order as o

spec = importlib.util.spec_from_file_location("campaign_replay", PREVIOUS / "replay.py")
campaign = importlib.util.module_from_spec(spec)
spec.loader.exec_module(campaign)
SF_TYP = [unit for unit in b.calibration_units() if unit[0][:2] == ("sf", "typ")]
STAMP = b.h.collector.WORKER_PDK["stamp_sha256"]
NEAR_IDS = ("ff-typ-bcs-112-1.20-+025", "ff-typ-bcs-113-1.20-+025", "fs-bcs-bcs-155-1.20-+025")
# Only the present core has independent, converging pairs at these MOS corners.
REVISED_SHARES = {"ff": 0.07, "fs": 0.07}
# The baseline request predates the correction allowance in fine_row.
BASELINE_REPEATS = (("tt", "bcs", "bcs"), ("fs", "typ", "wcs"))
# Local validation only. Adjust the target to compensate for the short run's offset.
OFFSET_TARGETS = {("ff", "bcs", "typ"): {127: 0.15830, 128: 0.15812},
                  ("fs", "bcs", "typ"): {124: 0.17170, 125: 0.17160}}


def name_of(corner):
    return "-".join(corner)


def matched(stage, report, units, wanted, local=False):
    """`campaign.check_fleet` for units named by `wanted`. A local run has no worker stamp."""
    rows = {row["id"]: row for row in report["units"]}
    if set(rows) != set(units) or not set(units) <= set(wanted) or report["decks"] != len(wanted):
        raise ValueError(f"{stage}: archive, fleet report and request hold different units")
    for name, unit in units.items():
        row = rows[name]
        if (row["status"], row["exit_code"], row["timed_out"], row["diagnostics"]) != ("pass", 0, False, []):
            raise ValueError(f"{stage}: {name} did not succeed")
        if row["worker_pdk"] != (None if local else STAMP):
            raise ValueError(f"{stage}: {name} ran on another worker PDK")
        if any(row[k] != unit[k] for k in ("deck_sha256", "stdout_sha256")):
            raise ValueError(f"{stage}: {name}: digest differs between the archive and the fleet report")
    return dict(decks=len(wanted), returned=len(units), missing=sorted(set(wanted) - set(units)),
                failed=report.get("failed", {}))


def blocks(path, planned, text, curves, swing, **kw):
    return b.check_decks(b.load_runs(path), planned, text, curves, swing, **kw)


def raw_units(path, planned, local=False):
    """{name: (log, digests)} of a tar of transcripts, each of the deck in `planned`."""
    found = {}
    with tarfile.open(path) as tar, tempfile.TemporaryDirectory() as tmp:
        tar.extractall(tmp, filter="data")
        for folder in sorted((Path(tmp) / "out").iterdir()):
            name = folder.name
            text = planned[name]
            digest = b.h.collector.sha(text.encode())
            out, _ = b.h.collector.checked_streams(folder, name, digest, stamped=not local, expected_title=text.partition("\n")[0])
            found[name] = out.decode(errors="replace"), dict(deck_sha256=digest, stdout_sha256=b.h.collector.sha(out))
    return found


def stop_of(release):
    return release["stop"] if release else 0


def check_results(text, curves, swing, grid, reports):
    """Releases, two-sided runs and lone cells against the computed equilibrium."""
    planned = dict(o.check_entries(text, curves, swing, grid))
    units = raw_units(HERE / "checks-revised.tar.xz", planned)
    fleet = dict(checks=matched("checks", reports["revised/checks"], {n: u[1] for n, u in units.items()}, planned))
    stops, releases = {}, {}
    for stage, points in (("longer", o.LONGER), ("nominal", [o.NOMINAL])):
        wanted = dict(o.release_entries(text, points))
        more = raw_units(HERE / f"{stage}-revised.tar.xz", wanted, local=stage == "nominal")
        fleet[stage] = matched(stage, reports[f"revised/{stage}"], {n: u[1] for n, u in more.items()}, wanted, local=stage == "nominal")
        stops |= {f"{stage}:rel-{b.h.point_id(*p[:4])}": p[4] for p in points}
        units |= {f"{stage}:{n}": u for n, u in more.items()}
    stops |= {f"rel-{b.h.point_id(*p[:4])}": p[4] for p in o.RELEASES}
    stops |= {f"near-{side}-{b.h.point_id(*p[:4])}": p[4] for p in o.NEAR for side in ("below", "above")}
    cold = dict(o.cold_entries(curves, swing))
    drifts = raw_units(HERE / "cold-ss-revised.tar.xz", cold, local=True)
    fleet["cold-ss"] = matched("cold-ss", reports["revised/cold-ss"], {n: u[1] for n, u in drifts.items()}, cold, local=True)
    near, cells, cold_ss = {}, {}, {}
    for name, (log, _) in drifts.items():
        got = o.read_cell(log, curves["ss", -40])
        first, last = (got["plates"][k] - got["equilibrium"] for k in (0, -1))
        cold_ss[name] = dict(first_mv=first * 1e3, moved_uv=(last - first) * 1e6, expected_uv=o.expected_drift(
            curves["ss", -40], (first + last) / 2, got["equilibrium"], 98.75e-6) * 1e6)
    for name, (log, _) in units.items():
        kind, _, rest = name.split(":")[-1].partition("-")
        if kind == "cell":
            side, mos, temp = rest.split("-", 2)
            got = o.read_check(name, log, None, curves[mos, int(temp)])
            cells.setdefault(f"{mos}-{temp}", {})[side] = dict(
                first_mv=(got["plates"][0] - got["equilibrium"]) * 1e3, last_mv=(got["plates"][-1] - got["equilibrium"]) * 1e3,
                moved_mv=(got["plates"][-1] - got["plates"][0]) * 1e3)
            continue
        got = o.read_check(name, log, stops[name])
        if kind == "near":
            side, point = rest.split("-", 1)
            near.setdefault(point, {})[side] = got
        else:
            point = rest
            if stop_of(releases.get(point)) < stops[name]:  # the longer run of a point replaces the shorter
                releases[point] = dict(stop=stops[name], windows=got["windows"])
    out, intervals = dict(releases={}, near={}, cells=cells, cold_ss=cold_ss), {}
    for point, run in releases.items():
        row, windows = grid[point], run["windows"]
        end = windows[-1]
        moved = end["f"] + row["hz_per_v"] * (row["plate_eq"] - end["plate"])
        out["releases"][point] = dict(
            length_us=run["stop"], start_hz=windows[0]["f"], end_hz=end["f"], end_us=end["t"] * 1e6, end_plate=end["plate"], plate_eq=row["plate_eq"],
            last_change_ppm=(end["f"] / windows[-2]["f"] - 1) * 1e6, grid_hz=row["f_hz"],
            end_minus_grid_ppm=(end["f"] / row["f_hz"] - 1) * 1e6, moved_minus_grid_ppm=(moved / row["f_hz"] - 1) * 1e6,
            moved_inside_grid_interval=row["f_low"] <= moved <= row["f_high"])
    for point, pair in near.items():
        row = grid[point]
        out["near"][point] = {side: dict(
            first_mv=(got["windows"][0]["plate"] - row["plate_eq"]) * 1e3, last_mv=(got["windows"][-1]["plate"] - row["plate_eq"]) * 1e3,
            last_hz=got["windows"][-1]["f"]) for side, got in pair.items()}
        if point in NEAR_IDS and len(pair) == 2:
            intervals[point] = o.near_row(pair["below"], pair["above"])
    return out, intervals, fleet


def fine_results(path, text, codes, curves, swing, report, targets=None, *, shares=None):
    units = o.load_fine(path)
    wanted = [name for name, _ in o.fine_entries(text, codes, curves, swing, targets)]
    fleet = matched("fine", report, units, wanted)
    if fleet["missing"]:
        raise ValueError(f"{path.name}: missing fine measurements")
    rows = o.fine_rows(units, text, codes, curves, swing, targets, shares=shares)
    shared = sorted(set(rows["tight"]) & set(rows["ultra"]))
    change = [(rows["ultra"][n]["f_hz"] / rows["tight"][n]["f_hz"] - 1) * 1e6 for n in shared]
    if max(map(abs, change)) * 1e-6 > o.SOLVER:
        raise ValueError("the solver allowance does not cover the change to the finest setting")
    return rows, fleet, dict(points=len(shared), ultra_minus_tight_ppm=dict(min=min(change), max=max(change)))


def check_corrections(near, first, second):
    """Test the empirical share against both uncorrected ends before refinement.

    Use the worst end and tolerance, even if the other is closer. Require 25%
    headroom on that residual, apart from the other four interval terms.
    """
    out = {}
    for point in NEAR_IDS:
        pair = near.get(point, {})
        if (set(pair) != {"below", "above"} or not pair["below"]["first_mv"] < 0 < pair["above"]["first_mv"]
                or not all(abs(r["last_mv"]) <= o.PLATE_V * 1e3 for r in pair.values())):
            raise ValueError(f"{point}: missing or unconverged two-sided check")
        ends = [r["last_hz"] for r in pair.values()]
        out[point] = {}
        for stage, rows in (("first", first), ("second", second)):
            if stage == "second" and point not in rows["tight"]:
                continue
            ratios = []
            for level in o.LEVELS:
                row = rows[level][point]
                correction = abs(row["f_hz"] - row["f_raw"])
                residual = max(abs(row["f_hz"] - f) for f in ends)
                if not correction or not 1.25 * residual <= row["slope_share"] * correction:
                    raise ValueError(f"{point}: {stage} {level} correction allowance too small")
                ratios.append(residual / correction)
            out[point][stage] = max(ratios)
    return out


def offset_entries(text):
    for corner, targets in OFFSET_TARGETS.items():
        for code, target in targets.items():
            yield "tight-" + b.unit_id(corner, [code], 1.2, 25), o.fine_deck(text, corner, code, 1.2, 25, target)


def check_offsets(text, curves, first, possible):
    """Independently order the two sensitive pairs locally with the full 20% share.

    These checks never enter the fleet intervals or selection.
    """
    units = raw_units(HERE / "offset-revised.tar.xz", dict(offset_entries(text)), local=True)
    out = {}
    for corner, targets in OFFSET_TARGETS.items():
        intervals = {}
        for code in targets:
            unit = b.unit_id(corner, [code], 1.2, 25)
            log, digests = units["tight-" + unit]
            row = o.fine_row(unit, b.read_unit(log), curves[corner[0], 25])
            point = row["id"]
            b.overlap(point, first[point], row)
            intervals[code] = row["f_low"], row["f_high"]
            out[point] = dict(**digests, offset_mv=(row["plate"] - row["plate_eq"]) * 1e3,
                              correction_ppm=(row["f_hz"] - row["f_raw"]) / b.h.F_TARGET * 1e6,
                              raw_hz=row["f_raw"], f_low=row["f_low"], f_high=row["f_high"],
                              fleet_minus_raw_ppm=(first[point]["f_hz"] - row["f_raw"]) / b.h.F_TARGET * 1e6)
        if b.h.nearest_candidates(intervals) != possible[corner]:
            raise ValueError(f"{corner}: local check disagrees with the fleet order")
    return out


def verdict(grid, possible, calibration):
    """Grade the grid points of the codes that are still possible."""
    wanted = {b.h.point_id(c, k, v, t) for c, codes in possible.items() for k in codes for v in b.h.VDDS for t in b.h.TEMPS}
    grid = {name: row for name, row in grid.items() if name in wanted}
    out = dict(campaign.compact(b.grade(grid, possible, calibration)), held=campaign.held_table(grid, possible))
    return dict(out, effects=b.effects(grid, possible)) if not out["missing"] else out


def selection_table(refined, before, possible, first, second):
    """Each corner's codes before and after refinement, and how far the nearer one leads."""
    table = {}
    for corner, codes in possible.items():
        rows = {code: refined[b.h.point_id(corner, code, 1.2, 25)] for code in before[corner]}
        row = table[name_of(corner)] = dict(codes=codes, before=before[corner],
                                            nearest_hz=rows[codes[0]]["f_hz"] if len(codes) == 1 else None)
        if len(rows) > 1:
            # Intersection can clip one side. Compare centres of the actual distance intervals.
            distances = [b.h.target_distance((r["f_low"], r["f_high"])) for r in rows.values()]
            row["lead_ppm"] = abs(sum(distances[0]) - sum(distances[1])) / 2 / b.h.F_TARGET * 1e6
            row["half_sum_ppm"] = sum(high - low for low, high in distances) / 2 / b.h.F_TARGET * 1e6
            points = [b.h.point_id(corner, code, 1.2, 25) for code in rows]
            row["fine"] = {}
            for stage, measurements in (("first", first), ("second", second)):
                if points[0] in measurements:
                    pair = [measurements[p] for p in points]
                    row["fine"][stage] = dict(slope_share=pair[0]["slope_share"],
                                              offset_mv=[(r["plate"] - r["plate_eq"]) * 1e3 for r in pair],
                                              correction_ppm=[(r["f_hz"] - r["f_raw"]) / b.h.F_TARGET * 1e6 for r in pair])
    return table


def revised(curves, reports):
    text, swing = (HERE / "core-revised.spice").read_text(), b.SWING["revised"]
    old = json.loads((PREVIOUS / "summary.json").read_text())["revised"]
    same = b.identity(text, curves, swing)
    if same != old["identity"]:
        raise ValueError("not the circuit, curves and solver settings of the previous record")
    prior = json.loads(lzma.decompress((PREVIOUS / "reports.json.xz").read_bytes()))
    runs = blocks(PREVIOUS / "calibration-revised.jsonl.xz", b.calibration_units(), text, curves, swing)
    campaign.check_fleet("previous calibration", prior["revised/cal"], runs, b.calibration_units())
    added = blocks(HERE / "calibration-revised-sf-typ.jsonl.xz", SF_TYP, text, curves, swing)
    fleet = dict(calibration=campaign.check_fleet("calibration", reports["revised/cal-sf-typ"], added, SF_TYP))
    if set(runs) & set(added):
        raise ValueError("a calibration block was measured twice")
    calibration = b.evidence(b.points(runs | added, curves))
    nearest, before = b.candidates(calibration)
    grid_units = b.grid_units({tuple(c.split("-")): r["possible"] for c, r in old["codes"].items()})
    grid_runs = blocks(PREVIOUS / "grid-revised.jsonl.xz", grid_units, text, curves, swing)
    campaign.check_fleet("previous grid", prior["revised/grid-all"], grid_runs, grid_units)
    grid = b.points(grid_runs, curves)
    repeats = blocks(PREVIOUS / "ties-revised.jsonl.xz", b.tie_units(before), text, curves, swing, tight=True)
    campaign.check_fleet("previous repeats", prior["revised/ties"], repeats, b.tie_units(before))
    ties = b.points(repeats, curves)
    open_codes = {corner: codes for corner, codes in before.items() if len(codes) > 1}
    fine, fleet["fine"], solver = fine_results(
        HERE / "fine-revised.jsonl.xz", text, open_codes, curves, swing, reports["revised/fine"], shares=REVISED_SHARES)
    left, targets = o.second_pass(fine["tight"], open_codes)
    again, fleet["fine2"], solver2 = fine_results(
        HERE / "fine2-revised.jsonl.xz", text, left, curves, swing, reports["revised/fine2"], targets, shares=REVISED_SHARES)
    checks, near, more = check_results(text, curves, swing, grid, reports)
    checks["correction_ratios"] = check_corrections(checks["near"], fine, again)
    fleet |= more
    refined = o.refine(calibration, ties, fine["tight"], again["tight"], near)
    _, possible = b.candidates(refined)
    checks["offset"] = check_offsets(text, curves, fine["tight"], possible)
    return dict(identity=same, fleet=fleet, calibration=campaign.calibration_summary(calibration, nearest, before),
                codes=selection_table(refined, before, possible, fine["tight"], again["tight"]),
                nearest={name_of(c): k[0] if len(k) == 1 else None for c, k in possible.items()},
                solver=dict(first=solver, second=solver2), second_pass=[name_of(c) for c in left],
                two_sided=near, checks=checks, grid=verdict(grid, possible, refined))


def baseline(curves, reports):
    text, swing = (HERE / "core-baseline.spice").read_text(), b.SWING["baseline"]
    runs = blocks(HERE / "calibration-baseline.jsonl.xz", b.calibration_units(), text, curves, swing)
    fleet = dict(calibration=campaign.check_fleet("calibration", reports["baseline/cal"], runs, b.calibration_units()))
    calibration = b.evidence(b.points(runs, curves))
    nearest, before = b.candidates(calibration)
    open_codes = {corner: codes for corner, codes in before.items() if len(codes) > 1}
    fine, fleet["fine"], solver = fine_results(HERE / "fine-baseline.jsonl.xz", text, open_codes, curves, swing, reports["baseline/fine"])
    left, targets = o.second_pass(fine["tight"], {c: open_codes[c] for c in BASELINE_REPEATS})
    again, fleet["fine2"], solver2 = fine_results(
        HERE / "fine2-baseline.jsonl.xz", text, left, curves, swing, reports["baseline/fine2"], targets)
    refined = o.refine(calibration, fine["tight"], again["tight"])
    _, possible = b.candidates(refined)
    grid_runs = blocks(HERE / "grid-baseline.jsonl.xz", b.grid_units(before), text, curves, swing)
    fleet["grid"] = campaign.check_fleet("grid", reports["baseline/grid"], grid_runs, b.grid_units(before))
    return dict(identity=b.identity(text, curves, swing), fleet=fleet,
                calibration=campaign.calibration_summary(calibration, nearest, before),
                codes=selection_table(refined, before, possible, fine["tight"], again["tight"]),
                nearest={name_of(c): k[0] if len(k) == 1 else None for c, k in possible.items()},
                solver=dict(first=solver, second=solver2), second_pass=[name_of(c) for c in left],
                grid=verdict(b.points(grid_runs, curves), possible, refined))


def summary():
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(PREVIOUS / "leak.tar.xz") as archive:
            archive.extractall(tmp, filter="data")
        curves = b.load_curves(Path(tmp) / "leak")
    reports = json.loads(lzma.decompress((HERE / "reports.json.xz").read_bytes()))
    return json.loads(json.dumps(dict(revised=revised(curves, reports), baseline=baseline(curves, reports))))


if __name__ == "__main__":
    made, path = summary(), HERE / "summary.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(made, indent=1) + "\n")
    elif json.loads(path.read_text()) != made:
        raise SystemExit("summary.json does not replay")
    print("summary.json", "written" if "--write" in sys.argv else "replays")
