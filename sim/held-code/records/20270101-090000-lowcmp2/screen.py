"""Ideal-capacitor PVT screen of the core with a two-stage low comparator (#48). Not a grade.

    python3 screen.py requests OUT            # OUT/request.json: prior and final cores, 45 corners
    python3 screen.py table DIR [FAILED_UNIT...] > table.csv
                                              # every unit DIR/request.json names, verified
    python3 screen.py summary table.csv       # extremes per variant and per corner, as JSON

The deck is the one of record 20270101-035000-supcomp: the trim bank is replaced
by one ideal capacitor, trimmed per corner to 16 MHz at 1.2 V / 25 C and held, so
there is no floating node and no calibration residual. "prior" is the core at
1eb8a28 (read from Git when the decks are generated); "final" is the committed
netlist. `table` and `summary` need neither Git nor a simulator.
"""
import csv
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PRIOR = "1eb8a28"


def load_base():
    spec = importlib.util.spec_from_file_location(
        "supcomp_screen", HERE.parent / "20270101-035000-supcomp/screen.py")
    module = importlib.util.module_from_spec(spec)
    search_path = sys.path.copy()
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = search_path
    # That record chose its netlist from a spec; here the deck is given the text.
    module.variant = lambda text: text
    return module


base = load_base()
core = base.core
FIELDS = "variant corner vdd temp f_hz error_pct cext_f idd_a".split()


def cores():
    prior = subprocess.check_output(["git", "show", f"{PRIOR}:design/rcosc_core.spice"],
                                    cwd=ROOT, text=True)
    return {"prior": prior, "final": (ROOT / "design/rcosc_core.spice").read_text()}


def requests(out):
    out.mkdir(parents=True, exist_ok=True)
    decks = []
    for name, text in cores().items():
        for corner in core.CORNERS:
            unit = f"{name}--{'-'.join(corner)}"
            (out / f"{unit}.spice").write_text(base.deck(text, corner))
            decks.append({"id": unit, "deck": f"{unit}.spice", "timeout_s": 1500})
    (out / "request.json").write_text(json.dumps(
        {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": decks,
         "batch": {"job_timeout_s": 3600}, "options": {"max_workers": 16}}, indent=1) + "\n")
    print(f"{out}: {len(decks)} decks", file=sys.stderr)


def table(directory, stream, failed=()):
    """One row per point of every unit the request names.

    Each unit is verified (worker status, executed deck, diagnostics, all nine
    points). A unit that fails stops the table unless the caller names it in
    `failed`; a named unit gets no rows, and must be in the request and must
    really fail, so a usable unit cannot be dropped.
    """
    root = Path(directory)
    entries = json.loads((root / "request.json").read_text())["decks"]
    names = [entry["id"] for entry in entries]
    if len(set(names)) != len(names) or set(failed) - set(names):
        raise ValueError("duplicate unit in the request, or a failed unit it does not name")
    rows = []
    for entry in entries:
        unit = entry["id"]
        variant, separator, corner = unit.partition("--")
        if not separator or len(corner.split("-")) != 3:
            raise ValueError(f"{unit}: expected VARIANT--MOS-RES-CAP")
        try:
            points = base.read_unit(root / "out" / unit, unit,
                                    base.collector.sha((root / entry["deck"]).read_bytes()))
        except (OSError, ValueError, KeyError):
            if unit in failed:
                continue
            raise
        if unit in failed:
            raise ValueError(f"{unit}: named as failed, but it verifies")
        rows += [[variant, corner, *point, *values] for point, values in sorted(points.items())]
    if not rows:
        raise ValueError("the request names no usable units")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(sorted(rows))


def summary(path):
    """Signed extremes of the error relative to each unit's own 1.2 V / 25 C point."""
    with open(path, newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or list(rows[0]) != FIELDS:
        raise ValueError("not a screen table")
    variants, currents = {}, {}
    for row in rows:
        point = dict(corner=row["corner"], vdd=float(row["vdd"]), temp=int(row["temp"]),
                     error_pct=float(row["error_pct"]))
        variants.setdefault(row["variant"], {}).setdefault(row["corner"], []).append(point)
        if (point["vdd"], point["temp"]) == base.REFERENCE:
            currents.setdefault(row["variant"], []).append(-1e6 * float(row["idd_a"]))
    expected = {base.REFERENCE, *base.POINTS}
    result = {}
    for name, corners in variants.items():
        for corner, group in corners.items():
            if len(group) != len(expected) or {(p["vdd"], p["temp"]) for p in group} != expected:
                raise ValueError(f"{name} {corner}: expected every point exactly once")
        idd = currents[name]
        points = [p for group in corners.values() for p in group]
        result[name] = dict(
            corners=len(corners), points=len(points),
            min=min(points, key=lambda p: p["error_pct"]),
            max=max(points, key=lambda p: p["error_pct"]),
            idd_ua_1p20v_25c=[round(min(idd), 1), round(max(idd), 1)],
            by_corner={corner: [min(p["error_pct"] for p in group), max(p["error_pct"] for p in group)]
                       for corner, group in sorted(corners.items())})
    return result


if __name__ == "__main__":
    command, target = sys.argv[1], Path(sys.argv[2])
    if command == "requests":
        requests(target)
    elif command == "table":
        table(target, sys.stdout, sys.argv[3:])
    elif command == "summary":
        print(json.dumps(summary(target), indent=1))
    else:
        raise SystemExit(__doc__)
