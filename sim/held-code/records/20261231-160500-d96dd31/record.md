# Held-code frequency on the revised core with the merged trim bank (#48)

**Verdict: FAIL at ±2.5 %. FAIL at the ±1.2 % stretch.** #48 stays open.

This supersedes [20261231-152500-da16911](../20261231-152500-da16911/record.md)
as the grade of the current circuit. That record used the trim bank before #49
(1.35 µm units, 10.5 µm fixed MIM); its attribution and screening still
describe why the core was changed.

**Conditions of every figure below.** Schematic, not extracted. One code per
joint corner, selected at 25 °C and 1.20 V as the code nearest 16 MHz (lower
code on a tie) and then held. 1.08 / 1.20 / 1.32 V × −40, −15, 0, 25, 55, 85,
105, 125 °C. MOS tt/ff/ss/fs/sf × resistor typ/bcs/wcs × capacitor
typ/bcs/wcs. 20 fF on `out`, 50 fF on `cap`, 0.27 fF per bank bottom plate,
ideal static trim drives, `ctim_l=9.5u`. No mismatch. Error is `f/16 MHz − 1`,
calibration residual included. `f` is 20 cycles between rising output
crossings 10 and 30 at half the actual supply.

- Circuit: commit `d96dd315fbc7469d0b23d997f6fd9459c5d07255`
- `design/rcosc_core.spice` sha256 `86e036d6d3e701a43d088b9911984ca38edfd9649523b93b452eca9707f7e006`
- `design/netlist/rcosc_trim.spice` sha256 `595f252c40165934f069b6272403f5494f83e4e1890fba7704bac557fcf1b7a0`

This is **not** a passing schematic to hand to #50 as a met target.

## Result over 1,080 points

The baseline is the core at origin/main `dcbc37c` on the same merged bank, with
its own 45 selections.

| | Baseline core | Revised core |
|---|---:|---:|
| Minimum error | -7.740 % (ff/wcs/typ, code 90, 1.08 V, -40 °C) | -3.100 % (ss/wcs/wcs, code 35, 1.08 V, -40 °C) |
| Maximum error | +33.792 % (ff/wcs/bcs, code 116, 1.32 V, 125 °C) | +3.226 % (sf/typ/typ, code 93, 1.32 V, 125 °C) |
| Points outside ±2.5 % (corners) | 760 (45) | 78 (19) |
| Points outside ±1.2 % (corners) | 876 (45) | 687 (45) |
| 25 °C supply slice | -6.209 / +6.536 % | -2.821 / +2.130 % |
| 1.20 V temperature slice | -4.360 / +22.523 % | -0.847 / +1.325 % |
| Points oscillating | 1080 | 1080 |

Window maximum ≥ 0.9 VDD and minimum ≤ 0.1 VDD (1–1.9 µs, not per cycle):
1080 of 1,080 revised points.

## Failing points and limiting terms

[`grades.json`](grades.json) lists each with corner, code, voltage and
temperature. 61 are low (supplies [1.08] V) and 17 are high
((V, °C): [[1.32, 105], [1.32, 125]]). The low side is comparator delay: the timing node's
overshoot past the thresholds is a larger fraction of the window at low supply.

## Settling limitation

The two ten-cycle halves of the window differ by up to 1.213 %;
158 points differ by more than 0.1 % and 81 by more than 0.2 %, so hot
figures are not strict steady state. Long transients on the previous bank moved
the worst hot point from +3.16 % to +2.29 %
([earlier record](../20261231-152500-da16911/record.md#settling-limitation)).
They were not repeated on this bank.

## Code selection and trim span

The slowest code 0 is 18.110 MHz and the fastest code 255 is 13.664 MHz.
Codes run 35 to 175, all interior; largest residual 0.141 %.
Every selection has both neighbours measured ([`cal.csv`](cal.csv),
[`calibration.json`](calibration.json)). All 256 codes were swept at three
corners ([`sweep.csv`](sweep.csv)); the exhaustive nearest code equals the
windowed selection there. The other 42 corners rest on the measured bracket and
monotonicity.

| Swept corner | Strictly monotonic, ≤ 0.5 % | Step range (%) | Nearest code of 0–255 |
|---|---|---:|---:|
| tt/typ/typ | yes | 0.187 – 0.363 | 93 |
| ff/bcs/bcs | yes | 0.182 – 0.345 | 175 |
| ss/wcs/wcs | yes | 0.191 – 0.378 | 35 |

`core_campaign.py`'s `range` stage now runs to 3.6 µs: with the merged bank
ss/wcs/wcs code 255 had no 30th crossing within 3.2 µs.

## Supply current

tt/typ/typ, 1.20 V, 25 °C, held code: 58.1 → 90.6 µA. Over the grid
37–115 → 58–144 µA. Grouped bank; trim-gate current not represented.

## Per corner

| MOS / R / C | Code | Residual % | Min % (V, °C) | Max % (V, °C) | Failing of 24 |
|---|---:|---:|---|---|---:|
| tt/typ/typ | 93 | +0.021 | -2.335 (1.08, -40) | +1.887 (1.32, -40) | 0 |
| tt/typ/bcs | 120 | -0.014 | -2.362 (1.08, -40) | +1.830 (1.32, -40) | 0 |
| tt/typ/wcs | 72 | -0.102 | -2.458 (1.08, -40) | +1.780 (1.32, -40) | 0 |
| tt/bcs/typ | 132 | +0.021 | -2.293 (1.08, -40) | +1.830 (1.32, -40) | 0 |
| tt/bcs/bcs | 164 | -0.063 | -2.368 (1.08, -40) | +1.723 (1.32, -40) | 0 |
| tt/bcs/wcs | 107 | -0.045 | -2.362 (1.08, -40) | +1.780 (1.32, -40) | 0 |
| tt/wcs/typ | 61 | +0.055 | -2.353 (1.08, -40) | +1.972 (1.32, -40) | 0 |
| tt/wcs/bcs | 84 | +0.043 | -2.358 (1.08, -40) | +1.938 (1.32, -40) | 0 |
| tt/wcs/wcs | 43 | -0.031 | -2.441 (1.08, -40) | +1.903 (1.32, -40) | 0 |
| ff/typ/typ | 102 | +0.072 | -2.000 (1.08, -40) | +1.900 (1.32, 105) | 0 |
| ff/typ/bcs | 130 | +0.038 | -2.028 (1.08, -40) | +1.900 (1.32, 105) | 0 |
| ff/typ/wcs | 80 | +0.004 | -2.069 (1.08, -40) | +1.807 (1.32, 105) | 0 |
| ff/bcs/typ | 142 | +0.026 | -2.017 (1.08, -40) | +1.968 (1.32, 105) | 0 |
| ff/bcs/bcs | 175 | -0.032 | -2.070 (1.08, -40) | +1.950 (1.32, 105) | 0 |
| ff/bcs/wcs | 116 | -0.016 | -2.061 (1.08, -40) | +1.895 (1.32, 105) | 0 |
| ff/wcs/typ | 70 | -0.085 | -2.474 (1.08, 125) | +1.655 (1.32, 85) | 0 |
| ff/wcs/bcs | 94 | -0.094 | -2.343 (1.08, 125) | +1.659 (1.32, 85) | 0 |
| ff/wcs/wcs | 51 | -0.112 | -2.585 (1.08, 125) | +1.620 (1.32, 85) | 1 |
| ss/typ/typ | 84 | -0.133 | -3.074 (1.08, -40) | +2.231 (1.32, -40) | 7 |
| ss/typ/bcs | 109 | +0.078 | -2.866 (1.08, -40) | +2.426 (1.32, -40) | 5 |
| ss/typ/wcs | 63 | -0.009 | -2.962 (1.08, -40) | +2.377 (1.32, -40) | 6 |
| ss/bcs/typ | 122 | -0.074 | -2.942 (1.08, -40) | +2.243 (1.32, -40) | 6 |
| ss/bcs/bcs | 152 | +0.036 | -2.829 (1.08, -40) | +2.336 (1.32, -40) | 5 |
| ss/bcs/wcs | 97 | +0.106 | -2.774 (1.08, -40) | +2.449 (1.32, -40) | 4 |
| ss/wcs/typ | 52 | +0.086 | -2.955 (1.08, -40) | +2.499 (1.32, -40) | 5 |
| ss/wcs/bcs | 74 | +0.074 | -2.958 (1.08, -40) | +2.463 (1.32, -40) | 5 |
| ss/wcs/wcs | 35 | -0.061 | -3.100 (1.08, -40) | +2.366 (1.32, -40) | 8 |
| fs/typ/typ | 93 | -0.017 | -2.292 (1.08, 25) | +1.930 (1.32, -40) | 0 |
| fs/typ/bcs | 120 | -0.062 | -2.323 (1.08, 25) | +1.862 (1.32, -40) | 0 |
| fs/typ/wcs | 72 | -0.130 | -2.412 (1.08, 25) | +1.831 (1.32, -40) | 0 |
| fs/bcs/typ | 132 | -0.051 | -2.336 (1.08, 25) | +1.851 (1.32, -40) | 0 |
| fs/bcs/bcs | 163 | +0.072 | -2.206 (1.08, 25) | +1.956 (1.32, -40) | 0 |
| fs/bcs/wcs | 107 | -0.108 | -2.401 (1.08, 25) | +1.809 (1.32, -40) | 0 |
| fs/wcs/typ | 61 | +0.048 | -2.350 (1.08, 125) | +2.038 (1.32, -40) | 0 |
| fs/wcs/bcs | 84 | +0.025 | -2.331 (1.08, 125) | +1.993 (1.32, -40) | 0 |
| fs/wcs/wcs | 43 | -0.029 | -2.452 (1.08, 125) | +1.978 (1.32, -40) | 0 |
| sf/typ/typ | 93 | +0.129 | -2.476 (1.08, -40) | +3.226 (1.32, 125) | 2 |
| sf/typ/bcs | 120 | +0.106 | -2.493 (1.08, -40) | +3.215 (1.32, 125) | 2 |
| sf/typ/wcs | 72 | -0.002 | -2.607 (1.08, -40) | +3.081 (1.32, 125) | 3 |
| sf/bcs/typ | 133 | -0.106 | -2.639 (1.08, -40) | +2.913 (1.32, 125) | 2 |
| sf/bcs/bcs | 164 | +0.063 | -2.471 (1.08, -40) | +3.101 (1.32, 125) | 2 |
| sf/bcs/wcs | 107 | +0.061 | -2.484 (1.08, -40) | +3.075 (1.32, 125) | 2 |
| sf/wcs/typ | 62 | -0.141 | -2.806 (1.08, -40) | +3.022 (1.32, 125) | 5 |
| sf/wcs/bcs | 85 | -0.109 | -2.769 (1.08, -40) | +3.067 (1.32, 125) | 5 |
| sf/wcs/wcs | 43 | +0.060 | -2.619 (1.08, -40) | +3.221 (1.32, 125) | 3 |

## Provenance and replay

PDK IHP-Open-PDK 0.3.0, batch fleet. Job ids, tool versions, model and artifact
hashes: [`provenance.json`](provenance.json). `evidence.tar.xz` holds every
submitted deck and its stdout with the raw crossings. From the repository root:

```sh
R=sim/held-code/records/20261231-160500-d96dd31
python3 sim/held-code/held_code.py grade $R/grid.csv $R/codes.json /tmp/g.json && cmp /tmp/g.json $R/grades.json
python3 sim/held-code/held_code.py grade $R/baseline/grid.csv $R/baseline/codes.json /tmp/b.json && cmp /tmp/b.json $R/baseline/grades.json
```

The [runbook](../../README.md) gives the commands for a fresh simulation.
