#!/usr/bin/env python3
"""Split a period-split deck into a trip-point deck and a transient deck.

For points whose combined deck does not converge (issue #4: ss and fs at
1.08 V, -40 and 27 C), the free-running DUT and the replica's DC sweep
cannot share one circuit. `trip` keeps the replica only and runs the two DC
sweeps. `tran` keeps the DUT only and takes the trip points from the trip
run's log as literals; `--option` adds a convergence card.

    python3 split_decks.py trip <deck> <out>
    python3 split_decks.py tran <deck> <out> --trip-log <log> --option klu|nodeset
    python3 split_decks.py tran <deck> <out> --trip-log <log> --ramp

`--ramp` skips the operating point (an oscillator has no stable one): the
DUT's supply ramps from 0 V, the transient starts from zero (`uic`), and
crossings are counted only after the divider taps have settled.

Concatenate the trip log followed by the transient log. Both runs echo the
SHA256 of the complete unsplit deck, and the transient echoes the thresholds
it used. The analyzer checks the pair before accepting any crossings.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import re
from pathlib import Path

OPTIONS = {
    "klu": ".option klu",
    "nodeset": ".nodeset v(xdut.nb)=0.28 v(xdut.nbp)=0.75",
}
DUT_CARDS = ("XDUT ", "Cpar ", "CL ", "Bdd ", "Bo ")
REPLICA_CARDS = ("Vr ", "Vc ", "XREP ", "Br ")
RAMP_S, SETTLE_S, STOP_S = 100e-9, 5e-6, 6.5e-6
TRIP = re.compile(r"^rcosc_trip ([0-9a-f]{64})$", re.M)
TRAN = re.compile(r"^rcosc_tran ([0-9a-f]{64}) (\S+) (\S+)$", re.M)


def trip_points(text: str, source: str) -> dict[str, str]:
    """Only consume a single replica run from this exact circuit and PVT."""
    if TRIP.findall(text) != [source] or "rcosc_tran " in text:
        raise ValueError("expected one trip log from the same source deck")
    points = {}
    for name in ("vtrip_h", "vtrip_l"):
        values = re.findall(rf"^[ \t]*{name}[ \t]*=[ \t]*(\S+)[ \t]*$", text, re.M)
        if len(values) != 1 or not re.fullmatch(r"[+-]?[0-9.]+(?:[eE][+-]?[0-9]+)?", values[0]):
            raise ValueError(f"expected one numeric {name} in the trip log")
        points[name] = values[0]
    high, low = map(float, points.values())
    if not math.isfinite(high) or not 0 < low < high:
        raise ValueError("invalid trip points")
    return points


def check_pair(text: str) -> None:
    """Check concatenated logs, including the actual literals used by ngspice."""
    if "rcosc_trip " not in text and "rcosc_tran " not in text:
        if text.count("Circuit:") > 1:
            raise ValueError("unmarked concatenated logs: regenerate the split decks")
        return
    runs = list(TRAN.finditer(text))
    if len(runs) != 1 or text.count("Circuit:") > 2:
        raise ValueError("expected one transient log for the trip run")
    tran = runs[0]
    source, high, low = tran.groups()
    points = trip_points(text[:tran.start()], source)
    # ngspice may echo the same number in decimal instead of scientific notation.
    actual = float(high), float(low)
    expected = float(points["vtrip_h"]), float(points["vtrip_l"])
    if TRIP.search(text, tran.end()) or actual != expected:
        raise ValueError("transient and trip logs disagree on the source or trip points")


def ramp_supply(deck: str) -> str:
    """Turn a transient-only deck into a supply-ramp start with a settled window.

    Every replacement must find its target: a silently unchanged card would
    measure the start-up cycles as if they were settled ones.
    """
    def sub(pattern: str, repl: str, text: str) -> str:
        text, n = re.subn(pattern, repl, text, flags=re.M)
        if not n:
            raise ValueError(f"ramp: nothing matches {pattern!r}")
        return text

    deck = sub(r"^Vdd vdd 0 (\S+)$", rf"Vdd vdd 0 PWL(0 0 {RAMP_S:g} \1)", deck)
    deck = sub(r"^(\s*tran \S+) \S+$", rf"\1 {STOP_S:g} uic", deck)
    deck = sub(r"^(\s*meas tran t_\w+ when .*)$", rf"\1 td={SETTLE_S:g}", deck)
    deck = sub(r"AT=1\.1u$", f"AT={STOP_S - 100e-9:g}", deck)
    return sub(r"FROM=600n TO=1\.2u$", f"FROM={SETTLE_S:g} TO={STOP_S:g}", deck)


def split_deck(deck: str, part: str, trip_log: str | None = None, option: str | None = None,
               ramp: bool = False) -> str:
    source = hashlib.sha256(deck.encode()).hexdigest()
    if part == "tran":
        if trip_log and trip_log.count("Circuit:") > 1:
            raise ValueError("expected a single trip run")
        trip = trip_points(trip_log or "", source)
    drop = DUT_CARDS if part == "trip" else REPLICA_CARDS
    out, control = [], False
    for line in deck.splitlines():
        s = line.strip()
        if line.startswith(".control"):
            control = True
            if option:
                out.append(OPTIONS[option])
        if not control:
            if not line.startswith(drop):
                out.append(line)
            continue
        is_dc = s.startswith(("dc ", "meas dc ", "set vth", "set vtl"))
        is_tran = s.startswith(("tran ", "meas tran ", "setplot ", "let vtrip_", "let m_", "print m_"))
        if part == "trip" and is_tran:
            continue
        if part == "tran" and is_dc:
            continue
        out.append(line)
        if part == "trip" and s == ".control":
            out.append(f"  echo rcosc_trip {source}")
        if part == "tran" and s.startswith("tran "):
            out.append(f"  set vth = {trip['vtrip_h']}")
            out.append(f"  set vtl = {trip['vtrip_l']}")
            out.append(f"  echo rcosc_tran {source} $vth $vtl")
    text = "\n".join(out) + "\n"
    return ramp_supply(text) if ramp and part == "tran" else text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("trip", "tran"))
    ap.add_argument("deck", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--trip-log", type=Path)
    ap.add_argument("--option", choices=sorted(OPTIONS))
    ap.add_argument("--ramp", action="store_true", help="tran only: start from a supply ramp")
    args = ap.parse_args()
    if args.part == "tran" and args.trip_log is None:
        ap.error("tran requires --trip-log")
    try:
        deck = args.deck.read_text()
        trip_log = args.trip_log.read_text(errors="replace") if args.trip_log else None
        args.out.write_text(split_deck(deck, args.part, trip_log, args.option, args.ramp))
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
