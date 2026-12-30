#!/usr/bin/env python3
"""usage: audit.py WORK. Apply the current corner-deck check to the fleet decks
behind record 20261230-065500-0e121bc. Downloads deck files only; simulates
nothing. Needs read access to the fleet job bucket. The result goes to
WORK/deck-audit.json; the deck-audit.json beside this script is not rewritten."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "integrated"))
import record

JOBS = "s3://2am-batch-jobs-221082181346/jobs"
work = Path(sys.argv[1])
source = json.loads((HERE.parent / "20261230-065500-0e121bc/points.json").read_text())
graded = {(p["run"], p["mos"], p["temp_c"], p["vdd"]): p["corner_deck_sha256"]
          for p in source["points"] if p["run"] in ("start", "ramp")}


def fetch(job, path):
    local = work / job / path
    subprocess.run(["aws", "--profile", "batch-runner-submit", "s3", "cp", "--quiet",
                    f"{JOBS}/{job}/{path}", str(local)], check=True)
    return local


points = []
for run in ("start", "ramp"):
    for job in source["runs"][run]["jobs"]:
        report = json.loads(fetch(job, "outputs/report.json").read_text())
        for corner in report["corners"]:
            key = (run, *record.grade.point_key(corner))
            folder = "outputs/artifacts/" + corner["artifacts"]["deck"].split("artifacts/")[1]
            deck = fetch(job, folder)
            init = fetch(job, folder.rsplit("/", 1)[0] + "/.spiceinit")
            try:
                record.check_ngspice_init(deck, run, None)
                record.check_corner_deck(deck, run, corner)
                error = None
            except ValueError as e:
                error = str(e)
            digest = hashlib.sha256(deck.read_bytes()).hexdigest()
            points.append({"run": run, "mos": key[1], "temp_c": key[2], "vdd": key[3],
                           "job": job, "corner_deck_sha256": digest,
                           "same_deck_as_graded": digest == graded.get(key),
                           "spiceinit": init.read_text().splitlines(), "error": error})

keys = [(p["run"], p["mos"], p["temp_c"], p["vdd"]) for p in points]
summary = {"graded_grid_points": len(graded), "decks_checked": len(points),
           "covers_exactly_the_graded_points": sorted(keys) == sorted(graded),
           "same_deck_as_graded": sum(p["same_deck_as_graded"] for p in points),
           "passing": sum(p["error"] is None for p in points),
           "spiceinit_variants": sorted({"; ".join(p["spiceinit"]) for p in points})}
(work / "deck-audit.json").write_text(json.dumps({"summary": summary, "points": points}, indent=1) + "\n")
print(json.dumps(summary, indent=2))
sys.exit(int(not (summary["covers_exactly_the_graded_points"]
                  and summary["passing"] == len(graded))))
