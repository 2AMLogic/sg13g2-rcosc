#!/usr/bin/env python3
"""Span-repair campaign for #49: endpoint ratios and code selection on the
integrated schematic, against the unit MIM size, the fixed MIM length and
lumped timing-node and trim-node loads. Decks go to the klt batch fleet.

    python3 span_campaign.py STAGE WORK       # write WORK/STAGE/request.json
    klt sim WORK/STAGE/request.json --backend batch --wait-for-capacity 600 \
        -o WORK/STAGE/out --report-out WORK/STAGE/report.json
    python3 span_campaign.py collect STAGE WORK   # STAGE.csv

Schematic stage only: the loads are lumped allowances, not an extraction.
"""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import NamedTuple

import analyze
import collect_core
import core_campaign as core

SEED_CODES = 2  # measured codes each side of a calibration prediction


class Config(NamedTuple):
    unit: float = 1.35       # unit MIM side, um
    length: float = 10.5     # fixed MIM length, um (width 25.8 um)
    timing: float = 50e-15   # lumped capacitance on the timing pin, F
    node: float = 0.27e-15   # lumped capacitance on each bottom plate, F
    series: float = 0.0      # resistance between the core pin and the loads, ohm

    @property
    def tag(self):
        return (f"u{self.unit:.2f}_l{self.length:g}_t{self.timing * 1e15:g}"
                f"_n{self.node * 1e15:g}_r{self.series:g}")


BASELINE = Config()
UNIT, LENGTH = 1.50, 9.5
CANDIDATE = Config(UNIT, LENGTH)
REFS = [core.TYP, core.FAST, core.SLOW]

# One-at-a-time load comparisons around the baseline allowances.
LOADS = [BASELINE._replace(**change) for change in (
    {"timing": 0.0}, {"timing": 17.37e-15}, {"timing": 17.37e-15, "series": 33.8},
    {"timing": 100e-15}, {"timing": 150e-15},
    {"node": 0.0}, {"node": 0.442e-15}, {"node": 0.81e-15})]
# The same stresses, and combined ones, on the revised values.
STRESS = [CANDIDATE._replace(**change) for change in (
    {"timing": 17.37e-15, "series": 33.8}, {"timing": 100e-15}, {"timing": 150e-15},
    {"node": 0.442e-15}, {"timing": 150e-15, "node": 0.81e-15})]
SCREEN = [Config(unit, length) for unit in (1.45, 1.50, 1.55) for length in (10.5, 9.5, 8.5)]

# stage -> (configs, corners)
GRIDS = {
    "screen": (SCREEN, REFS),
    "loads": ([BASELINE, *LOADS, CANDIDATE, *STRESS], REFS),
    "range": ([BASELINE, CANDIDATE], core.CORNERS),
    "stress": ([STRESS[-1], STRESS[2]], core.CORNERS),
}
# calibration stage -> the endpoint stage it predicts from
CAL = {"cal": "range", "loadcal": "loads", "stresscal": "stress"}


def deck(config, corner, code, stop, expanded=False):
    text = core.deck(corner, code, stop=stop, expanded=expanded, length=f"{config.length:g}u",
                     timing_load=config.timing, node_load=config.node)
    # Only the trim units: the core has its own cap_cmim devices.
    cap = core.cell_models()[0]
    sized, count = re.subn(r"\b([wl])=\S+", rf"\1={config.unit:.2f}u", cap)
    if count != 2 or cap not in text:
        raise ValueError(f"unexpected unit MIM card: {cap}")
    text = text.replace(cap, sized)
    if config.series:
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line.startswith(("Vson ", "Vsoff ", "Fon ", "Foff ", "Cpar ")):
                lines[i] = line.replace(" vc ", " vcb ", 1)
        text = "\n".join(lines).replace(".ic v(vc)=0",
                                        f"Rser vc vcb {config.series:g}\n.ic v(vc)=0 v(vcb)=0")
    return text


def name(config, corner, code):
    return f"{config.tag}__{core.key(corner, code)}"


def read(work, stage):
    """{(config tag, corner): {code: MHz-consistent frequency in Hz}}"""
    result = {}
    for row in core.read_stage(work, stage):
        tag, rest = row["id"].split("__")
        corner, code = rest.rsplit("-", 1)
        result.setdefault((tag, tuple(corner.split("-"))), {})[int(code)] = core.frequency(row)
    return result


def predict(fs):
    """Code nearest 16 MHz by interpolation in period between the end codes."""
    a, b = min(fs), max(fs)
    code = round(a + (b - a) * (1 / analyze.F_TARGET - 1 / fs[a]) / (1 / fs[b] - 1 / fs[a]))
    return min(core.CODES - 1, max(0, code))


def points(stage, work):
    if stage in GRIDS:
        configs, corners = GRIDS[stage]
        for config in configs:
            for corner in corners:
                for code in (0, core.CODES - 1):
                    yield name(config, corner, code), deck(config, corner, code, "5u")
        return
    if stage in CAL:
        configs, corners = GRIDS[CAL[stage]]
        ends = read(work, CAL[stage])
        for config in configs:
            for corner in corners:
                best = predict(ends[config.tag, corner])
                for code in range(max(0, best - SEED_CODES), min(core.CODES, best + SEED_CODES + 1)):
                    yield name(config, corner, code), deck(config, corner, code, "2.3u")
        return
    if stage in ("sweep", "expanded"):
        ends = read(work, "range")
        for corner in REFS:
            codes = range(core.CODES) if stage == "sweep" else (0, 127, 128, core.CODES - 1)
            f = ends[CANDIDATE.tag, corner]
            for code in codes:
                alpha = code / (core.CODES - 1)
                period = (1 - alpha) / f[0] + alpha / f[core.CODES - 1]
                yield (name(CANDIDATE, corner, code),
                       deck(CANDIDATE, corner, code, f"{int(34e9 * period) + 1}n",
                            expanded=stage == "expanded"))
        return
    raise ValueError(stage)


def write(stage, work):
    directory = work / stage
    directory.mkdir(parents=True, exist_ok=True)
    entries = []
    for unit, text in points(stage, work):
        (directory / f"{unit}.spice").write_text(text)
        entries.append({"id": unit, "deck": f"{unit}.spice",
                        "timeout_s": 3000 if stage == "expanded" else 600})
    request = {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"},
               "batch": {"job_timeout_s": 3600}, "decks": entries}
    (directory / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{stage}: {len(entries)} decks")


def collect(stage, work):
    """Crossing times per unit, bound to the generator's deck and a passing run."""
    directory = work / stage
    report = json.loads((directory / "report.json").read_text())
    units = {row["id"]: row for row in report["units"]}
    rows = []
    for unit, expected in points(stage, work):
        digest = hashlib.sha256(expected.encode()).hexdigest()
        collect_core.check_result(units.pop(unit), unit, digest)
        rows.extend(collect_core.unit_rows(directory / "out" / unit, stage, unit, digest))
    if units or not rows:
        raise ValueError(f"{stage}: unexpected or empty coverage")
    with (work / f"{stage}.csv").open("w") as out:
        writer = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{stage}: {len(rows)} measured frequencies")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command")
    parser.add_argument("args", nargs="+")
    a = parser.parse_args()
    if a.command == "collect":
        collect(a.args[0], Path(a.args[1]))
    else:
        write(a.command, Path(a.args[0]))
