#!/usr/bin/env python3
"""Retain the crossing times behind each integrated-core frequency and bind them to the deck."""

import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

import core_campaign as core

EDGES = [f"{edge}{n}" for edge in ("rise", "fall") for n in (10, 20, 30)]
PROBES = ["i_rp", "i_cp", "i_sw", "tc7", "tf14"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def measurements(log, names):
    result = {}
    for name in names:
        hits = re.findall(rf"^{name}[ \t]*=[ \t]*(\S+)(?:[ \t]+from=.*)?[ \t]*$", log, re.MULTILINE)
        if len(hits) != 1 or not math.isfinite(float(hits[0])):
            raise ValueError(f"expected one finite {name}")
        result[name] = float(hits[0])
    for edge in ("rise", "fall"):
        if not 0 < result[edge + "10"] < result[edge + "20"] < result[edge + "30"]:
            raise ValueError(f"invalid {edge} crossings")
    return result


def collect(work, stage):
    directory = work / stage
    report = json.loads((directory / "report.json").read_text())
    if report["engine"] != "ngspice" or report["status"] != "pass":
        raise ValueError(f"{stage}: unsuccessful ngspice report")
    units = {row["id"]: row for row in report["units"]}
    if (
        len(units) != len(report["units"])
        or report["unit_count"] != len(units)
        or report["passed"] != len(units)
    ):
        raise ValueError(f"{stage}: incomplete or duplicate units")
    paired = stage in core.PAIRED_STAGES
    rows = []
    for name, expected in core.stage_points(stage, work):
        unit = units.pop(name)
        root = directory / "out" / name
        digest = sha(expected.encode())
        local = json.loads((root / "unit.json").read_text())["result"]
        for u in (unit, local):
            if (
                u["id"] != name
                or u["deck_sha256"] != digest
                or u["status"] != "pass"
                or u["exit_code"] != 0
                or u["timed_out"]
                or u["missing_outputs"]
            ):
                raise ValueError(f"{name}: incomplete unit or unexpected deck")
        if sha((root / (name + ".spice")).read_bytes()) != digest:
            raise ValueError(f"{name}: executed deck hash mismatch")
        stdout = (root / "stdout.bin").read_bytes()
        log = stdout.decode(errors="replace")
        diagnostic = log + "\n" + (root / "stderr.bin").read_text(errors="replace")
        if re.search(
            r"^\s*(?:Error|Fatal|doAnalyses:)|Unknown model type .* - ignored|timestep too small|: no such command available",
            diagnostic,
            re.MULTILINE | re.IGNORECASE,
        ):
            raise ValueError(f"{name}: ngspice diagnostic in captured streams")
        parts = re.split(r"^MEASURE_CODE (\d+)\s*$", log, flags=re.MULTILINE)
        if parts[1::2] != (["127", "128"] if paired else []):
            raise ValueError(f"{name}: unexpected sequence of trim codes")
        for code, block in zip(parts[1::2] or [""], parts[2::2] or [log]):
            data = measurements(block, EDGES + (PROBES if paired else []))
            rows.append(
                {
                    "id": name,
                    "pair_code": code,
                    "deck_sha256": digest,
                    "stdout_sha256": sha(stdout),
                    **data,
                }
            )
    if units or not rows:
        raise ValueError(f"{stage}: unexpected or empty coverage")
    with (work / f"{stage}.csv").open("w") as out:
        writer = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{stage}: {len(rows)} measured frequencies")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage")
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    collect(args.work, args.stage)
