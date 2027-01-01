#!/usr/bin/env python3
"""Historical held-code drift attribution (#48, record 20261231-152500-da16911).

    python3 attribution.py decks BASE_CORE W     write the request
    python3 attribution.py grade W OUT.json      grade a collected campaign

Regenerate the original decks in a checkout of da16911, with BASE_CORE from
`git show af41e1a:design/rcosc_core.spice`. The substitutions assume a single
timing resistor on both cores. All variants run at code 128 on
five joint corners, three supplies and three temperatures, so the metric is
`f(V,T) / f(1.20 V, 25 C) - 1` of each variant's own corner.
"""

import argparse
import json
import re
from itertools import product
from pathlib import Path

import held_code as h

CORNERS = [("tt", "typ", "typ"), ("ff", "wcs", "wcs"), ("fs", "bcs", "bcs"),
           ("ss", "wcs", "wcs"), ("sf", "typ", "typ")]
TEMPS = (-40, 25, 125)
CODE = 128


def device(text, name, **params):
    def edit(match):
        line = match.group(0)
        for key, value in params.items():
            line = re.sub(rf"\b{key}=\S+", f"{key}={value}", line)
        return line

    text, n = re.subn(rf"^X{name} .*$", edit, text, flags=re.M)
    assert n == 1, name
    return text


def replace_subckt(text, name, body):
    text, n = re.subn(rf"^\.subckt {name} .*?^\.ends", lambda m: body, text, flags=re.M | re.S)
    assert n == 1, name
    return text


def replace_line(text, name, card):
    text, n = re.subn(rf"^X{name} .*$", lambda m: card, text, flags=re.M)
    assert n == 1, name
    return text


# Ideal comparators: no offset, gain 2000 and a 10 ps output pole.
def ideal_high(text):
    return replace_subckt(text, "rcosc_cmp_n", """.subckt rcosc_cmp_n vdd vss in ref nb out
Bcmp x vss v = v(vdd,vss)*0.5*(1 - tanh(2000*v(in,ref)))
Ro x out 1k
Co out vss 10f
.ends""")


def ideal_low(text):
    return replace_subckt(text, "rcosc_cmp_p", """.subckt rcosc_cmp_p vdd vss in ref nbp out
Bcmp x vss v = v(vdd,vss)*0.5*(1 + tanh(2000*v(in,ref)))
Ro x out 1k
Co out vss 10f
.ends""")


def fixed_bias(text):
    # The resistor's supply-proportional current becomes a constant 8 uA.
    return replace_line(text, "XRb", "Ib vdd nb 8u")


def require_baseline_resistor(text):
    # Matching XXRt alone also succeeds on the first leg of the compensated core.
    timing = [line for line in devices(text) if line.startswith("XXRt")]
    if timing != ["XXRt drv cap 0 rppd w=0.5u l=78u m=1 b=0"]:
        raise ValueError("historical attribution requires the single 78u rppd from drv to cap at af41e1a")


def ideal_resistor(text):
    # No temperature, voltage or corner dependence; 39.74 kOhm is the
    # schematic device's measured 25 C typical value (record 5c49ccb).
    require_baseline_resistor(text)
    return replace_line(text, "XRt", "Rt drv cap 39.74k")


def step_stage2(text):
    """High comparator: balanced second stage in place of the skewed inverter."""
    text = replace_line(text, "XMh6", """XXMh6 s2 oa vdd vdd sg13_lv_pmos w=2u l=1u ng=1 m=1
XXMh8 s3 s2 vdd vdd sg13_lv_pmos w=2u l=0.13u ng=1 m=1
XXMh9 s3 s2 vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1
XXMh10 out s3 vdd vdd sg13_lv_pmos w=2u l=0.13u ng=1 m=1
XXMh11 out s3 vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1""")
    return replace_line(text, "XMh7", "XXMh7 s2 nb vss vss sg13_lv_nmos w=5u l=1u ng=1 m=1")


def step_channels(text):
    for p in "hl":
        for i in (1, 2):
            text = device(text, f"XM{p}{i}", l="0.25u")
        for i in (4, 5):
            text = device(text, f"XM{p}{i}", l="0.5u")
    for name in ("XMh6", "XMh7"):
        text = device(text, name, l="0.5u")
    return text


def step_bias(text):
    return device(text, "XRb", l="110u")


def step_window(text):
    require_baseline_resistor(text)
    for name, length in (("XR1", "66u"), ("XR2", "132u"), ("XR3", "66u")):
        text = device(text, name, l=length)
    return device(text, "XRt", l="50u")


def step_low_tail(text):
    return device(text, "XMl3", w="20u")


LADDER = [("s1_stage2", step_stage2), ("s2_channels", step_channels), ("s3_bias", step_bias),
          ("s4_window", step_window), ("s5_low_tail", step_low_tail)]


def devices(text):
    return sorted(" ".join(line.split()) for line in text.splitlines() if line.startswith("X"))


def variants(base, final):
    out = {
        "base": (base, False),
        "base_ideal_high": (ideal_high(base), False),
        "base_ideal_low": (ideal_low(base), False),
        "base_ideal_both": (ideal_low(ideal_high(base)), False),
        "base_fixed_bias": (fixed_bias(base), False),
        "base_ideal_r": (ideal_resistor(base), False),
        "base_ideal_switch": (base, True),
    }
    text = base
    for name, step in LADDER:
        text = step(text)
        out[name] = (text, False)
    if devices(text) != devices(final):
        raise ValueError("the historical attribution ladder ends at the da16911 core. "
                         "Regenerate these decks in a checkout of da16911.")
    out["final_ideal_both"] = (ideal_low(ideal_high(final)), False)
    out["final_ideal_switch"] = (final, True)
    return out


def write(base, work):
    entries = []
    for name, (text, ideal) in variants(base, h.BASE_CORE.read_text()).items():
        for corner in CORNERS:
            for vdd, temp in product(h.VDDS, TEMPS):
                deck = h.screen_deck(text, corner, CODE, vdd, temp, stop="3.6u")
                if ideal:
                    deck = deck.replace(h.core.nominal_bank(CODE, False),
                                        h.core.nominal_bank(CODE, True))
                entries.append((f"{name}.{h.point_id(corner, CODE, vdd, temp)}", deck))
    h.write_request(work, entries, timeout=300)


def grade(work):
    data = {}
    units = h.collector.successful_units(work)
    for entry in json.loads((work / "request.json").read_text())["decks"]:
        name, point = entry["id"].split(".", 1)
        corner, _, vdd, temp = h.parse_id(point)
        unit_id = entry["id"]
        digest = h.collector.sha((work / entry["deck"]).read_bytes())
        h.collector.check_result(units.pop(unit_id), unit_id, digest)
        stdout, _ = h.collector.checked_streams(work / "out" / unit_id, unit_id, digest)
        edges = h.collector.measurements(stdout.decode(errors="replace"), h.collector.EDGES)
        data.setdefault(name, {})[(corner, vdd, temp)] = 20 / (edges["rise30"] - edges["rise10"])
    if units or not data:
        raise ValueError("unexpected or empty attribution coverage")
    result = {}
    for name, points in data.items():
        row = {"points": len(points), "no_oscillation": sum(f is None for f in points.values())}
        for label, keep, ref in (
            ("supply_at_25c_pct", lambda v, t: t == 25, lambda c, v, t: (c, 1.2, 25)),
            ("temp_at_1p20_pct", lambda v, t: v == 1.2, lambda c, v, t: (c, 1.2, 25)),
            ("combined_pct", lambda v, t: True, lambda c, v, t: (c, 1.2, 25)),
        ):
            values = [100 * (f / points[ref(c, v, t)] - 1)
                      for (c, v, t), f in points.items()
                      if keep(v, t) and f and points[ref(c, v, t)]]
            row[label] = [min(values), max(values)] if values else None
        f = points[(CORNERS[0], 1.2, 25)]
        row["tt_1p20_25c_mhz"] = f / 1e6 if f else None
        result[name] = row
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("decks")
    d.add_argument("base", type=Path)
    d.add_argument("work", type=Path)
    g = sub.add_parser("grade")
    g.add_argument("work", type=Path)
    g.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "decks":
        write(args.base.read_text(), args.work)
    else:
        args.out.write_text(json.dumps(grade(args.work), indent=1) + "\n")
        print(args.out.read_text())
