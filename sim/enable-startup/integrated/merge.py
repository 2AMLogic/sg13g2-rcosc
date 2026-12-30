#!/usr/bin/env python3
"""usage: merge.py ROOT. Merge per-job klt reports into one report per grid.

ROOT holds start.jobs and ramp.jobs (one job ID per line) and, per job,
ROOT/JOB/{rep.json,netlist.cir}. Reports are written to ROOT/work only after
every job of both grids has been validated. The checks are explicit raises,
not asserts, so that PYTHONOPTIMIZE cannot remove them.
"""
import hashlib
import json
import sys
from pathlib import Path

import record

HERE = Path(__file__).resolve().parent
DUT = HERE / "../../../design/netlist/rcosc_enabled.spice"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def merge(root, name):
    deck = (HERE / f"{name}.spice").read_text()
    # The fleet stages the bench with only its include path rewritten.
    staged = deck.replace("../../../design/netlist/rcosc_enabled.spice", '"rcosc_enabled.spice"')
    dut = sha(DUT.read_bytes())
    merged, fleet = None, []
    for job in (root / f"{name}.jobs").read_text().split():
        report = json.loads((root / job / "rep.json").read_text())
        if (root / job / "netlist.cir").read_text() != staged:
            raise ValueError(f"{job}: staged bench differs from the committed {name} bench")
        env = report["environment"]
        hashes = {f["sha256"] for f in env["netlist_closure"]}
        if hashes != {sha(staged.encode()), dut}:
            raise ValueError(f"{job}: netlist closure hashes {sorted(hashes)} differ from "
                             "the staged bench and committed netlist")
        # Per job: the merged report keeps only the first job's client digests.
        record.check_model_inputs(job, env, "batch")
        fleet.append(env["remote"])
        if merged is None:
            merged = report
        elif env["engine_version"] != merged["environment"]["engine_version"]:
            raise ValueError(f"{job}: engine version {env['engine_version']} differs from "
                             f"{merged['environment']['engine_version']}")
        else:
            merged["corners"] += report["corners"]
    if merged is None:
        raise ValueError(f"{name}: no jobs listed")
    merged["environment"]["netlist_closure"] = [{"sha256": sha(deck.encode())}, {"sha256": dut}]
    merged["environment"]["remote"] = {"fleet": fleet}
    return merged


def main(root):
    reports = {name: merge(root, name) for name in ("start", "ramp")}
    for name, report in reports.items():
        (root / "work" / f"{name}.report.json").write_text(json.dumps(report))
        print(name, len(report["corners"]), "corners")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
