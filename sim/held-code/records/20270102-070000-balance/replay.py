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
            held = {corner: [code]}
            found = [rows[i] for v in b.h.VDDS for t in b.h.TEMPS if (i := b.h.point_id(corner, code, v, t)) in rows]
            if len(found) == 24:
                g = b.grade({r["id"]: r for r in found}, held)
                table.append(dict(corner="-".join(corner), code=code, min=g["min"], max=g["max"],
                                  verdicts={k: v["verdict"] for k, v in g["bounds"].items()}))
    return table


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


def summary():
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(HERE / "qualification.tar.xz") as archive:
            archive.extractall(tmp, filter="data")
        curves = b.load_curves(Path(tmp) / "leak")
        out = dict(qualification=qualification(Path(tmp) / "qual", curves))
    for core in ("revised", "baseline"):
        if not (HERE / f"{core}-window.jsonl.xz").exists():
            continue
        window = b.points(b.load_runs(HERE / f"{core}-window.jsonl.xz"), curves)
        nearest, possible = window_codes(window)
        part = dict(codes={"-".join(c): dict(nearest=nearest[c], possible=possible[c]) for c in possible})
        grids = sorted(HERE.glob(f"{core}-grid*.jsonl.xz"))
        if grids:
            rows = {}
            for path in grids:
                for name, row in b.points(b.load_runs(path), curves).items():
                    rows.setdefault(name, row)  # the corrected request first, then the earlier one
            part["grid"] = compact(b.grade(rows, possible))
            part["corners"] = per_corner(rows, possible)
            whole = {c: k for c, k in possible.items()
                     if all(b.h.point_id(c, x, v, t) in rows for x in k for v in b.h.VDDS for t in b.h.TEMPS)}
            part["whole_corners"] = len(whole)
            if whole:
                part["effects"] = b.effects(rows, whole)
        out[core] = part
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
