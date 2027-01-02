"""Five-corner steady-state pilot on the revised and unrevised cores.

    python3 pilot.py cal WORK             # decks: ten codes per corner, 25 C / 1.20 V
    python3 pilot.py grid WORK            # decks: held code over 3 supplies x 8 temperatures
    python3 pilot.py retry WORK CORE...   # decks: grid points left unbracketed, start lowered
    python3 pilot.py long WORK            # decks: independent 136 us transients
    python3 pilot.py archive WORK         # decks: the archived premature acceptance
    python3 pilot.py report WORK OUT      # csv and summary.json from completed reports

Provisional screen of five of 45 corners and ten of 256 codes.
"""
import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import held_code as h

# corner: the code of the early-window screen of each core (record 20261231-160500-d96dd31)
SCREEN = {"ss-wcs-typ": (52, 47), "ss-bcs-wcs": (97, 90), "fs-wcs-wcs": (43, 54),
          "sf-typ-typ": (93, 92), "tt-typ-typ": (93, 94)}
CORES = ("revised", "baseline")
# A diagnostic grid was run at this code before calibration ambiguity was identified.
CONDITIONAL_CODES = {("revised", ("ss", "wcs", "typ")): 48}


def core_text(name):
    if name == "revised":
        return h.BASE_CORE.read_text()
    return subprocess.run(["git", "show", "dcbc37ce78befe3746c560c284a1c0763d251b66:design/rcosc_core.spice"],
                          cwd=HERE, check=True, capture_output=True, text=True).stdout


def calibration_ranges(name):
    index = CORES.index(name)
    return {tuple(corner.split("-")): range(codes[index] - 9, codes[index] + 1)
            for corner, codes in SCREEN.items()}


def cal_entries(name):
    text = core_text(name)
    for corner, codes in calibration_ranges(name).items():
        for code in codes:
            yield h.point_id(corner, code, 1.2, 25), h.deck(text, corner, code)


def rows(directory):
    return h.read(directory / "rows.csv")


def grid_rows(work, name, codes):
    """The grid, with each retried point taking the place of its unbracketed first attempt."""
    grid = rows(work / name / "grid")
    h.require_grid_points(grid, codes)
    table = {r["id"]: r for r in grid}
    if (work / name / "retry").exists():
        unbracketed = {r["id"] for r in grid if r["status"] == "unbracketed"}
        for row in rows(work / name / "retry"):
            if row["id"] not in unbracketed:
                raise ValueError(f"{row['id']}: expected a retry of a distinct unbracketed grid point")
            unbracketed.remove(row["id"])
            table[row["id"]] = row
    return list(table.values())


def retry_entries(work, name):
    """Retry a missing lower bound only if the new deck extends the tested range."""
    codes, _ = selection(work, name)
    grid = rows(work / name / "grid")
    h.require_grid_points(grid, codes)
    for row in grid:
        if row["status"] != "unbracketed":
            continue
        point = row["id"]
        first = json.loads(row["evidence"])[0]
        missing_lower = first["late"] - first["early"] <= h.steady.DRIFT_FLOOR
        if missing_lower and h.steady.X_LOW < first["x"]:
            deck = h.deck(core_text(name), *h.parse_id(point))
            if h.collector.sha(deck.encode()) != row["deck_sha256"]:
                yield point, deck
                continue
        print(f"{point} remains unbracketed. The proposed start adds no lower-bound evidence.",
              file=sys.stderr)


def selection(work, name):
    """Resolve the nearest code where possible and identify conditional grids."""
    candidates = h.calibration_candidates(rows(work / name / "cal"),
                                          calibration_ranges(name), bracket_target=True)
    codes = {}
    for corner, possible in candidates.items():
        if len(possible) == 1:
            codes[corner] = possible[0]
        else:
            code = CONDITIONAL_CODES.get((name, corner))
            if code not in possible:
                raise ValueError(f"{name} {'-'.join(corner)}: calibration unresolved between {possible}")
            codes[corner] = code
    return codes, candidates


def grid_entries(work, name):
    codes, _ = selection(work, name)
    text = core_text(name)
    for point in h.grid_points(codes):
        yield h.point_id(*point), h.deck(text, *point)


# Cold, hot and nominal; low supply, nominal and high; off the calibration point.
LONG = (("ss-wcs-typ", 1.08, -40), ("ss-wcs-typ", 1.2, 25), ("ss-wcs-typ", 1.08, 125),
        ("fs-wcs-wcs", 1.08, 125), ("sf-typ-typ", 1.32, 125), ("sf-typ-typ", 1.32, -40),
        ("tt-typ-typ", 1.2, -15))


def long_deck(corner, code, vdd, temp, x):
    """Just run for 136 us from the release, or with the floating node started at x."""
    text = h.bench(core_text("revised"), corner, code, vdd, temp, h.core.CTIM_LENGTH)
    text = text.replace(".save v(out) v(vc) i(vdd)", ".save v(out) v(boff)")
    if x is not None:
        text = text.replace(".ic v(vc)=0", f".ic v(vc)=0 v(boff)={x:g}")
    cards = "set measureprec=15\ntran 0.1n 136u 0 0.1n\n"
    for i, start in enumerate((4, 32, 64, 132)):
        cards += (f"meas tran t{i} TRIG v(out) VAL={vdd/2:g} RISE=1 TD={start}u"
                  f" TARG v(out) VAL={vdd/2:g} RISE=21 TD={start}u\n"
                  f"meas tran n{i} AVG v(boff) FROM={start}u TO={start+2}u\n")
    return text + cards + "quit\n.endc\n.end\n"


# tt-wcs-wcs-043-1.20--015 of record 20261231-194000-d8bbecd: accepted there at D = 4 us.
ARCHIVED = (("tt", "wcs", "wcs"), 43, 1.2, -15)


def archive_entries():
    name = h.point_id(*ARCHIVED)
    for side, x in (("below", -0.41), ("above", -0.34), ("release", None)):
        yield f"{name}-{side}", long_deck(*ARCHIVED, x)


def long_entries(work):
    """Start 30 mV outside each end of the bisection interval and just run for 136 us."""
    codes, _ = selection(work, "revised")
    grid = {r["id"]: r for r in grid_rows(work, "revised", codes)}
    for corner, vdd, temp in LONG:
        c = tuple(corner.split("-"))
        name = h.point_id(c, codes[c], vdd, temp)
        runs = json.loads(grid[name]["evidence"])
        falling = [r["x"] for r in runs if r["late"] - r["early"] < -h.steady.DRIFT_FLOOR][-1]
        rising = [r["x"] for r in runs if r["late"] - r["early"] > h.steady.DRIFT_FLOOR][-1]
        for side, x in (("below", rising - 0.03), ("above", falling + 0.03), ("release", None)):
            yield f"{name}-{side}", long_deck(c, codes[c], vdd, temp, x)


def collect_long(directory):
    units = h.collector.successful_units(directory)
    out = []
    for entry in json.loads((directory / "request.json").read_text())["decks"]:
        name = entry["id"]
        digest = h.collector.sha((directory / entry["deck"]).read_bytes())
        h.collector.check_result(units.pop(name), name, digest)
        stdout, _ = h.collector.checked_streams(directory / "out" / name, name, digest)
        # TRIG/TARG lines end in "targ= ... trig= ...", which the shared parser rejects.
        v = {}
        for key in (f"{k}{i}" for k in "tn" for i in range(4)):
            hits = re.findall(rf"^{key}\s*=\s*(\S+)", stdout.decode(errors="replace"), re.MULTILINE)
            if len(hits) != 1 or not math.isfinite(float(hits[0])):
                raise ValueError(f"{name}: expected one finite {key}")
            v[key] = float(hits[0])
        out.append(dict(id=name, **{f"mhz_{u}us": f"{20 / v[f't{i}'] / 1e6:.6f}"
                                    for i, u in enumerate((4, 32, 64, 132))},
                        **{f"node_{u}us": f"{v[f'n{i}']:.6f}" for i, u in enumerate((4, 32, 64, 132))}))
    return out


def write_csv(path, table):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)


def summary(work, name):
    codes, candidates = selection(work, name)
    points = []
    for row in grid_rows(work, name, codes):
        corner, code, vdd, temp = h.parse_id(row["id"])
        status, interval = h.assess(row)
        point = dict(id=row["id"], corner="-".join(corner), vdd=vdd, temp=temp, status=status)
        if len(candidates[corner]) > 1:
            point["conditional_on_code"] = code
        if interval:
            point.update(error_low=interval[0] / h.F_TARGET - 1, error_high=interval[1] / h.F_TARGET - 1)
        points.append(point)
    good = [p for p in points if "error_low" in p]
    corners = {}
    for corner, code in codes.items():
        mine = [p for p in good if p["corner"] == "-".join(corner)]
        corners["-".join(corner)] = dict(
            code=code, nearest_candidates=candidates[corner], conditional=len(candidates[corner]) > 1,
            points=len(mine), min_error=min((p["error_low"] for p in mine), default=None),
            max_error=max((p["error_high"] for p in mine), default=None))
    statuses = {}
    for p in points:
        statuses[p["status"]] = statuses.get(p["status"], 0) + 1
    bounds = {f"{b:g}": dict(
        provisional_misses=sum(p["error_low"] > b or p["error_high"] < -b for p in good),
        straddling=sum(not (p["error_low"] > b or p["error_high"] < -b)
                       and (p["error_high"] > b or p["error_low"] < -b) for p in good))
        for b in (0.025, 0.012)}
    extremes = h.extrema(good) or {"min": None, "max": None}
    return dict(status="provisional", points=len(points), statuses=statuses, corners=corners, bounds=bounds,
                widest_interval_ppm=max(((p["error_high"] - p["error_low"]) * 1e6 for p in good), default=None),
                **extremes)


def main():
    command, work = sys.argv[1], Path(sys.argv[2])
    if command in ("cal", "grid"):
        for name in CORES:
            entries = cal_entries(name) if command == "cal" else grid_entries(work, name)
            h.write_request(work / name / command, entries)
    elif command == "retry":
        stale_requests = []
        for name in sys.argv[3:]:
            directory = work / name / "retry"
            entries = list(retry_entries(work, name))
            if entries:
                h.write_request(directory, entries)
            elif (directory / "request.json").exists():
                stale_requests.append(str(directory / "request.json"))
            else:
                print(f"{name}: no new retry request")
        if stale_requests:
            raise SystemExit("No eligible decks for prior retry request(s): " + ", ".join(stale_requests))
    elif command == "archive":
        bisect = (h.point_id(*ARCHIVED), h.deck(core_text("revised"), *ARCHIVED))
        h.write_request(work / "archive-bisect", [bisect])
        h.write_request(work / "archive", archive_entries())
    elif command == "long":
        h.write_request(work / "long", long_entries(work))
    elif command == "report":
        out = Path(sys.argv[3])
        out.mkdir(parents=True, exist_ok=True)
        result = {name: summary(work, name) for name in CORES}
        for name in CORES:
            for stage in ("cal", "grid", "retry"):
                if not (work / name / stage).exists():
                    continue
                table = rows(work / name / stage)
                # The full run-by-run evidence stays in the archived logs.
                write_csv(out / f"{name}-{stage}.csv",
                          [{k: v for k, v in r.items() if k != "evidence"} for r in table])
        if (work / "long" / "report.json").exists():
            write_csv(out / "long.csv", collect_long(work / "long"))
        if (work / "archive" / "report.json").exists():
            write_csv(out / "archive.csv", collect_long(work / "archive"))
            h.collect(work / "archive-bisect", out / "archive-bisect.csv", recorded=True)
        (out / "summary.json").write_text(json.dumps(result, indent=1) + "\n")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
