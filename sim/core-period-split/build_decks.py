#!/usr/bin/env python3
"""Compose the period-split decks for one PVT point set, for `klt sim`.

The decks are the harness's own `compose_deck` output (same model
`.lib` sections, OSDI preload and provenance header as a
`python3 -m harness.cli run` would write), with two changes so they can
run on the batch fleet as a deck-list request:

* `design/rcosc_core.spice` is injected through the harness's
  `extra_subckts` extension point (the fragment discipline forbids an
  `.include` in the testbench) and the testbench fragment itself is
  inlined in place of its `.include` line;
* the PDK paths are rewritten to `$PDK_ROOT/ihp-sg13g2/...`, which the
  fleet runner expands against its own PDK (`klt sim` decks contract).

Variants:
    base      the deck as the manifest declares it (0.05 ns maximum step,
              ngspice's default tolerances, the manifest's `cpar`)
    refined   maximum step halved and reltol/abstol/chgtol tightened tenfold
              (the numerical check of the decision record)
    extracted the base deck with `cpar` replaced by the capacitance
              extracted from layout/ (issue #4's extraction step)

    python3 sim/core-period-split/build_decks.py --variants base,refined
    klt sim sim/core-period-split/klt/decks.request.json --wait-for-capacity 600 \
        -o sim/core-period-split/klt/runs/<stamp>

`--points tt/27/1.2,...` restricts the grid (for the single-point runs);
`--cpar-ff` sets the extracted variant's allowance.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parent
SIM = EXP.parent
sys.path.insert(0, str(SIM))

from harness import pdk as pdk_mod  # noqa: E402
from harness import runner, testbench, toolchain  # noqa: E402
from harness.corners import build_grid, resolve_corners, supply_points  # noqa: E402

DUT = SIM.parent / "design" / "rcosc_core.spice"


def _fleet_paths(deck: str, pdk) -> str:
    root = str(pdk.path).rstrip("/")
    variant = pdk.variant
    return deck.replace(root, f"$PDK_ROOT/{variant}")


def _inline_fragment(deck: str, tb) -> str:
    lines = []
    for line in deck.splitlines():
        if line.startswith(".include ") and line.strip().endswith(str(tb.include_path) + '"'):
            lines.append("* ---- testbench (inlined from testbench/%s) ----" % tb.include_path.name)
            lines.extend(tb.captured_netlist().decode().splitlines())
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def _variant_tb(tb, variant: str, cpar_ff: float | None):
    analyses = list(tb.analyses)
    options = list(tb.options)
    params = dict(tb.params)
    if variant == "refined":
        analyses = [a.replace("tran 0.05n 1.2u", "tran 0.025n 1.2u") for a in analyses]
        options += ["reltol=1e-4", "abstol=1e-13", "chgtol=1e-15"]
    elif variant == "extracted":
        if cpar_ff is None:
            raise SystemExit("--cpar-ff is required for the extracted variant")
        params["cpar"] = f"{cpar_ff:.6g}f"
    return dataclasses.replace(tb, analyses=analyses, options=options, params=params)


def parse_points(spec: str | None, tb, pdk):
    corners = resolve_corners(tb.corners)
    pdk.check_models(corners)
    supplies = supply_points(tb.nominal_supply_v, tb.supply_tolerance)
    points = build_grid(corners, tb.temperatures_c, supplies)
    if not spec:
        return points
    wanted = set()
    for item in spec.split(","):
        c, t, v = item.split("/")
        wanted.add((c, float(t), float(v)))
    return [p for p in points if (p.corner.name, p.temp_c, p.vdd) in wanted]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="base")
    ap.add_argument("--points", default=None, help="tt/27/1.2,ss/-40/1.08 (default: the full grid)")
    ap.add_argument("--cpar-ff", type=float, default=None)
    ap.add_argument("--out", default=str(EXP / "klt"))
    ap.add_argument("--fleet-paths", action="store_true",
                    help="rewrite PDK paths to $PDK_ROOT (for the batch fleet)")
    ap.add_argument("--request", default=None, help="write a deck-list request JSON here")
    args = ap.parse_args()

    tb = testbench.load(EXP / "testbench")
    pdk = pdk_mod.find_pdk(SIM)
    try:
        pins = toolchain.load_pins(SIM)
    except toolchain.PinsError as exc:
        ap.error(str(exc))
    drift = toolchain.pdk_drift(pdk.version, pins)
    if drift:
        ap.error(str(drift))
    points = parse_points(args.points, tb, pdk)
    out = Path(args.out)
    # Read once when there are decks to compose so they all use the same DUT text.
    dut_lines = DUT.read_text().splitlines() if points else []
    decks = []
    for variant in args.variants.split(","):
        vtb = _variant_tb(tb, variant, args.cpar_ff)
        vdir = out / "decks" / variant
        vdir.mkdir(parents=True, exist_ok=True)
        for point in points:
            deck = runner.compose_deck(vtb, pdk, point, num_threads=1, extra_subckts=lambda _pdk: dut_lines)
            deck = _inline_fragment(deck, vtb)
            if args.fleet_paths:
                deck = _fleet_paths(deck, pdk)
            deck_id = f"{variant}__{point.corner_id}"
            path = vdir / f"{deck_id}.spice"
            path.write_text(deck)
            decks.append({"id": deck_id, "deck": path, "timeout_s": 1800})
    if args.request:
        request = {
            "backend": "batch",
            "models": {"pdk": pdk.variant},
            "decks": decks,
            "options": {"timeout_s": 1800},
        }
        req = Path(args.request)
        for entry in decks:
            entry["deck"] = str(Path(entry["deck"]).resolve().relative_to(req.parent.resolve()))
        req.write_text(json.dumps(request, indent=2) + "\n")
        print(f"wrote {len(decks)} decks and {args.request}")
    else:
        print(f"wrote {len(decks)} decks under {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
