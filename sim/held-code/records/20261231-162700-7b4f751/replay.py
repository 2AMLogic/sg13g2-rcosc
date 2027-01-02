"""Replay this spot record from an unpacked evidence.tar.xz, without running ngspice."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import held_code as h

BASE = "dcbc37ce78befe3746c560c284a1c0763d251b66"
REVISED = "7b4f751d4f259841f2e554b96c5631a330a35f10"
REFERENCE_EDGES = (10, 30, 200, 220, 240, 260)


def reference_deck(net, corner, code, vdd, temp, *, stop, indices):
    bench = h.bench(net, corner, code, vdd, temp, h.core.CTIM_LENGTH)
    edges = "".join(f"meas tran rise{i} when v(out)={vdd/2:g} rise={i}\n" for i in indices)
    return bench + f"set measureprec=15\ntran 0.1n {stop}u 0 0.1n\n" + edges + "quit\n.endc\n.end\n"


def replay(work):
    rows = {"baseline": [], "revised": []}
    references = []
    for stage in ("baseline", "baseline-corners", "revised", "sf61", "reference", "reference-long"):
        run = work / stage
        design = "baseline" if stage.startswith("baseline") else "revised"
        commit = BASE if design == "baseline" else REVISED
        net = subprocess.check_output(["git", "show", f"{commit}:design/rcosc_core.spice"],
                                      cwd=h.ROOT, text=True)
        expected = json.loads((run / "request.json").read_text())["decks"]
        report = h.collector.successful_units(run) if (run / "report.json").exists() else None
        reference = stage.startswith("reference")
        indices = (*REFERENCE_EDGES, 480, 500) if stage == "reference-long" else REFERENCE_EDGES
        stop = 33 if stage == "reference-long" else 17.2
        captured = 0
        for entry in expected:
            name = entry["id"]
            point = h.parse_id(name)
            deck = (reference_deck(net, *point, stop=stop, indices=indices) if reference
                    else h.deck(net, *point)).encode()
            if (run / entry["deck"]).read_bytes() != deck:
                raise ValueError(f"{name}: submitted deck differs from generator")
            unit = run / "out" / name
            digest = h.collector.sha(deck)
            if report is not None:
                h.collector.check_result(report.pop(name), name, digest)
            elif not (unit / "unit.json").is_file():
                continue
            if reference:
                stdout, stderr = h.collector.checked_streams(unit, name, digest)
                data = h.collector.finite_measurements(stdout.decode(), [f"rise{i}" for i in indices])
                crossings = [data[f"rise{i}"] for i in indices]
                if not all(0 < a < b for a, b in zip(crossings, crossings[1:])):
                    raise ValueError(f"{name}: unordered reference crossings")
                references.append(dict(stop_us=stop, id=name, deck_sha256=digest, stdout_sha256=h.collector.sha(stdout),
                                       stderr_sha256=h.collector.sha(stderr), **data))
            else:
                rows[design].append(h.unit_row(unit, name, digest, recorded=True))
            captured += 1
        if report:
            raise ValueError(f"{stage}: unexpected units in report")
        print(f"{stage}: {captured}/{len(expected)} verified")
    for design, data in rows.items():
        h.write_rows(work / f"{design}.csv", data)
    with (work / "reference.csv").open("w", newline="") as stream:
        fields = ("stop_us", "id", "deck_sha256", "stdout_sha256", "stderr_sha256",
                  *(f"rise{i}" for i in (*REFERENCE_EDGES, 480, 500)))
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(references)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    replay(p.parse_args().work)
