# Held-code frequency on the revised schematic (#48)

**Verdict: FAIL at ±2.5 %. FAIL at the ±1.2 % stretch.** #48 stays open.

**Conditions of every figure below.** Schematic, not extracted. One code per
joint corner, selected at 25 °C and 1.20 V as the code whose frequency is
nearest 16 MHz (lower code on a tie) and then held. 1.08 / 1.20 / 1.32 V ×
−40, −15, 0, 25, 55, 85, 105, 125 °C. MOS tt/ff/ss/fs/sf × resistor
typ/bcs/wcs × capacitor typ/bcs/wcs. 20 fF on `out`, 50 fF on `cap`, 0.27 fF
per bank bottom plate, ideal static trim drives. No mismatch. Error is
`f/16 MHz − 1` and includes the calibration residual. `f` is 20 cycles between
rising output crossings 10 and 30 at half the actual supply.

- Circuit: commit `da1691140697fe49dd1c3e639e6d3eda529f731f`
- `design/rcosc_core.spice` sha256 `86e036d6d3e701a43d088b9911984ca38edfd9649523b93b452eca9707f7e006`
- `design/netlist/rcosc_trim.spice` sha256 `c550874766e6aeab943c74cbbf9090756fd5cf27bc3a630b1de87245bf6e082b`

This is **not** a passing schematic to hand to #49 / #50 as a met target.

## Result over 1,080 points

| | Baseline (af41e1a) | Revised |
|---|---:|---:|
| Minimum error | −7.790 % (ff/wcs/typ, code 103, 1.08 V, −40 °C) | −3.052 % (ss/wcs/bcs, code 84, 1.08 V, −40 °C) |
| Maximum error | +33.654 % (ff/wcs/bcs, code 137, 1.32 V, 125 °C) | +3.158 % (sf/wcs/bcs, code 97, 1.32 V, 125 °C) |
| Points outside ±2.5 % | 758 | 83 (19 corners) |
| Points outside ±1.2 % | 877 | 691 (45 corners) |
| 25 °C supply slice | −6.166 / +6.513 % | −2.749 / +2.047 % |
| 1.20 V temperature slice | −4.425 / +22.452 % | −0.831 / +1.266 % |
| Points oscillating | 1,080 | 1,080 |

The swing check (window maximum ≥ 0.9 VDD and minimum ≤ 0.1 VDD between 1 and
1.9 µs) passes at all points. It reads window extrema, not every cycle.

**Baseline replay.** The recorded crossings
([`supply.csv`](../../../trim-bank/records/20261230-131945-5c49ccb/supply.csv),
135 real-switch rows) give −6.165 % (fs/bcs/bcs, code 213, 1.08 V) to
+6.513 % (ff/wcs/wcs, code 75, 1.32 V), with 45 of 45 corners missing at some
supply. The fresh baseline run here ([`baseline/`](baseline/grid.csv)) gives
−6.166 / +6.513 % at 25 °C and the same 45 of 45.

## Failing points and limiting terms

[`grades.json`](grades.json) lists all 83 with corner, code, voltage and
temperature.

- **66 low, all at 1.08 V**, mostly ss and sf corners. The limit is comparator
  delay: the timing node's overshoot past the thresholds is a larger fraction
  of the window at low supply. With both comparators ideal the five-corner
  comparison below has −0.52 / +0.37 % supply drift.
- **17 high, all at 1.32 V and 105 or 125 °C.** See the settling limitation:
  the one long probe of the worst point moves inside the bound.

## Settling limitation

The frequency is not fully settled in the 20-cycle window at hot. The two
ten-cycle halves differ by up to 0.937 % (ff/wcs/wcs, 1.32 V, 125 °C); 154
points differ by more than 0.1 %, 81 by more than 0.2 %. Two single-point
transients to 14 µs ([`settle.py`](settle.py), [`settle.txt`](settle.txt)):

| Point (1.32 V, 125 °C) | cycles 10–30 | cycles 60–80 | cycles 180–200 |
|---|---:|---:|---:|
| sf/wcs/bcs, code 97 | 16.5053 MHz (+3.16 %) | 16.4625 (+2.89 %) | 16.3670 (+2.29 %) |
| ff/wcs/wcs, code 52 | 16.1402 (+0.88 %) | 16.0599 (+0.37 %) | 16.0599 (+0.37 %) |

So the hot figures are not strict steady state, and the 17 high failures may
be overstated. Only these two points were run long; no verdict is changed by
them. The cause is not isolated. Slow charging of the off-switch bottom plates
is a hypothesis; if it is right, the 25 °C calibration has a much longer time
constant that these transients do not reach. The baseline bench has the same
window. The 66 low failures do not depend on this question.

## Attribution

[`attribution.json`](attribution.json): five joint corners (tt/typ/typ,
ff/wcs/wcs, fs/bcs/bcs, ss/wcs/wcs, sf/typ/typ), code 128, 3 V × −40/25/125 °C,
each variant relative to its own 1.20 V, 25 °C value. Spans are max − min.
The deck generator is [`attribution.py`](../../attribution.py).

| Baseline variant | Supply at 25 °C (%) | Temperature at 1.20 V (%) |
|---|---:|---:|
| as committed at af41e1a | −6.31 / +6.38 | −4.36 / +22.69 |
| ideal high comparator | −2.24 / +1.62 | −1.73 / +0.80 |
| ideal low comparator | −5.19 / +5.40 | −3.97 / +19.56 |
| both ideal | −0.55 / +0.39 | −4.33 / +1.02 |
| constant bias current | −6.19 / +7.20 | −5.02 / +25.87 |
| ideal timing resistor | −6.19 / +6.43 | −5.14 / +24.90 |
| ideal trim switches | −6.44 / +6.41 | −4.45 / +23.77 |

| Contribution (span, percentage points) | Supply | Temperature |
|---|---:|---:|
| High comparator alone (baseline − ideal high) | 8.83 | 24.52 |
| Low comparator alone (baseline − ideal low) | 2.10 | 3.52 |
| Interaction of the two | 0.82 | −6.34 |
| Unexplained residual with both ideal | 0.94 | 5.35 |

The last row is what remains in the divider, latch, drive, R, C and bank. It
is not broken down further. Bias, resistor and switch substitutions do not
reduce either span.

The high comparator's temperature term is visible at one corner: at ff/wcs/wcs,
1.20 V, code 75, the node turns around at 0.7904 V at 25 °C and 0.7175 V at
125 °C against a 0.800 V tap (local single-point probes).

## Changes, applied cumulatively to the baseline

| Step | Supply at 25 °C (%) | Temperature at 1.20 V (%) | All nine V×T (%) |
|---|---:|---:|---:|
| baseline | −6.31 / +6.38 | −4.36 / +22.69 | −7.59 / +33.91 |
| 1 second stage on the high comparator | −2.90 / +1.84 | −4.23 / +1.47 | −8.73 / +3.37 |
| 2 shorter comparator channels | −3.01 / +2.24 | −0.29 / +1.02 | −3.75 / +2.79 |
| 3 bias resistor 170 → 110 µm | −2.83 / +2.09 | −0.42 / +0.81 | −3.31 / +2.42 |
| 4 ladder 1:2:1 and R_tim 78 → 50 µm | −2.48 / +1.83 | −0.27 / +2.09 | −2.76 / +4.18 |
| 5 low-comparator tail 10 → 20 µm | −2.42 / +1.79 | −0.42 / +1.22 | −2.66 / +3.07 |

## Code selection and trim span

All 45 corners bracket 16 MHz between codes 0 and 255: the slowest code 0 is
17.472 MHz (ss/wcs/wcs) and the fastest code 255 is 14.923 MHz (ff/bcs/bcs).
[`range.csv`](range.csv). Five codes around each period interpolation were
measured; every selection has both neighbours measured
([`cal.csv`](cal.csv), [`calibration.json`](calibration.json)). Codes run from
32 to 212, all interior. The largest residual is 0.106 %.

All 256 codes were swept at tt/typ/typ, ff/bcs/bcs and ss/wcs/wcs
([`sweep.csv`](sweep.csv)): strictly monotonic, steps 0.156 % to 0.287 %, and
the exhaustive nearest code equals the windowed one (107, 212, 32). The other
42 corners rest on the measured bracket and on monotonicity, not on a 256-code
sweep. The step sweep was not repeated at the refined solver setting.

## Supply current

At tt/typ/typ, 1.20 V, 25 °C, held code: 58.1 → 90.6 µA. Over the grid:
37–115 → 58–144 µA. Mean over 1–1.9 µs, grouped bank, so trim-gate current is
not represented.

## Per corner

| MOS / R / C | Code | Residual % | Min % (V, °C) | Max % (V, °C) | Failing of 24 |
|---|---:|---:|---|---|---:|
| tt/typ/typ | 107 | -0.058 | -2.402 (1.08, -40) | +1.787 (1.32, -40) | 0 |
| tt/typ/bcs | 142 | -0.004 | -2.345 (1.08, -40) | +1.818 (1.32, -40) | 0 |
| tt/typ/wcs | 79 | -0.058 | -2.408 (1.08, -40) | +1.808 (1.32, -40) | 0 |
| tt/bcs/typ | 156 | +0.074 | -2.234 (1.08, -40) | +1.865 (1.32, -40) | 0 |
| tt/bcs/bcs | 198 | -0.031 | -2.329 (1.08, -40) | +1.734 (1.32, -40) | 0 |
| tt/bcs/wcs | 123 | +0.093 | -2.221 (1.08, -40) | +1.904 (1.32, -40) | 0 |
| tt/wcs/typ | 66 | +0.030 | -2.368 (1.08, -40) | +1.928 (1.32, -40) | 0 |
| tt/wcs/bcs | 96 | +0.067 | -2.325 (1.08, -40) | +1.942 (1.32, -40) | 0 |
| tt/wcs/wcs | 42 | +0.058 | -2.347 (1.08, -40) | +1.979 (1.32, -40) | 0 |
| ff/typ/typ | 118 | +0.065 | -1.997 (1.08, -40) | +1.865 (1.32, 105) | 0 |
| ff/typ/bcs | 155 | -0.025 | -2.081 (1.08, -40) | +1.829 (1.32, 105) | 0 |
| ff/typ/wcs | 89 | +0.063 | -2.002 (1.08, -40) | +1.827 (1.32, 105) | 0 |
| ff/bcs/typ | 169 | +0.002 | -2.032 (1.08, -40) | +1.943 (1.32, 105) | 0 |
| ff/bcs/bcs | 212 | -0.022 | -2.053 (1.08, -40) | +1.983 (1.32, 105) | 0 |
| ff/bcs/wcs | 135 | -0.021 | -2.058 (1.08, -40) | +1.875 (1.32, 105) | 0 |
| ff/wcs/typ | 77 | -0.029 | -2.395 (1.08, 125) | +1.694 (1.32, 85) | 0 |
| ff/wcs/bcs | 108 | +0.057 | -2.083 (1.08, 125) | +1.808 (1.32, 85) | 0 |
| ff/wcs/wcs | 52 | -0.005 | -2.543 (1.08, 125) | +1.702 (1.32, 85) | 1 |
| ss/typ/typ | 95 | -0.071 | -3.008 (1.08, -40) | +2.275 (1.32, -40) | 6 |
| ss/typ/bcs | 129 | -0.083 | -3.012 (1.08, -40) | +2.238 (1.32, -40) | 6 |
| ss/typ/wcs | 68 | -0.047 | -2.991 (1.08, -40) | +2.321 (1.32, -40) | 6 |
| ss/bcs/typ | 143 | +0.057 | -2.808 (1.08, -40) | +2.358 (1.32, -40) | 4 |
| ss/bcs/bcs | 183 | +0.044 | -2.814 (1.08, -40) | +2.321 (1.32, -40) | 4 |
| ss/bcs/wcs | 112 | -0.097 | -2.962 (1.08, -40) | +2.219 (1.32, -40) | 6 |
| ss/wcs/typ | 55 | -0.024 | -3.051 (1.08, -40) | +2.365 (1.32, -40) | 7 |
| ss/wcs/bcs | 84 | -0.034 | -3.052 (1.08, -40) | +2.329 (1.32, -40) | 6 |
| ss/wcs/wcs | 32 | +0.006 | -3.029 (1.08, -40) | +2.419 (1.32, -40) | 7 |
| fs/typ/typ | 106 | +0.106 | -2.160 (1.08, 25) | +2.037 (1.32, -40) | 0 |
| fs/typ/bcs | 142 | -0.066 | -2.312 (1.08, 25) | +1.837 (1.32, -40) | 0 |
| fs/typ/wcs | 79 | -0.097 | -2.367 (1.08, 25) | +1.850 (1.32, -40) | 0 |
| fs/bcs/typ | 156 | -0.009 | -2.283 (1.08, 25) | +1.873 (1.32, -40) | 0 |
| fs/bcs/bcs | 197 | +0.044 | -2.218 (1.08, 25) | +1.905 (1.32, -40) | 0 |
| fs/bcs/wcs | 123 | +0.020 | -2.265 (1.08, 25) | +1.924 (1.32, -40) | 0 |
| fs/wcs/typ | 66 | +0.011 | -2.426 (1.08, 125) | +1.982 (1.32, -40) | 0 |
| fs/wcs/bcs | 96 | +0.036 | -2.336 (1.08, 125) | +1.984 (1.32, -40) | 0 |
| fs/wcs/wcs | 42 | +0.050 | -2.433 (1.08, 125) | +2.044 (1.32, -40) | 0 |
| sf/typ/typ | 107 | +0.063 | -2.532 (1.08, -40) | +3.151 (1.32, 125) | 3 |
| sf/typ/bcs | 143 | -0.059 | -2.643 (1.08, -40) | +3.044 (1.32, 125) | 3 |
| sf/typ/wcs | 79 | +0.052 | -2.547 (1.08, -40) | +3.127 (1.32, 125) | 3 |
| sf/bcs/typ | 157 | +0.011 | -2.519 (1.08, -40) | +3.033 (1.32, 125) | 3 |
| sf/bcs/bcs | 199 | -0.060 | -2.582 (1.08, -40) | +2.979 (1.32, 125) | 2 |
| sf/bcs/wcs | 124 | -0.002 | -2.536 (1.08, -40) | +3.006 (1.32, 125) | 3 |
| sf/wcs/typ | 67 | -0.091 | -2.749 (1.08, -40) | +3.063 (1.32, 125) | 4 |
| sf/wcs/bcs | 97 | -0.015 | -2.671 (1.08, -40) | +3.158 (1.32, 125) | 4 |
| sf/wcs/wcs | 43 | -0.100 | -2.763 (1.08, -40) | +3.041 (1.32, 125) | 5 |

## Provenance and replay

PDK IHP-Open-PDK 0.3.0. The batch fleet ran ngspice-47 under klt 0.10.9; job
ids, model file and OSDI hashes and artifact hashes are in
[`provenance.json`](provenance.json). The model hashes are of the pinned local
install. `evidence.tar.xz` holds every submitted deck (netlist, loads, model
sections, solver options) and its stdout with the raw crossings.

From the repository root, replay the grades from the committed tables:

```sh
R=sim/held-code/records/20261231-152500-da16911
python3 sim/held-code/held_code.py grade $R/grid.csv $R/codes.json /tmp/g.json && cmp /tmp/g.json $R/grades.json
python3 sim/held-code/held_code.py grade $R/baseline/grid.csv $R/baseline/codes.json /tmp/b.json && cmp /tmp/b.json $R/baseline/grades.json
```

The [runbook](../../README.md) gives the commands for a fresh simulation.
