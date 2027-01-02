"""Recompute every figure of this record from the archives beside it.

    python3 replay.py            # check summary.json
    python3 replay.py --write    # rewrite it
"""
import json
import re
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


def per_corner(rows, codes):
    table = []
    for corner, possible in codes.items():
        for code in possible:
            s = b.screen(rows, corner, code)
            if not s["missing"]:
                table.append(dict(corner="-".join(corner), code=code,
                                  min=min(s["points"], key=lambda p: p["error"]),
                                  max=max(s["points"], key=lambda p: p["error"]),
                                  verdicts={k: v["verdict"] for k, v in s["bounds"].items()}))
    return table


def collected(path, curves, fixed_kick=False, window=False):
    """Rows of one archive, after checking that each unit ran this circuit's deck at its named condition."""
    units = b.load_runs(path)
    planned = [b.parse_unit(name) for name in units]
    for _, codes, vdd, temp in planned:
        if window and (len(codes), vdd, temp) != (6, 1.2, 25):
            raise ValueError(f"{path}: unexpected calibration block")
        if not window and len(codes) != 1:
            raise ValueError(f"{path}: expected a single held code in each grid unit")
    b.check_decks(units, planned, (HERE / "core.spice").read_text(), curves, b.SWING["revised"], fixed_kick=fixed_kick)
    return b.points(units, curves)


def qualification(work, curves):
    """Loose against tight repeats, physical releases, and the cell alone."""
    found = dict(repeats={}, releases={}, cells={})
    for entry in json.loads((work / "request.json").read_text())["decks"]:
        name = entry["id"]
        if not (work / "out" / name / "unit.json").exists():
            continue
        log = b.stream(work, name)[0]
        kind, rest = name.split("-", 1)
        if kind in ("bal", "tight"):
            corner, _, _, temp = b.parse_unit(rest)
            row = b.results(rest, b.read_unit(log), curves[corner[0], temp])[0]
            found["repeats"].setdefault(row["id"], {})[kind] = {
                k: row[k] for k in ("f_hz", "f_low", "f_high", "f_raw", "plate", "plate_eq", "hz_per_v")}
        elif kind == "rel":
            deck = (work / entry["deck"]).read_text()
            windows = b.read_release(log, float(re.search(r"^tran \S+ ([\d.]+)u", deck, re.M)[1]))
            found["releases"][rest] = [[round(w["t"] * 1e6, 3), round(w["f"], 1), round(w["plate"], 5)] for w in windows]
        else:
            m = re.fullmatch(r"(\w+)-([+-]\d+)-([\d.]+)-(\d+)", rest)
            plates, level = b.read_cell(log, curves[m[1], int(m[2])])
            found["cells"][rest] = dict(plates=[round(p, 5) for p in plates], equilibrium=round(level, 5))
    for pair in found["repeats"].values():
        if len(pair) == 2:
            pair["loose_over_tight_ppm"] = (pair["bal"]["f_hz"] / pair["tight"]["f_hz"] - 1) * 1e6
    return found


def local_supplement(work, curves, window):
    """Check the unstamped code 97 runs separately. They cannot fill fleet coverage."""
    corner, code = ("ss", "bcs", "wcs"), 97
    codes = {corner: [code]}
    rows = {}
    for name, deck in b.entries((HERE / "core.spice").read_text(), b.grid_units(codes), curves, b.SWING["revised"]):
        if (work / f"{name}.spice").read_text() != deck:
            raise ValueError(f"{name}: local request deck differs from regenerated deck")
        log, _ = b.h.collector.checked_streams(work / "out" / name, name, b.h.collector.sha(deck.encode()),
                                               stamped=False, expected_title=deck.splitlines()[0])
        temp = b.parse_unit(name)[3]
        row, = b.results(name, b.read_unit(log.decode()), curves[corner[0], temp])
        rows[row["id"]] = row
    b.check_trim(rows, codes, window)
    return b.screen(rows, corner, code)


def summary():
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(HERE / "qualification.tar.xz") as archive:
            archive.extractall(tmp, filter="data")
        curves = b.load_curves(Path(tmp) / "leak")
        out = dict(qualification=qualification(Path(tmp) / "qual", curves))
        window = collected(HERE / "revised-window.jsonl.xz", curves, window=True)
        with tarfile.open(HERE / "local-ss-bcs-wcs-097.tar.xz") as archive:
            archive.extractall(Path(tmp) / "local", filter="data")
        out["local_supplement"] = local_supplement(Path(tmp) / "local", curves, window)
    nearest, possible = window_codes(window)
    retry = collected(HERE / "revised-grid-retry.jsonl.xz", curves, fixed_kick=True)
    rows, again = dict(retry), {}
    for part in ("a", "b", "first"):  # the corrected requests first, then the earlier one
        for name, row in collected(HERE / f"revised-grid-{part}.jsonl.xz", curves).items():
            if name in retry and name not in again:
                again[name] = {k: {f: r[f] for f in ("f_hz", "f_low", "f_high", "hz_per_v", "hz_per_v_half")}
                               for k, r in (("before", row), ("retry", retry[name]))}
            rows.setdefault(name, row)
    b.check_trim(rows, possible, window)
    complete = {c: [x for x in k if not b.screen(rows, c, x)["missing"]] for c, k in possible.items()}
    out["revised"] = dict(
        codes={"-".join(c): dict(nearest=nearest[c], possible=possible[c]) for c in possible},
        retries=again, grid=compact(b.grade(rows, possible)),
        corners=per_corner(rows, complete), whole_corners=sum(complete[c] == k for c, k in possible.items()),
        effects=b.effects(rows, complete))
    return json.loads(json.dumps(out))


def window_codes(rows):
    """Nearest code of each corner from a window of codes.

    Frequency falls with the code, so a window that crosses 16 MHz holds the nearest one.
    """
    table = {}
    for row in rows.values():
        corner, code, _, _ = b.h.parse_id(row["id"])
        table.setdefault(corner, {})[code] = row
    nearest, possible = {}, {}
    for corner in b.core.CORNERS:
        codes = table[corner]
        ordered = [codes[c]["f_hz"] for c in sorted(codes)]
        if not all(r["swing"] for r in codes.values()) or ordered != sorted(ordered, reverse=True):
            raise ValueError(f"{corner}: weak swing, or frequency does not fall with the code")
        nearest[corner] = min(codes, key=lambda c: (abs(codes[c]["f_hz"] - b.h.F_TARGET), c))
        possible[corner] = b.h.nearest_candidates({c: (r["f_low"], r["f_high"]) for c, r in codes.items()})
        # The unmeasured code beyond an edge is about one step further on. It can
        # only win if the edge code lies well short of 16 MHz on the open side.
        low, high = min(codes), max(codes)
        step = 0.4 * min(f - g for f, g in zip(ordered, ordered[1:]))
        if (low in possible[corner] and b.h.F_TARGET - codes[low]["f_low"] > step
                or high in possible[corner] and codes[high]["f_high"] - b.h.F_TARGET > step):
            raise ValueError(f"{corner}: the window does not bracket the nearest code")
    return nearest, possible


if __name__ == "__main__":
    made, path = summary(), HERE / "summary.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(made, indent=1) + "\n")
    elif json.loads(path.read_text()) != made:
        raise SystemExit("summary.json does not replay")
    print("summary.json", "written" if "--write" in sys.argv else "replays")
