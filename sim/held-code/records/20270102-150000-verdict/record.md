# Schematic held-code verdict and baseline comparison (#48)

**The schematic passes ±2.5 %.** At each of the 45 joint corners the code
nearest 16 MHz over all 256 is established, and all 1,080 points of the 45 held
codes are inside the limit: −2.16 % (ff/wcs/wcs code 35) to +1.50 % (fs/bcs/bcs
code 156), both at 1.08 V and 125 °C, or −2.27 % to +1.62 % with uncertainty.

**The ±1.2 % stretch fails.** 67 points at 28 corners miss it and 18 more
straddle it.

**The baseline core fails both** on the same bank with the same method: -7.53 % (ff/wcs/typ code 86, 1.08 V, -40 °C) to +33.88 % (ff/wcs/bcs code 112, 1.32 V, 125 °C), with 771 of 1,104 points outside ±2.5 % and a miss at all 45 corners whichever code is held.

This is the schematic result #48 asks for. The formal C5 grade is the extracted
one and belongs to #50.

## Conditions

Schematic, nothing extracted. Each corner's code is chosen at 1.20 V / 25 °C and
**held** over 1.08, 1.20 and 1.32 V and −40, −15, 0, 25, 55, 85, 105 and 125 °C.
Errors are against 16 MHz and include the calibration residual. The 45 corners
are MOS tt/ff/ss/fs/sf × resistor typ/bcs/wcs × capacitor typ/bcs/wcs. They are
deterministic and **exclude local mismatch**.

| | Present core | Baseline core |
|---|---|---|
| Netlist | `design/rcosc_core.spice` (`core-revised.spice` here), unchanged by this record | the same file at `dcbc37c` (`core-baseline.spice` here) |
| SHA-256 | `d6f2a5c9850a79bd7b43b2865a2260bb22df6442381f5ae0803aadb30fade023` | `f330d314215c716a1e407ace9f53bbffcb9d59798a0b38310834c0a5057b66e9` |

Both use the bank of record 0010 (`design/netlist/rcosc_trim.spice`,
`595f252c40165934f069b6272403f5494f83e4e1890fba7704bac557fcf1b7a0`) in its
reduced form, `ctim_l=9.5u`, 20 fF on `out`, 50 fF on the timing bus and 0.27 fF
per switched bottom plate. IHP-Open-PDK 0.3.0, ngspice 47, batch fleet except
for three local decks named below.

## What was added to the previous record

The [previous record](../20270102-093500-campaign/record.md) left the verdict
`unresolved` for two reasons: three corners had no calibration over all codes, and
17 had two codes that could be nearest. Its grid already held every candidate.

- **Calibration.** The 48 missing decks (sf/typ) ran. All 11,520 points are in, and
  the three corners keep the codes the six-code window gave.
- **Order of the last codes.** At each of the 17 corners one code is now proven
  nearest (next section). The grid did not have to be run again: this verdict
  takes the 1,080 points of the 45 codes from the previous record's archive.

## Which code is nearest

Two codes stay possible when the lead of the nearer one is less than the sum of
their half-widths. The calibration charged each point 100 ppm for the solver and
5 mV of plate voltage, 100 to 175 ppm more. `order.py` measures both codes again:

- Tolerances ten times tighter and half the step, then a third level tighter still.
  The third changes the result by −1.0 to +1.1 ppm at the 34 points of the present
  core and by −3.3 to −2.0 ppm at the baseline's 22. **The solver allowance is 5 ppm.**
- The second start begins at the plate equilibrium, so little is left to
  correct. Where the two starts settle too close together to give a slope, a second
  pass starts from the equilibrium the first one found.
- **The plate allowance is 1 mV**, supported below.

Each finer interval overlaps the calibration interval and narrows it.

revised

| Corner | Codes | Lead of the nearer code (ppm) | Sum of half-widths (ppm) | Nearest |
|---|---|---:|---:|---|
| tt/typ/typ | 83, 84 | 306 | 85 | 84 |
| tt/typ/bcs | 109, 110 | 465 | 111 | 110 |
| ff/typ/bcs | 112, 113 | 70 | 16 | 112 |
| ff/bcs/typ | 127, 128 | 153 | 83 | 128 |
| ff/bcs/wcs | 102, 103 | 259 | 81 | 103 |
| ff/wcs/typ | 52, 53 | 456 | 99 | 53 |
| ss/bcs/bcs | 151, 152 | 485 | 294 | 152 |
| ss/bcs/wcs | 96, 97 | 465 | 73 | 96 |
| ss/wcs/bcs | 68, 69 | 470 | 207 | 68 |
| fs/typ/typ | 83, 84 | 343 | 89 | 84 |
| fs/typ/bcs | 109, 110 | 278 | 103 | 110 |
| fs/bcs/typ | 124, 125 | 184 | 81 | 125 |
| fs/bcs/bcs | 155, 156 | 192 | 96 | 156 |
| sf/typ/bcs | 109, 110 | 310 | 178 | 109 |
| sf/bcs/typ | 124, 125 | 281 | 77 | 124 |
| sf/bcs/bcs | 155, 156 | 145 | 67 | 156 |
| sf/wcs/wcs | 32, 33 | 143 | 91 | 32 |

baseline

| Corner | Codes | Lead of the nearer code (ppm) | Sum of half-widths (ppm) | Nearest |
|---|---|---:|---:|---|
| tt/typ/bcs | 117, 118 | 309 | 103 | 118 |
| tt/bcs/bcs | 160, 161 | 8 | 82 | 160, 161 |
| tt/wcs/bcs | 82, 83 | 865 | 110 | 82 |
| ff/typ/bcs | 149, 150 | 89 | 75 | 149 |
| ff/bcs/typ | 159, 160 | 457 | 67 | 159 |
| ff/bcs/bcs | 194, 195 | 488 | 66 | 195 |
| ff/wcs/bcs | 112, 113 | 487 | 85 | 112 |
| ss/bcs/wcs | 86, 87 | 258 | 97 | 86 |
| fs/typ/wcs | 78, 79 | 138 | 94 | 78 |
| fs/wcs/bcs | 93, 94 | 195 | 124 | 94 |
| sf/typ/typ | 88, 89 | 155 | 108 | 88 |

ff/typ/bcs is the closest call and does not rest on the plate allowance. Each of
its two codes ran for 40 µs from both sides of equilibrium. The two runs of a code
end within 0.4 ppm of each other, at 16.018341 MHz (code 112) and 15.980538 MHz
(code 113), so code 112 is nearer by 70 ppm.

One baseline corner stays open: at tt/bcs/bcs codes 160 and 161 are 8 ppm apart in
distance, below anything measured here. The grid holds both and both fail, so the
baseline verdict does not depend on it.

## Checks of the steady state

**From the physical release** (`v(vc)=0` only, tight tolerances), against the grid
point. "Moved" takes the run's last window to the computed equilibrium along the
grid's slope.

| Point | Length (µs) | End above equilibrium (mV) | End against grid (ppm) | Moved against grid (ppm) |
|---|---:|---:|---:|---:|
| ff/wcs/wcs 35, 1.08 V, 0 °C | 170 | +7.7 | +321 | +68 |
| ff/wcs/wcs 35, 1.08 V, 125 °C | 20 | -0.1 | +41 | +51 |
| fs/bcs/bcs 155, 1.08 V, 125 °C | 20 | -0.1 | -12 | +2 |
| sf/typ/typ 83, 1.32 V, 85 °C | 150 | -0.6 | -16 | +2 |
| ss/wcs/wcs 30, 1.08 V, 105 °C | 190 | -0.3 | -20 | -9 |
| ss/wcs/wcs 30, 1.08 V, 125 °C | 110 | -0.3 | -50 | -36 |
| tt/typ/typ 84, 1.20 V, 25 °C | 350 | +12.0 | +374 | +50 |

All seven agree with the grid within its 100 ppm solver allowance. Five settled,
within 0.6 mV of the computed equilibrium. The other two were still falling: ff at
0 °C, whose longer repeat ran into the one-hour job limit, and the nominal point
(73 minutes, one local deck). Those two rest on the last step along the slope.

**The oscillator from both sides of equilibrium.** Offsets are from the
equilibrium the grid's deck computed.

| Point | From below: start, end (mV) | From above: start, end (mV) | End frequencies (MHz) |
|---|---|---|---|
| ff/typ/bcs 112, 1.20 V, 25 °C | -4.9, -0.5 | +14.4, -0.4 | 16.018338, 16.018345 |
| ff/typ/bcs 113, 1.20 V, 25 °C | -4.8, -0.5 | +14.5, -0.4 | 15.980535, 15.980541 |
| ff/wcs/wcs 35, 1.08 V, -40 °C | -3.2, -2.1 | +5.9, +3.6 | 15.937022, 15.939949 |
| fs/bcs/bcs 155, 1.20 V, 25 °C | -4.6, -0.4 | +8.4, -0.2 | 16.018344, 16.018406 |
| tt/typ/typ 84, 1.20 V, 25 °C | -4.4, -1.3 | +6.8, +1.5 | 15.980691, 15.981920 |

**One trim unit alone from both sides**, 1.20 V, `abstol=1e-18`, 0.25 ns steps.

| MOS, temperature | From below: start, end (mV) | From above: start, end (mV) |
|---|---|---|
| ff, 25 °C | -19.51, -0.06 | +23.97, -0.06 |
| ff, -40 °C | -4.90, -0.11 | +5.14, -0.10 |
| fs, 25 °C | -19.60, -0.07 | +21.92, -0.06 |
| fs, -40 °C | -4.71, -0.79 | +5.29, +0.67 |
| sf, 25 °C | -2.02, -0.17 | +4.00, +0.05 |
| sf, -40 °C | -3.85, -3.73 | +5.67, +5.01 |
| ss, 25 °C | -0.83, -0.44 | +3.17, +0.89 |
| ss, -40 °C | -4.06, -4.24 | +6.40, +6.06 |
| tt, 25 °C | -4.08, -0.07 | +6.07, -0.07 |
| tt, -40 °C | -2.48, -1.62 | +3.48, +1.85 |

- At 25 °C the units settle within 0.2 mV of the static curve's equilibrium at tt,
  ff, fs and sf, and ss closes to +0.9 and −0.4 mV. The oscillator's plates settle
  0.2 to 0.5 mV below it. Both are inside the 1 mV allowance.
- At −40 °C ff settles within 0.2 mV. tt, fs and sf close in from both sides.
- At ss and −40 °C the fleet pair moves by what the solver, not the leakage, sets:
  both fell. Two local runs of 100 µs with a relative tolerance of 1e-6 resolve it.
  The unit above equilibrium falls and the one below rises, at 111 % and 56 % of the
  rate the static curve predicts. That supports the direction, not a value in mV.

**Correction to an earlier record.** Record
[20270102-070000-balance](../20270102-070000-balance/record.md) reports single
units up to 3.7 mV from the computed equilibrium at sf, 25 °C, and set the 5 mV
allowance from it. Most of that was the reading: the deck prints a cycle that can be
4 ns short or long, and averaging it as it is moves the computed equilibrium by
up to 4 mV. `order.py` rebuilds one exact period from the known drive. The sf
unit then ends 0.1 mV from it. The 5 mV allowance stands with room, and no result
changes.

**Range.** Settled runs cover 25 °C (single units at tt, ff, fs and sf, the
oscillator at ff), 105 and 125 °C at ss, 85 °C at sf and 125 °C at ff and fs. At
−40 °C the evidence is the two-sided runs, settled only at ff. No run reaches
equilibrium from the release there; at ss it would take about 0.6 s.

## Before and after

| Term | Baseline | Present core |
|---|---|---|
| Held-code error | -7.53 % to +33.88 % | -2.16 % to +1.50 % |
| Calibration residual | -0.11 % (fs/wcs/bcs 94, 1.20 V, 25 °C) to +0.14 % (fs/typ/wcs 78, 1.20 V, 25 °C) | -0.13 % (ff/wcs/typ 53, 1.20 V, 25 °C) to +0.15 % (sf/wcs/wcs 32, 1.20 V, 25 °C) |
| Supply alone, at 25 °C | -6.05 % (fs/bcs/bcs 172, 1.08 V, 25 °C) to +6.38 % (ff/wcs/bcs 112, 1.32 V, 25 °C) | -1.02 % (ss/bcs/wcs 96, 1.08 V, 25 °C) to +0.55 % (ss/bcs/wcs 96, 1.32 V, 25 °C) |
| Temperature alone, at 1.20 V | -4.29 % (ff/wcs/bcs 112, 1.20 V, -40 °C) to +22.73 % (ff/wcs/bcs 112, 1.20 V, 125 °C) | -2.10 % (ff/wcs/wcs 35, 1.20 V, 125 °C) to +0.33 % (fs/bcs/bcs 156, 1.20 V, 125 °C) |
| Interaction | -4.78 % (ff/wcs/wcs 65, 1.08 V, 125 °C) to +4.68 % (ff/wcs/wcs 65, 1.32 V, 125 °C) | -0.85 % (fs/bcs/bcs 156, 1.32 V, 125 °C) to +2.23 % (fs/bcs/bcs 156, 1.08 V, 125 °C) |

Interaction is what the other three leave of each error, in units of frequency.

Device contributions are those measured in
[decision record 0011](../../../../spec/decision-records/0011-held-code-drift.md):
the high comparator's early trip when hot (baseline), the delay after the low tap
against supply, and what remains now, the high comparator switching 2.4 ns sooner
at fs/bcs, 1.08 V and 125 °C. The slowdown at 125 °C that sets the low extreme at
ff/wcs/wcs is not attributed to a device.

### By corner

| Corner | Code | Trim error | Lowest | Highest | ±2.5 % | ±1.2 % | Baseline code | Baseline lowest | Baseline highest |
|---|---:|---:|---|---|---|---|---:|---|---|
| tt/typ/typ | 84 | -0.12 % | -1.11 % (1.08 V, 125 °C) | +0.24 % (1.32 V, 0 °C) | PASS | PASS | 91 | -4.56 % (1.08 V, -40 °C) | +18.90 % (1.32 V, 125 °C) |
| tt/typ/bcs | 110 | -0.09 % | -1.03 % (1.08 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | PASS | 118 | -4.59 % (1.08 V, -40 °C) | +18.94 % (1.32 V, 125 °C) |
| tt/typ/wcs | 63 | -0.05 % | -1.09 % (1.08 V, 125 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS | 69 | -4.40 % (1.08 V, -40 °C) | +19.03 % (1.32 V, 125 °C) |
| tt/bcs/typ | 125 | -0.09 % | -0.84 % (1.08 V, 85 °C) | +0.34 % (1.32 V, -15 °C) | PASS | PASS | 129 | -4.35 % (1.08 V, -40 °C) | +18.22 % (1.32 V, 125 °C) |
| tt/bcs/bcs | 156 | -0.06 % | -0.79 % (1.08 V, 85 °C) | +0.35 % (1.32 V, -15 °C) | PASS | PASS | 160, 161 | -4.45 % (1.08 V, -40 °C) | +18.43 % (1.32 V, 125 °C) |
| tt/bcs/wcs | 100 | -0.04 % | -0.81 % (1.08 V, 85 °C) | +0.41 % (1.32 V, -15 °C) | PASS | PASS | 104 | -4.39 % (1.08 V, -40 °C) | +18.11 % (1.32 V, 125 °C) |
| tt/wcs/typ | 50 | +0.01 % | -1.28 % (1.08 V, 125 °C) | +0.32 % (1.32 V, 0 °C) | PASS | FAIL | 59 | -4.54 % (1.08 V, -40 °C) | +19.79 % (1.32 V, 125 °C) |
| tt/wcs/bcs | 72 | -0.00 % | -1.24 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 0 °C) | PASS | unresolved | 82 | -4.54 % (1.08 V, -40 °C) | +19.87 % (1.32 V, 125 °C) |
| tt/wcs/wcs | 33 | -0.11 % | -1.45 % (1.08 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL | 41 | -4.61 % (1.08 V, -40 °C) | +19.63 % (1.32 V, 125 °C) |
| ff/typ/typ | 86 | +0.06 % | -1.58 % (1.32 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL | 119 | -7.25 % (1.08 V, -40 °C) | +32.72 % (1.32 V, 125 °C) |
| ff/typ/bcs | 112 | +0.11 % | -1.41 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL | 149 | -7.21 % (1.08 V, -40 °C) | +32.90 % (1.32 V, 125 °C) |
| ff/typ/wcs | 65 | +0.09 % | -1.65 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL | 95 | -7.27 % (1.08 V, -40 °C) | +32.59 % (1.32 V, 125 °C) |
| ff/bcs/typ | 128 | -0.11 % | -1.42 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL | 159 | -6.91 % (1.08 V, -40 °C) | +31.70 % (1.32 V, 125 °C) |
| ff/bcs/bcs | 159 | -0.04 % | -1.22 % (1.32 V, 125 °C) | +0.14 % (1.32 V, 0 °C) | PASS | unresolved | 195 | -7.08 % (1.08 V, -40 °C) | +31.58 % (1.32 V, 125 °C) |
| ff/bcs/wcs | 103 | -0.12 % | -1.52 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL | 131 | -6.92 % (1.08 V, -40 °C) | +31.58 % (1.32 V, 125 °C) |
| ff/wcs/typ | 53 | -0.12 % | -2.15 % (1.08 V, 125 °C) | -0.02 % (1.32 V, 25 °C) | PASS | FAIL | 86 | -7.53 % (1.08 V, -40 °C) | +33.70 % (1.32 V, 125 °C) |
| ff/wcs/bcs | 75 | -0.08 % | -1.95 % (1.08 V, 125 °C) | +0.03 % (1.32 V, 25 °C) | PASS | FAIL | 112 | -7.49 % (1.08 V, -40 °C) | +33.88 % (1.32 V, 125 °C) |
| ff/wcs/wcs | 35 | -0.01 % | -2.16 % (1.08 V, 125 °C) | +0.11 % (1.32 V, 25 °C) | PASS | FAIL | 65 | -7.49 % (1.08 V, -40 °C) | +33.66 % (1.32 V, 125 °C) |
| ss/typ/typ | 80 | +0.01 % | -1.56 % (1.08 V, 125 °C) | +0.66 % (1.32 V, -15 °C) | PASS | FAIL | 73 | -4.44 % (1.08 V, 25 °C) | +9.10 % (1.32 V, 125 °C) |
| ss/typ/bcs | 106 | -0.06 % | -1.59 % (1.08 V, 125 °C) | +0.57 % (1.32 V, -15 °C) | PASS | FAIL | 98 | -4.47 % (1.08 V, 25 °C) | +9.10 % (1.32 V, 125 °C) |
| ss/typ/wcs | 60 | -0.11 % | -1.72 % (1.08 V, 125 °C) | +0.55 % (1.32 V, -15 °C) | PASS | FAIL | 53 | -4.37 % (1.08 V, 25 °C) | +9.14 % (1.32 V, 125 °C) |
| ss/bcs/typ | 121 | -0.03 % | -1.38 % (1.08 V, 85 °C) | +0.70 % (1.32 V, -15 °C) | PASS | FAIL | 110 | -4.55 % (1.08 V, 55 °C) | +8.65 % (1.32 V, 125 °C) |
| ss/bcs/bcs | 152 | -0.08 % | -1.41 % (1.08 V, 85 °C) | +0.63 % (1.32 V, -15 °C) | PASS | FAIL | 139 | -4.47 % (1.08 V, 55 °C) | +8.78 % (1.32 V, 125 °C) |
| ss/bcs/wcs | 96 | +0.11 % | -1.28 % (1.08 V, 105 °C) | +0.85 % (1.32 V, -15 °C) | PASS | FAIL | 86 | -4.41 % (1.08 V, 55 °C) | +8.79 % (1.32 V, 125 °C) |
| ss/wcs/typ | 47 | -0.07 % | -1.84 % (1.08 V, 125 °C) | +0.50 % (1.32 V, 0 °C) | PASS | FAIL | 43 | -4.53 % (1.08 V, 0 °C) | +9.40 % (1.32 V, 125 °C) |
| ss/wcs/bcs | 68 | +0.11 % | -1.63 % (1.08 V, 125 °C) | +0.66 % (1.32 V, 0 °C) | PASS | FAIL | 64 | -4.49 % (1.08 V, 0 °C) | +9.49 % (1.32 V, 125 °C) |
| ss/wcs/wcs | 30 | -0.13 % | -1.93 % (1.08 V, 125 °C) | +0.46 % (1.32 V, 0 °C) | PASS | FAIL | 26 | -4.46 % (1.08 V, 25 °C) | +9.44 % (1.32 V, 125 °C) |
| fs/typ/typ | 84 | -0.12 % | -1.14 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | PASS | PASS | 101 | -6.95 % (1.08 V, -40 °C) | +29.35 % (1.32 V, 125 °C) |
| fs/typ/bcs | 110 | -0.10 % | -1.12 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | PASS | PASS | 129 | -6.94 % (1.08 V, -40 °C) | +29.46 % (1.32 V, 125 °C) |
| fs/typ/wcs | 63 | -0.04 % | -1.08 % (1.08 V, 55 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS | 78 | -6.79 % (1.08 V, -40 °C) | +29.51 % (1.32 V, 125 °C) |
| fs/bcs/typ | 125 | -0.11 % | -1.07 % (1.08 V, 25 °C) | +1.41 % (1.08 V, 125 °C) | PASS | FAIL | 139 | -6.61 % (1.08 V, -15 °C) | +28.56 % (1.32 V, 125 °C) |
| fs/bcs/bcs | 156 | -0.10 % | -1.05 % (1.08 V, 25 °C) | +1.50 % (1.08 V, 125 °C) | PASS | FAIL | 172 | -6.67 % (1.08 V, -40 °C) | +28.57 % (1.32 V, 125 °C) |
| fs/bcs/wcs | 100 | -0.05 % | -1.02 % (1.08 V, 25 °C) | +1.40 % (1.08 V, 125 °C) | PASS | FAIL | 113 | -6.64 % (1.08 V, -15 °C) | +28.45 % (1.32 V, 125 °C) |
| fs/wcs/typ | 50 | +0.04 % | -1.06 % (1.08 V, 85 °C) | +0.33 % (1.32 V, 25 °C) | PASS | PASS | 69 | -7.10 % (1.08 V, -40 °C) | +30.33 % (1.32 V, 125 °C) |
| fs/wcs/bcs | 72 | +0.01 % | -1.06 % (1.08 V, 85 °C) | +0.29 % (1.32 V, 25 °C) | PASS | PASS | 94 | -7.29 % (1.08 V, -40 °C) | +30.15 % (1.32 V, 125 °C) |
| fs/wcs/wcs | 33 | -0.08 % | -1.20 % (1.08 V, 85 °C) | +0.22 % (1.32 V, 25 °C) | PASS | unresolved | 50 | -7.16 % (1.08 V, -40 °C) | +30.17 % (1.32 V, 125 °C) |
| sf/typ/typ | 83 | +0.09 % | -1.27 % (1.08 V, 125 °C) | +0.54 % (1.32 V, -15 °C) | PASS | FAIL | 88 | -3.72 % (1.08 V, -40 °C) | +11.29 % (1.32 V, 125 °C) |
| sf/typ/bcs | 109 | +0.10 % | -1.22 % (1.08 V, 125 °C) | +0.53 % (1.32 V, -15 °C) | PASS | unresolved | 115 | -3.82 % (1.08 V, -40 °C) | +11.24 % (1.32 V, 125 °C) |
| sf/typ/wcs | 63 | -0.11 % | -1.51 % (1.08 V, 125 °C) | +0.35 % (1.32 V, -15 °C) | PASS | FAIL | 67 | -3.76 % (1.08 V, -40 °C) | +11.18 % (1.32 V, 125 °C) |
| sf/bcs/typ | 124 | +0.10 % | -1.04 % (1.08 V, 125 °C) | +0.62 % (1.32 V, -15 °C) | PASS | PASS | 127 | -3.78 % (1.08 V, -40 °C) | +10.60 % (1.32 V, 125 °C) |
| sf/bcs/bcs | 156 | -0.10 % | -1.19 % (1.08 V, 125 °C) | +0.40 % (1.32 V, -15 °C) | PASS | unresolved | 158 | -3.72 % (1.08 V, -40 °C) | +10.74 % (1.32 V, 125 °C) |
| sf/bcs/wcs | 100 | -0.09 % | -1.27 % (1.08 V, 125 °C) | +0.44 % (1.32 V, -15 °C) | PASS | FAIL | 102 | -3.77 % (1.08 V, -40 °C) | +10.55 % (1.32 V, 125 °C) |
| sf/wcs/typ | 50 | -0.04 % | -1.54 % (1.08 V, 125 °C) | +0.34 % (1.32 V, 0 °C) | PASS | FAIL | 57 | -3.93 % (1.08 V, -40 °C) | +11.62 % (1.32 V, 125 °C) |
| sf/wcs/bcs | 72 | -0.04 % | -1.50 % (1.08 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | PASS | FAIL | 80 | -3.98 % (1.08 V, -40 °C) | +11.62 % (1.32 V, 125 °C) |
| sf/wcs/wcs | 32 | +0.15 % | -1.40 % (1.08 V, 125 °C) | +0.53 % (1.32 V, 0 °C) | PASS | FAIL | 39 | -3.95 % (1.08 V, -40 °C) | +11.53 % (1.32 V, 125 °C) |

## Fleet

| Request | Decks | Returned | Not returned |
|---|---:|---:|---|
| revised calibration | 48 | 48 | — |
| revised fine | 68 | 68 | — |
| revised fine2 | 8 | 8 | — |
| revised checks | 36 | 36 | — |
| revised longer | 4 | 3 | rel-ff-wcs-wcs-035-1.08-+000 (timeout) |
| revised nominal | 1 | 1 | — |
| revised cold-ss | 2 | 2 | — |
| baseline calibration | 720 | 720 | — |
| baseline fine | 44 | 44 | — |
| baseline fine2 | 8 | 8 | — |
| baseline grid | 1344 | 1344 | — |

Three decks ran locally, one at a time or as a pair: the nominal release and the
two cold ss units. They used the same PDK release but carry no worker stamp, and
no verdict depends on them.

## Not covered

- Local mismatch, including that of the bias operating point.
- Extraction. The wiring is an allowance, 50 fF and 0.27 fF per plate.
- `design/netlist/rcosc_enabled.spice` still has the earlier comparators. A layout
  that adds enable changes the graded circuit, and its schematic grade has to be
  repeated (#49).
- A part started cold runs fast until its floating plates settle (record
  20270102-070000-balance). The grid is the steady state.

## Replay

`python3 replay.py` recomputes `summary.json`. It reads the 42-corner calibration,
the tight repeats, the grid and the leakage curves from the previous record's
archives and the rest from this directory, regenerates every deck and compares
digests, matches each unit to a successful fleet result on the pinned PDK, and
recomputes the codes over all 256, both verdicts and the terms. `tables.py` prints
the code, corner and term tables. `pack.py` made the archives.
