#!/usr/bin/env python3
"""Split a period-split deck into a trip-point deck and a transient deck.

For points whose combined deck does not converge (issue #4: ss and fs at
1.08 V, -40 and 27 C), the free-running DUT and the replica's DC sweep
cannot share one circuit. `trip` keeps the replica only and runs the two DC
sweeps. `tran` keeps the DUT only and takes the trip points from the trip
run's log as literals; `--option` adds a convergence card.

    python3 split_decks.py trip <deck> <out>
    python3 split_decks.py tran <deck> <out> --trip-log <log> --option klu|nodeset

Concatenating the two units' logs gives the log `analyze.py` reads.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

OPTIONS = {
    "klu": ".option klu",
    "nodeset": ".nodeset v(xdut.nb)=0.28 v(xdut.nbp)=0.75",
}
DUT_CARDS = ("XDUT ", "Cpar ", "CL ", "Bdd ", "Bo ")
REPLICA_CARDS = ("Vr ", "Vc ", "XREP ", "Br ")


def split_deck(deck: str, part: str, trip: dict[str, str] | None = None, option: str | None = None) -> str:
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
        is_dc = s.startswith(("dc ", "meas dc ", "set vth", "set vtl", "let m_vtrip", "print m_vtrip"))
        is_tran = s.startswith(("tran ", "meas tran ", "setplot ", "let m_iq", "print m_iq"))
        if part == "trip" and is_tran:
            continue
        if part == "tran" and is_dc:
            continue
        out.append(line)
        if part == "tran" and s.startswith("tran "):
            out.append(f"  set vth = {trip['vtrip_h']}")
            out.append(f"  set vtl = {trip['vtrip_l']}")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("trip", "tran"))
    ap.add_argument("deck", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--trip-log", type=Path)
    ap.add_argument("--option", choices=sorted(OPTIONS))
    args = ap.parse_args()
    trip = None
    if args.part == "tran":
        text = args.trip_log.read_text(errors="replace")
        trip = {k: re.search(rf"^{k}\s*=\s*(\S+)", text, re.M).group(1) for k in ("vtrip_h", "vtrip_l")}
    args.out.write_text(split_deck(args.deck.read_text(), args.part, trip, args.option))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
