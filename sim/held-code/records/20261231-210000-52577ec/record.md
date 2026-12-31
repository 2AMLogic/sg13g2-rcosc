# Steady-state pilot: five corners, both cores (#48)

**Not the C5 grade.** Five of 45 corners, ten of 256 codes per corner. The
revised core already misses ±2.5 % at measured points, so this schematic does
not meet the target; #48 stays open.

**Conditions of every figure below.** Schematic, not extracted. Trim bank of
record 0010 (`design/netlist/rcosc_trim.spice`, sha256 `595f252c…f1b7a0`).
Revised core `design/rcosc_core.spice` (sha256 `86e036d6…f7e006`); baseline
core from `dcbc37c`. Trim code selected at 25 °C / 1.20 V and **held** over
1.08 / 1.20 / 1.32 V and −40, −15, 0, 25, 55, 85, 105, 125 °C. Joint MOS /
resistor / capacitor corners. 20 fF on `out`, 50 fF on `cap`, 0.27 fF per bank
bottom plate, ideal static trim drives, no mismatch. IHP-Open-PDK 0.3.0, ngspice
47, `reltol=1e-4`, maximum step 0.1 ns. Error is `f/16 MHz − 1` including the
calibration residual. `f` is the steady-state interval of
[`steady.py`](../../steady.py), 20 cycles between rising crossings at half the
supply.

## Result

| Core | Settled points | Held-code error | Measured outside ±2.5 % | Straddling ±2.5 % | Outside ±1.2 % | Grade |
|---|---:|---|---:|---:|---:|---|
| Revised | 120 of 120 | **−3.10 % / +2.98 %** | 11 | 1 | 76 | **FAIL** both |
| Baseline | 120 of 120 | −7.32 % / +30.14 % | 81 | 0 | 94 | FAIL both |

Revised extremes: ss/wcs/typ code 48 at 1.08 V, −40 °C (low); sf/typ/typ code
90 at 1.32 V, 125 °C (high). Failing points and every interval are in
`*-grid.csv` / `*-retry.csv`; per-corner extremes are in `summary.json`.

Selected codes (nearest of the ten measured; both sides of 16 MHz are measured,
the other 246 codes are not): see the `code` column below. They are 3 to 5 codes
below the early-window screen's for the revised core.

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

A run from below should never read above the steady state. At 25 °C it reads
27 ppm above the raw upper edge, so the raw edges are not exact to better than
about that. `steady.py` widens every interval by 100 ppm on each side for this
reason, and all bisection figures in the Result and contribution tables include
that widening. It is checked at these two temperatures of one corner only. **No
independent long run at a low-supply limiting point, hot or cold, was
obtained**: the `pilot.py long` batch job (18 decks, submitted 22:43 UTC) was
still running when the session's time ran out, was cancelled, and contributes
nothing here. The bisection also assumes a single slow state.

Intervals wider than 100 ppm before widening are labelled `too_wide` (slow cold
points; the widest reported here is under 500 ppm). They are still bounds, and
the grade uses the whole interval.

## Not done

- The other 40 corners and the other 246 codes per corner.
- A repair of the supply sensitivity, or of the floating-node drift.
- Re-attribution of the drift to individual devices.

## Provenance and replay

Decks were generated by `held_code.deck` at `52577ec` for both cores, with a
bisection start of `x0 = −0.6 V`. The 14 baseline points whose equilibrium lay
below that start were reported `unbracketed` and re-run with `x0 = −0.9 V`
(`baseline-retry.csv`), which is the committed value; regenerated decks
therefore differ from the archived ones in that bound. The 100 ppm widening is
applied at collection, so it does not change any deck. All runs were on the Spot
batch fleet except `probe/bisect-25C.*`.

```sh
set -eu
R=sim/held-code/records/20261231-210000-52577ec
D=$(mktemp -d)
tar -xJf "$R/evidence.tar.xz" -C "$D"
mkdir "$D/o"
python3 "$R/replay.py" "$D" "$D/o"
for f in "$R"/*.csv "$R/summary.json"; do cmp "$D/o/$(basename "$f")" "$f"; done
```

To run it again, from the repository root: `pilot.py cal`, then `grid`, then
`retry WORK baseline`, `archive` and `long`, submitting each request with
`klt sim` and collecting with `held_code.py collect` between stages (see
`pilot.py`).
