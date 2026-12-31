"""Rebuild grid.csv, cal.csv and summary.json from an unpacked evidence.tar.xz. Runs no ngspice.

    python3 summarize.py EVIDENCE_DIR OUT_DIR

`evidence.tar.xz` holds only the units that completed are archived, so this is a partial campaign by
construction and it grades nothing as PASS.
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import held_code as h

FIELDS = ("id", "deck_sha256", "stdout_sha256", "status", "accepted_in_deck", "delay_us",
          "spread_ppm", "early_mhz", "last_mhz", "error_pct", "shift_ppm")


def windows(log):
    """(delay_us, probes) for every attempt that printed all six comparison crossings."""
    found = []
    for block in re.split(r"^HELD_WINDOW ", log, flags=re.M)[1:]:
        header, body = block.split("\n", 1)
        delay, end, early, late = header.split()
        row = dict(delay_us=int(delay), endtime=float(end), early_rises=int(early),
                   late_rises=int(late), **h.collector.finite_measurements(body, h.settling.PROBES))
        # These decks printed no intervals: difference the printed crossings.
        for prefix, keys in (("early", h.settling.INTERVALS[:2]), ("rise", h.settling.INTERVALS[2:])):
            for key, i in zip(keys, (0, 10)):
                row[key] = row[f"{prefix}{i+10}"] - row[f"{prefix}{i}"]
        found.append((row, "HELD_DONE" in body))
    return found


def rows_for(directory):
    # Not held_code.unit_row: the deck that ran these units compared rounded
    # crossing times, so it kept running points that the Python check accepts.
    # The last attempt is rechecked here from the full-precision log values.
    rows = []
    for unit in sorted(directory.glob("*/unit.json")):
        name = unit.parent.name
        digest = h.collector.sha((unit.parent / f"{name}.spice").read_bytes())
        stdout, _ = h.collector.checked_streams(unit.parent, name, digest)
        attempts = windows(stdout.decode(errors="replace"))
        row, done = attempts[-1]
        if not done and row["delay_us"] != h.settling.DELAYS_US[-1]:
            raise ValueError(f"{name}: run stopped before its last attempt")
        status = h.window_status(row)
        hz = h.frequency(row)
        first = attempts[0][0]
        early = 20 / (first["early20"] - first["early0"])
        rows.append(dict(id=name, deck_sha256=digest, stdout_sha256=h.collector.sha(stdout),
                         status=status, accepted_in_deck=int(done), delay_us=row["delay_us"],
                         spread_ppm=f"{h.settling.period_spread(row) * 1e6:.2f}",
                         early_mhz=f"{early / 1e6:.6f}", last_mhz=f"{hz / 1e6:.6f}",
                         error_pct=f"{(hz / h.F_TARGET - 1) * 100:.4f}",
                         shift_ppm=f"{(hz / early - 1) * 1e6:.1f}"))
    return rows


def summarize(rows, requested):
    def pick(subset):
        if not subset:
            return None
        lo = min(subset, key=lambda r: float(r["error_pct"]))
        hi = max(subset, key=lambda r: float(r["error_pct"]))
        return {"count": len(subset),
                "min": [float(lo["error_pct"]), lo["id"]], "max": [float(hi["error_pct"]), hi["id"]]}

    settled = [r for r in rows if r["status"] == "settled"]
    unsettled = [r for r in rows if r["status"] != "settled"]
    return {
        "requested": requested, "completed": len(rows),
        "status_counts": {s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})},
        "within_20ppm": pick(settled),
        "outside_20ppm_at_last_attempt": pick(unsettled),
        "accepted_in_deck": sum(r["accepted_in_deck"] for r in rows),
        "below_minus_2p5": sorted(r["id"] for r in rows if float(r["error_pct"]) < -2.5),
        "above_plus_2p5": sorted(r["id"] for r in rows if float(r["error_pct"]) > 2.5),
        "points_where_frequency_rose_over_20ppm": sorted(r["id"] for r in rows if float(r["shift_ppm"]) > 20),
        "shift_ppm": [min(float(r["shift_ppm"]) for r in rows), max(float(r["shift_ppm"]) for r in rows)],
    }


if __name__ == "__main__":
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {}
    for stage, requested in (("cal", 225), ("grid", 1080)):
        rows = rows_for(source / stage)
        with (out / f"{stage}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        result[stage] = summarize(rows, requested)
    (out / "summary.json").write_text(json.dumps(result, indent=1) + "\n")
