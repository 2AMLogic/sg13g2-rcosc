# Steady-state pilot for five corners on both cores (#48)

**Provisional results.** This pilot covers five of 45 corners and ten of
256 codes per corner. The revised core shows excursions beyond ±2.5 %.
The C5 grade remains pending under #48.

**Conditions of every figure below.** Schematic, not extracted. Trim bank of
record 0010 (`design/netlist/rcosc_trim.spice`, sha256 `595f252c…f1b7a0`).
Revised core `design/rcosc_core.spice` (sha256 `86e036d6…f7e006`); baseline
core from `dcbc37c`. Trim code chosen using calibration at 25 °C / 1.20 V and **held** over
1.08 / 1.20 / 1.32 V and −40, −15, 0, 25, 55, 85, 105, 125 °C. Joint MOS /
resistor / capacitor corners. 20 fF on `out`, 50 fF on `cap`, 0.27 fF per bank
bottom plate, ideal static trim drives, no mismatch. IHP-Open-PDK 0.3.0, ngspice
47, `reltol=1e-4`, maximum step 0.1 ns. Error is `f/16 MHz − 1` including the
calibration residual. `f` is the provisional steady-state interval of
[`steady.py`](../../steady.py), 20 cycles between rising crossings at half the
supply.

## Result

| Core | Points with intervals | Estimated held-code error | Provisionally outside ±2.5 % | Straddling ±2.5 % | Provisionally outside ±1.2 % |
|---|---:|---|---:|---:|---:|
| Revised | 120 of 120 | **−3.10 % / +2.98 %** | 11 | 1 | 76 |
| Baseline | 120 of 120 | −7.32 % / +30.14 % | 81 | 0 | 94 |

The revised minimum is conditional on holding code 48 at ss/wcs/typ,
1.08 V, −40 °C. The revised maximum is sf/typ/typ code 90 at 1.32 V, 125 °C.
Every grid interval is in `*-grid.csv` / `*-retry.csv`. Per-corner extrema
and the ambiguity are in `summary.json`.

At revised ss/wcs/typ, the distance from 16 MHz is 17.993–23.957 kHz for
code 48 and 22.890–28.853 kHz for code 49. Both can be nearest under the
intervals, so the 24 points at this corner and their contributions to the
extrema and counts are conditional on holding the archived code 48.
The other grid codes are the unique nearest choices within the ten measured
codes and the provisional intervals. The table below gives the held codes.

## Supply and temperature contributions

Percent of 16 MHz, from interval midpoints. Each column is a measured difference
from that corner's 25 °C / 1.20 V point. "Residual" is what the worst point
keeps after adding the calibration error and both single-variable slices, that
is, the supply × temperature interaction.

| Core | Corner | Code | Cal. error | Supply 1.08 / 1.32 V at 25 °C | Temperature −40 / 125 °C at 1.20 V | Worst point | Residual |
|---|---|---:|---:|---|---|---|---:|
| revised | ss/wcs/typ | 48 | +0.13 | -2.66 / +1.97 | -0.15 / -0.27 | -3.08 at 1.08 V, -40 C | -0.40 |
| revised | ss/bcs/wcs | 94 | +0.06 | -2.60 / +1.90 | -0.06 / -0.20 | -2.94 at 1.08 V, -40 C | -0.34 |
| revised | fs/wcs/wcs | 40 | -0.09 | -2.20 / +1.58 | +0.14 / -0.85 | -2.55 at 1.08 V, 125 C | +0.59 |
| revised | sf/typ/typ | 90 | +0.07 | -2.15 / +1.75 | -0.26 / +1.06 | +2.97 at 1.32 V, 125 C | +0.09 |
| revised | tt/typ/typ | 90 | -0.00 | -2.03 / +1.59 | -0.04 / +0.02 | -2.37 at 1.08 V, -40 C | -0.29 |
| baseline | ss/wcs/typ | 42 | -0.05 | -4.41 / +3.65 | -0.15 / +3.74 | +9.68 at 1.32 V, 125 C | +2.34 |
| baseline | ss/bcs/wcs | 86 | -0.04 | -4.41 / +3.58 | +0.05 / +2.94 | +8.76 at 1.32 V, 125 C | +2.28 |
| baseline | fs/wcs/wcs | 50 | -0.04 | -5.80 / +6.27 | -3.39 / +19.78 | +30.12 at 1.32 V, 125 C | +4.10 |
| baseline | sf/typ/typ | 88 | +0.05 | -3.60 / +3.20 | -0.48 / +5.35 | +11.24 at 1.32 V, 125 C | +2.64 |
| baseline | tt/typ/typ | 91 | -0.10 | -4.07 / +4.08 | -1.00 / +10.79 | +18.87 at 1.32 V, 125 C | +4.10 |

In the revised core supply is the dominant term: −2.0 to −2.7 % at 1.08 V and
+1.6 to +2.0 % at 1.32 V. A repair has to reduce supply sensitivity first.
The split between devices (comparator delay, ladder, reset) was not re-measured;
record 0011's attribution is on the earlier bank and early windows.

## Why the earlier frequencies were high

Each switched-off trim unit leaves its bottom plate floating. After the
`.ic v(vc)=0` release the node sits well above its leakage equilibrium and
creeps down for much longer than any window used so far. The archived point
`tt-wcs-wcs-043-1.20--015`, which the old 20 ppm rule accepted at D = 4 µs:

| Run | 4 µs | 32 µs | 64 µs | 132 µs |
|---|---:|---:|---:|---:|
| from release, MHz | 15.9993 | 15.9974 | 15.9951 | 15.9905 |
| node started below, MHz | 15.8142 | 15.8189 | 15.8223 | 15.8268 |
| node started above, MHz | 15.8405 | 15.8399 | 15.8393 | 15.8382 |

The bisection bounds this point at 15.824–15.829 MHz, so the release reading is
about **1.1 % high**, not the 515 ppm the earlier record could see. Runs from
both sides close on the interval. This affects every frequency in the earlier
`held-code` records. Other benches that read frequency soon after an `.ic`
release with units switched off are likely affected the same way; this was not
checked.

## Validation of the measurement

The bisection is compared with long transients that simply run:

| Point (tt/wcs/wcs, code 43, 1.20 V) | Bisection, raw | Long run from below, 132 µs | Long run from above, 132 µs | From release, 132 µs |
|---|---|---:|---:|---:|
| −15 °C (table above, fleet) | inside the reported 15.824–15.829 | 15.8268 | 15.8382 (still falling) | 15.9905 |
| 25 °C (`probe/`, local bisection) | 15.82555–15.82692 | 15.82735 | 15.82813 | 15.9301 |

A run from below should stay at or below steady state. At 25 °C it reads
27 ppm above the raw upper edge. `steady.py` widens every interval by a
provisional 100 ppm on each side, including those in the results above.
The independent comparison covers two temperatures of one corner at 1.20 V.
The 18-deck `pilot.py long` batch job submitted at 22:43 UTC was cancelled at
the session deadline before it produced validation at low supply.
The single-slow-state assumption and the allowance still require validation
at limiting cold and hot points, including from the physical release.

Intervals wider than 100 ppm before widening are labelled `too_wide`. The
largest widened interval in the pilot is under 500 ppm. The intervals and
counts are provisional, including at points near either bound. For example,
the baseline upper edge at sf/typ/typ code 88, 1.32 V, −40 °C is only
7.44 ppm of target inside +2.5 %.

## Not done

- The other 40 corners and the other 246 codes per corner.
- A repair of the supply sensitivity, or of the floating-node drift.
- Re-attribution of the drift to individual devices.

## Provenance and replay

Decks were generated by `held_code.deck` at `52577ec` for both cores, with a
5 µs transient and a bisection start of `x0 = −0.6 V`. The 14 baseline points
whose equilibrium lay below that start were reported `unbracketed` and re-run with `x0 = −0.9 V`
(`baseline-retry.csv`). New decks use −0.9 V and a 7 µs transient. The 100 ppm
widening is applied at collection. All runs were on the Spot batch fleet
except `probe/bisect-25C.*`.

```sh
set -eu
R=sim/held-code/records/20261231-210000-52577ec
D=$(mktemp -d)
tar -xJf "$R/evidence.tar.xz" -C "$D"
mkdir "$D/o"
python3 "$R/replay.py" "$D" "$D/o"
for f in "$R"/*.csv "$R/summary.json"; do cmp "$D/o/$(basename "$f")" "$f"; done
```

To run the pilot with current decks, use `pilot.py cal`, then `grid`, and
`archive` or `long` for independent checks. Submit each request with `klt sim`
and collect with `held_code.py collect` between stages. `pilot.py report`
checks that the grid covers the exact corner, held code, supply and
temperature combinations before reporting.

`pilot.py retry` generates a request only for unbracketed points whose missing
lower side can be tested from a new starting voltage. It compares the proposed
deck with the executed grid deck's SHA-256 and checks the first run's initial voltage.
Points already tried at −0.9 V remain unbracketed in the grid report. If a
previous retry request exists and no decks qualify, the command exits with
an error and identifies the old request.
