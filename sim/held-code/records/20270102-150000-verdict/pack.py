"""Pack what the fleet returned into this record's archives. Run once, from the repository root.

    python3 pack.py BUILD_DIRECTORY
"""

import json
import lzma
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import balance as b
import order as o

# Request directory, kind, archive
REQUESTS = {
    "revised/cal-sf-typ": ("rev-cal", "blocks", "calibration-revised-sf-typ"), "revised/fine": ("rev-fine", "fine", "fine-revised"),
    "revised/fine2": ("rev-fine2", "fine", "fine2-revised"), "revised/cold-ss": ("cold-ss", "raw", "cold-ss-revised"),
    "revised/checks": ("rev-checks", "raw", "checks-revised"), "baseline/cal": ("base-cal", "blocks", "calibration-baseline"),
    "revised/longer": ("rev-longer", "raw", "longer-revised"), "baseline/fine2": ("base-fine2", "fine", "fine2-baseline"),
    "baseline/fine": ("base-fine", "fine", "fine-baseline"), "baseline/grid": ("base-grid", "grid", "grid-baseline"),
    "revised/nominal": ("rev-checks/nominal", "raw", "nominal-revised")}
KEPT = ("deck_sha256", "diagnostics", "duration_s", "exit_code", "id", "status", "stdout_sha256", "timed_out")


def fleet_report(work):
    """Status, digests and worker stamp of each unit, without the transcripts."""
    decks = json.loads((work / "request.json").read_text())["decks"]
    report, units, failed = json.loads((work / "report.json").read_text()), [], {}
    for path in sorted((work / "out").glob("*/unit.json")):
        unit = json.loads(path.read_text())
        if unit["result"]["status"] != "pass":
            failed[unit["result"]["id"]] = unit["result"]["status"]
            continue
        units.append(dict({k: unit["result"][k] for k in KEPT},
                          worker_pdk=(unit.get("worker_pdk") or {}).get("stamp_sha256")))
    return dict(decks=len(decks), environment=report.get("environment"), shards=report.get("shards"), units=units, failed=failed)


def main(build):
    reports = {}
    for name, (folder, kind, archive) in REQUESTS.items():
        work = build / folder
        if not (work / "report.json").exists():
            print("no results:", name)
            continue
        reports[name] = fleet_report(work)
        if kind == "fine":
            o.collect_fine(work, HERE / f"{archive}.jsonl.xz")
        elif kind in ("blocks", "grid"):
            b.collect(work, HERE / f"{archive}.jsonl.xz", kind == "grid")
        else:
            passed = {row["id"] for row in reports[name]["units"]}
            with tarfile.open(HERE / f"{archive}.tar.xz", "w:xz") as tar:
                for unit in sorted((work / "out").glob("*/unit.json")):
                    if unit.parent.name not in passed:
                        continue
                    for path in (unit.parent / f"{unit.parent.name}.spice", unit, unit.parent / "stdout.bin", unit.parent / "stderr.bin"):
                        tar.add(path, path.relative_to(work))
    with lzma.open(HERE / "reports.json.xz", "wt", preset=9) as out:
        json.dump(reports, out, sort_keys=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
