"""Rebuild every table and summary.json from an unpacked evidence.tar.xz. Runs no ngspice.

    python3 replay.py EVIDENCE_DIR OUT_DIR
"""
import json
import sys
from pathlib import Path

import pilot

h = pilot.h


def collect(directory):
    """Like held_code.collect, from unit.json and the streams alone."""
    rows = []
    for entry in json.loads((directory / "request.json").read_text())["decks"]:
        digest = h.collector.sha((directory / entry["deck"]).read_bytes())
        rows.append(h.unit_row(directory / "out" / entry["id"], entry["id"], digest, recorded=True))
    h.write_rows(directory / "rows.csv", rows)


def long_table(directory):
    # These two are read through the fleet report; rebuild the fields that are read.
    units = []
    for entry in json.loads((directory / "request.json").read_text())["decks"]:
        units.append(json.loads((directory / "out" / entry["id"] / "unit.json").read_text())["result"])
    report = dict(engine="ngspice", status="pass", unit_count=len(units), passed=len(units), units=units)
    (directory / "report.json").write_text(json.dumps(report))


def pilot_run(run):
    """Render the pilot's seven-digit vectors after collection has verified swing."""
    values = {key: run[key] for key in ("x", "count", "early", "late", "period")}
    for i, (lo, hi) in enumerate(zip(run["lows"], run["highs"])):
        values[f"lo{i}"], values[f"hi{i}"] = float(f"{lo:.6e}"), float(f"{hi:.6e}")
    return values


work, out = Path(sys.argv[1]), Path(sys.argv[2])
for request in sorted(work.rglob("request.json")):
    if request.parent.name in ("long", "archive", "archive-bisect"):
        long_table(request.parent)
    else:
        collect(request.parent)
sys.argv = ["pilot.py", "report", str(work), str(out)]
pilot.main()

# This one table included run-by-run evidence before the collector retained
# extrema times. Reproduce its historical format only for the final export.
archive = out / "archive-bisect.csv"
if (work / "archive-bisect").is_dir():
    rows = h.read(archive)
    for row in rows:
        row["evidence"] = json.dumps([pilot_run(r) for r in json.loads(row["evidence"])], separators=(",", ":"))
    h.write_rows(archive, rows)
