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
# What a worker writes into unit.json for the PDK release pinned in toolchain.json.
# The decks name their models through $PDK_ROOT, so the deck hash does not cover them.
PINS = json.loads((Path(__file__).resolve().parents[1] / "toolchain.json").read_text())
WORKER_PDK = {"variant": "ihp-sg13g2", "stamp_scheme": "store-version-sha256",
              "stamp_sha256": hashlib.sha256(PINS["pdk_version"].encode()).hexdigest()}
PROBES = ["i_rp", "i_cp", "i_sw", "tc7", "tf14"]


def probe_names(stage):
    if stage == "standin_mismatch":
        return [*PROBES, "c_model"]
    return PROBES if stage == "mismatch" else []


def sha(data):
    return hashlib.sha256(data).hexdigest()


def finite_measurements(log, names):
    result = {}
    for name in names:
        hits = re.findall(rf"^{name}[ \t]*=[ \t]*(\S+)(?:[ \t]+(?:from|at)=.*)?[ \t]*$", log, re.MULTILINE)
        if len(hits) != 1 or not math.isfinite(float(hits[0])):
            raise ValueError(f"expected one finite {name}")
        result[name] = float(hits[0])
    return result


def measurements(log, names):
    result = finite_measurements(log, names)
    for edge in ("rise", "fall"):
        if not 0 < result[edge + "10"] < result[edge + "20"] < result[edge + "30"]:
            raise ValueError(f"invalid {edge} crossings")
    return result


def check_result(result, name, digest):
    if (
        not isinstance(result, dict)
        or result.get("id") != name
        or result.get("deck_sha256") != digest
        or result.get("status") != "pass"
        or type(result.get("exit_code")) is not int
        or result["exit_code"] != 0
        or result.get("timed_out") is not False
        or result.get("missing_outputs") != []
    ):
        raise ValueError(f"{name}: incomplete unit or unexpected deck")


def check_pdk(metadata, name, stamped):
    """Refuse a unit that ran on another PDK, or that must name its PDK and does not."""
    stamp = metadata.get("worker_pdk")
    if stamp is None and not stamped:
        return
    if not isinstance(stamp, dict):
        raise ValueError(f"{name}: no worker PDK stamp in unit.json")
    for key, expected in WORKER_PDK.items():
        if stamp.get(key) != expected:
            raise ValueError(f"{name}: worker PDK {key} is {stamp.get(key)!r}, "
                             f"not that of the pinned {PINS['pdk_version']}")


def checked_streams(root, name, digest, stamped=False, *, expected_title=None):
    """Read both streams only from a successful unit with its matching deck copy.

    Fleet units carry the PDK stamp of their worker, which must be the pinned one.
    Single local runs have none; `stamped` refuses those too.
    If supplied, `expected_title` must match the deck and all ngspice circuit titles.
    """
    metadata = json.loads((root / "unit.json").read_text())
    if not isinstance(metadata, dict):
        raise ValueError(f"{name}: expected an object in unit.json")
    check_result(metadata.get("result"), name, digest)
    check_pdk(metadata, name, stamped)
    deck = (root / (name + ".spice")).read_bytes()
    if sha(deck) != digest:
        raise ValueError(f"{name}: executed deck hash mismatch")
    stdout = (root / "stdout.bin").read_bytes()
    stderr = (root / "stderr.bin").read_bytes()
    if expected_title is not None:
        # ngspice lowercases the deck title and repeats it on every reset.
        # A correct deck copy and unit.json cannot identify a copied stdout.
        title = expected_title.encode().lower()
        titles = re.findall(rb"^Circuit:[ \t]*(.*)$", stdout, re.MULTILINE)
        if deck.partition(b"\n")[0].lower() != title or set(titles) != {title}:
            raise ValueError(f"{name}: expected circuit title {expected_title!r} in deck and transcript")
    diagnostic = (stdout + b"\n" + stderr).decode(errors="replace")
    if re.search(
        r"^\s*(?:Error|PPerror|Fatal|doAnalyses:)|Unknown model type .* - ignored|timestep too small|: no such command available",
        diagnostic,
        re.MULTILINE | re.IGNORECASE,
    ):
        raise ValueError(f"{name}: ngspice diagnostic in captured streams")
    return stdout, stderr


def unit_rows(root, stage, name, digest):
    """Read one completed KLT unit for a full report or a labelled progress record."""
    stdout, _ = checked_streams(root, name, digest)
    log = stdout.decode(errors="replace")
    paired = stage in core.PAIRED_STAGES
    rows = []
    parts = re.split(r"^MEASURE_CODE (\d+)\s*$", log, flags=re.MULTILINE)
    if parts[1::2] != (["127", "128"] if paired else []):
        raise ValueError(f"{name}: unexpected sequence of trim codes")
    for code, block in zip(parts[1::2] or [""], parts[2::2] or [log]):
        data = measurements(block, EDGES + probe_names(stage))
        rows.append(
            {
                "id": name,
                "pair_code": code,
                "deck_sha256": digest,
                "stdout_sha256": sha(stdout),
                **data,
            }
        )
    return rows


def successful_units(directory):
    report = json.loads((directory / "report.json").read_text())
    if report["engine"] != "ngspice" or report["status"] != "pass":
        raise ValueError(f"{directory}: unsuccessful ngspice report")
    units = {row["id"]: row for row in report["units"]}
    if (
        len(units) != len(report["units"])
        or report["unit_count"] != len(units)
        or report["passed"] != len(units)
    ):
        raise ValueError(f"{directory}: incomplete or duplicate units")
    return units


def collect(work, stage, points=core.stage_points):
    """Write STAGE.csv; points(stage, work) gives the expected (unit id, deck text) pairs."""
    directory = work / stage
    units = successful_units(directory)
    rows = []
    for name, expected in points(stage, work):
        digest = sha(expected.encode())
        check_result(units.pop(name), name, digest)
        rows.extend(unit_rows(directory / "out" / name, stage, name, digest))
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
