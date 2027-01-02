# Schematic held-code verdict and baseline comparison (#48)

**The schematic passes ±2.5 %.** At each of the 45 joint corners the code
nearest 16 MHz over all 256 is established, and all 1,080 points of the 45 held
codes are inside the limit: −2.16 % (ff/wcs/wcs code 35) to +1.50 % (fs/bcs/bcs
code 156), both at 1.08 V and 125 °C, or −2.27 % to +1.62 % with uncertainty.

**The ±1.2 % stretch fails.** 67 points at 28 corners miss it and 18 more
straddle it.

**The baseline fails both bounds at every corner.** Eight corners retain two
possible codes, so the grade includes 53 candidates. Of their 1,272 points,
894 miss ±2.5 % and 16 straddle it. Both extremes occur at ff/wcs/bcs for
different candidates. Code 113 gives −7.71 % at 1.08 V and −40 °C. Code 112
gives +33.88 % at 1.32 V and 125 °C. Including uncertainty, the range is
−7.76 % to +34.03 %.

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
for seven local checks named below.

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

For each pair left open by calibration, `order.py` measures both codes again.
The first run estimates the offset between the initial plate voltage and its
mean over 20 cycles. The second uses that offset to aim for the target. On
the present core its mean is **2.27 to 18.36 mV above equilibrium** on the
first pass. Moving the frequency to equilibrium takes 81 to 450 ppm. A
second pass uses the equilibrium found on the first pass as its target. At
ff/typ/bcs it still misses by about 10 mV, or 262 ppm.

For a measured slope range `[L, H]` in Hz/V and signed distance `d` from the
measured plate to equilibrium, the correction is `(L + H) d / 2`. The fine
half-width in Hz uses the same five terms as `balance.py`.

```text
crossing error + 5e-6 × corrected frequency + H × 0.001 V
               + H × share × |d| + (H − L) × |d| / 2
```

The solver allowance falls from 100 to 5 ppm. The change from tight to ultra
on the first pass is −1.03 to +1.07 ppm at 34 present-core points and −3.32
to −2.03 ppm at 22 baseline points. The two-sided and single-unit checks
below support reducing the plate allowance from 5 to 1 mV at calibration.

**Correction share.** The default is 20 %. For the present core's fine
measurements at ff and fs, compare the corrected frequency with the final
**uncorrected** 20-cycle window of each independent two-sided run. Use the
larger absolute difference as a fraction of the absolute correction, taking
the worse of tight and ultra. Both runs must begin on opposite sides and
end within 1 mV of equilibrium. The comparisons precede any intersection.

| Check at 1.20 V, 25 °C | First pass | Second pass |
|---|---:|---:|
| ff/typ/bcs 112 | 5.30 % | 5.52 % |
| ff/typ/bcs 113 | 5.32 % | 5.57 % |
| fs/bcs/bcs 155 | 3.58 % | — |

The largest observed fraction times 1.25, rounded up to a whole percent,
gives **7 %**. Replay requires that margin on every comparison. This is an
empirical allowance for these two MOS corners at calibration on this core.
The slope spread, plate, crossing and solver terms remain additional. The
baseline, every grid point and the other MOS corners retain 20 %.

Each repeat must overlap the preceding interval. The tables compare the
centres of the final absolute-error intervals against their summed
half-widths. A lead larger than the sum proves which code is nearer.
Offsets are the measured plate minus equilibrium. Corrections are signed
and expressed in ppm of 16 MHz. Values follow code order at tight tolerance,
with the second pass after the slash.

### Present core

| Corner | Codes | Offset (mV) | Correction (ppm) | Share | Lead (ppm) | Half-width sum (ppm) | Possible |
|---|---|---:|---:|---:|---:|---:|---|
| tt/typ/typ | 83, 84 | +8.44, +8.51 | -235.3, -235.3 | 20% | 306.5 | 181.6 | 84 |
| tt/typ/bcs | 109, 110 | +11.02, +11.08 | -279.8, -279.2 | 20% | 464.7 | 231.3 | 110 |
| ff/typ/bcs | 112, 113 | +16.95, +17.02 / +10.06, +10.14 | -434.1, -432.8 / -261.7, -261.8 | 7% | 70.0 | 16.5 | 112 |
| ff/bcs/typ | 127, 128 | +18.28, +18.36 | -416.7, -415.4 | 7% | 153.0 | 142.9 | 128 |
| ff/bcs/wcs | 102, 103 | +17.04, +17.13 | -423.8, -422.7 | 7% | 259.4 | 140.8 | 103 |
| ff/wcs/typ | 52, 53 | +13.48, +13.57 | -449.7, -449.3 | 7% | 456.3 | 163.2 | 53 |
| ss/bcs/bcs | 151, 152 | +11.37, +11.41 | -235.4, -234.7 | 20% | 485.3 | 430.9 | 152 |
| ss/bcs/wcs | 96, 97 | +3.73, +3.79 | -94.4, -95.1 | 20% | 464.5 | 111.7 | 96 |
| ss/wcs/bcs | 68, 69 | +8.07, +8.13 | -252.2, -252.3 | 20% | 470.0 | 331.0 | 68 |
| fs/typ/typ | 83, 84 | +10.97, +11.05 | -305.0, -304.8 | 7% | 343.3 | 132.3 | 84 |
| fs/typ/bcs | 109, 110 | +12.71, +12.78 | -321.8, -321.2 | 7% | 278.4 | 150.1 | 110 |
| fs/bcs/typ | 124, 125 | +13.08, +13.15 | -295.3, -294.6 | 7% | 184.1 | 123.1 | 125 |
| fs/bcs/bcs | 155, 156 | +14.69, +14.74 | -295.8, -294.8 | 7% | 183.2 | 80.2 | 156 |
| sf/typ/bcs | 109, 110 | +10.64, +10.68 | -270.8, -270.0 | 20% | 310.1 | 306.6 | 109 |
| sf/bcs/typ | 124, 125 | +8.72, +8.77 | -198.2, -197.8 | 20% | 280.8 | 159.0 | 124 |
| sf/bcs/bcs | 155, 156 | +12.29, +12.33 / +0.31, +0.36 | -248.8, -247.9 / -6.4, -7.2 | 20% | 145.1 | 69.7 | 156 |
| sf/wcs/wcs | 32, 33 | +2.27, +2.35 | -80.8, -82.8 | 20% | 143.4 | 124.2 | 32 |

### Baseline

| Corner | Codes | Offset (mV) | Correction (ppm) | Share | Lead (ppm) | Half-width sum (ppm) | Possible |
|---|---|---:|---:|---:|---:|---:|---|
| tt/typ/bcs | 117, 118 | +30.21, +30.33 | -766.3, -763.7 | 20% | 308.7 | 415.0 | 117, 118 |
| tt/bcs/bcs | 160, 161 | +33.13, +33.25 / +23.33, +23.47 | -673.3, -671.0 / -478.3, -477.7 | 20% | 8.3 | 277.9 | 160, 161 |
| tt/wcs/bcs | 82, 83 | +27.97, +28.08 | -849.1, -846.1 | 20% | 864.6 | 455.0 | 82 |
| ff/typ/bcs | 149, 150 | +52.24, +52.40 | -1106.1, -1101.5 | 20% | 89.1 | 519.9 | 149, 150 |
| ff/bcs/typ | 159, 160 | +54.55, +54.72 | -1044.2, -1039.5 | 20% | 457.4 | 486.3 | 159, 160 |
| ff/bcs/bcs | 194, 195 | +57.87, +58.04 | -964.5, -960.3 | 20% | 487.9 | 454.3 | 195 |
| ff/wcs/bcs | 112, 113 | +47.99, +48.14 | -1232.9, -1227.5 | 20% | 487.1 | 580.9 | 112, 113 |
| ss/bcs/wcs | 86, 87 | +9.56, +9.63 | -269.2, -269.1 | 20% | 258.3 | 207.5 | 86 |
| fs/typ/wcs | 78, 79 | +34.92, +35.07 / +24.25, +24.41 | -986.7, -983.0 / -691.5, -690.5 | 20% | 138.5 | 381.8 | 78, 79 |
| fs/wcs/bcs | 93, 94 | +35.76, +35.89 | -1008.9, -1005.1 | 20% | 195.4 | 535.3 | 93, 94 |
| sf/typ/typ | 88, 89 | +22.14, +22.23 | -638.0, -635.7 | 20% | 154.7 | 368.0 | 88, 89 |

The baseline's archived second pass covered only tt/bcs/bcs and fs/typ/wcs.
With the correction term restored, eight corners remain open. The grid
includes both candidates at each. Neither can pass, so the baseline verdict
holds without choosing between them.

### Checks on the present core

The smallest final gap is 3.55 ppm at sf/typ/bcs. At ff/typ/bcs the two
40 µs runs of each code end within 0.4 ppm of each other, centred at
16.018341 MHz (112) and 15.980538 MHz (113). The two-sided intervals put
112 nearer by 70 ppm. At fs/bcs/bcs the two-sided interval for 155 puts
it over 1,137 ppm from 16 MHz. Even with a 20 % share, 156 is at most
1,076 ppm away. This selection sets the high extreme.

Using 20 % everywhere would leave **ff/bcs/typ and fs/bcs/typ** open on the
fleet data. To check the transfer of the 7 % allowance to those two pairs,
four local tight decks use lower targets to compensate for the short run's
offset. Their second starts land within 0.037 mV of equilibrium. The table
compares the first-pass corrected fleet estimate with the **raw** local
frequency. The final column gives the local absolute-error interval with
the small remaining correction and the full **20 %** allowance.

| Point | Offset (mV) | Correction (ppm) | Raw (Hz) | Fleet minus raw (ppm) | Fraction of fleet correction | Local distance (ppm) |
|---|---:|---:|---:|---:|---:|---:|
| ff/bcs/typ 127 | -0.036 | +0.87 | 16,019,912 | +21.42 | 5.14 % | 1212.8 to 1277.9 |
| ff/bcs/typ 128 | -0.035 | +0.83 | 15,981,852 | +21.42 | 5.16 % | 1101.1 to 1165.8 |
| fs/bcs/typ 124 | +0.008 | -0.19 | 16,020,406 | +7.64 | 2.59 % | 1242.9 to 1307.5 |
| fs/bcs/typ 125 | +0.015 | -0.35 | 15,982,298 | +7.46 | 2.53 % | 1074.6 to 1138.9 |

The local intervals independently select 128 and 125. They serve only as a
cross-check. The selection table and grade use the fleet data alone.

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
| Held-code error | -7.71 % to +33.88 % | -2.16 % to +1.50 % |
| Calibration residual | -0.14 % (fs/typ/wcs 79, 1.20 V, 25 °C) to +0.14 % (fs/typ/wcs 78, 1.20 V, 25 °C) | -0.13 % (ff/wcs/typ 53, 1.20 V, 25 °C) to +0.15 % (sf/wcs/wcs 32, 1.20 V, 25 °C) |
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
| tt/typ/bcs | 110 | -0.09 % | -1.03 % (1.08 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | PASS | 117, 118 | -4.59 % (1.08 V, -40 °C) | +19.22 % (1.32 V, 125 °C) |
| tt/typ/wcs | 63 | -0.05 % | -1.09 % (1.08 V, 125 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS | 69 | -4.40 % (1.08 V, -40 °C) | +19.03 % (1.32 V, 125 °C) |
| tt/bcs/typ | 125 | -0.09 % | -0.84 % (1.08 V, 85 °C) | +0.34 % (1.32 V, -15 °C) | PASS | PASS | 129 | -4.35 % (1.08 V, -40 °C) | +18.22 % (1.32 V, 125 °C) |
| tt/bcs/bcs | 156 | -0.06 % | -0.79 % (1.08 V, 85 °C) | +0.35 % (1.32 V, -15 °C) | PASS | PASS | 160, 161 | -4.45 % (1.08 V, -40 °C) | +18.43 % (1.32 V, 125 °C) |
| tt/bcs/wcs | 100 | -0.04 % | -0.81 % (1.08 V, 85 °C) | +0.41 % (1.32 V, -15 °C) | PASS | PASS | 104 | -4.39 % (1.08 V, -40 °C) | +18.11 % (1.32 V, 125 °C) |
| tt/wcs/typ | 50 | +0.01 % | -1.28 % (1.08 V, 125 °C) | +0.32 % (1.32 V, 0 °C) | PASS | FAIL | 59 | -4.54 % (1.08 V, -40 °C) | +19.79 % (1.32 V, 125 °C) |
| tt/wcs/bcs | 72 | -0.00 % | -1.24 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 0 °C) | PASS | unresolved | 82 | -4.54 % (1.08 V, -40 °C) | +19.87 % (1.32 V, 125 °C) |
| tt/wcs/wcs | 33 | -0.11 % | -1.45 % (1.08 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL | 41 | -4.61 % (1.08 V, -40 °C) | +19.63 % (1.32 V, 125 °C) |
| ff/typ/typ | 86 | +0.06 % | -1.58 % (1.32 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL | 119 | -7.25 % (1.08 V, -40 °C) | +32.72 % (1.32 V, 125 °C) |
| ff/typ/bcs | 112 | +0.11 % | -1.41 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL | 149, 150 | -7.41 % (1.08 V, -40 °C) | +32.90 % (1.32 V, 125 °C) |
| ff/typ/wcs | 65 | +0.09 % | -1.65 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL | 95 | -7.27 % (1.08 V, -40 °C) | +32.59 % (1.32 V, 125 °C) |
| ff/bcs/typ | 128 | -0.11 % | -1.42 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL | 159, 160 | -7.12 % (1.08 V, -40 °C) | +31.70 % (1.32 V, 125 °C) |
| ff/bcs/bcs | 159 | -0.04 % | -1.22 % (1.32 V, 125 °C) | +0.14 % (1.32 V, 0 °C) | PASS | unresolved | 195 | -7.08 % (1.08 V, -40 °C) | +31.58 % (1.32 V, 125 °C) |
| ff/bcs/wcs | 103 | -0.12 % | -1.52 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL | 131 | -6.92 % (1.08 V, -40 °C) | +31.58 % (1.32 V, 125 °C) |
| ff/wcs/typ | 53 | -0.12 % | -2.15 % (1.08 V, 125 °C) | -0.02 % (1.32 V, 25 °C) | PASS | FAIL | 86 | -7.53 % (1.08 V, -40 °C) | +33.70 % (1.32 V, 125 °C) |
| ff/wcs/bcs | 75 | -0.08 % | -1.95 % (1.08 V, 125 °C) | +0.03 % (1.32 V, 25 °C) | PASS | FAIL | 112, 113 | -7.71 % (1.08 V, -40 °C) | +33.88 % (1.32 V, 125 °C) |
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
| fs/typ/wcs | 63 | -0.04 % | -1.08 % (1.08 V, 55 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS | 78, 79 | -7.05 % (1.08 V, -40 °C) | +29.51 % (1.32 V, 125 °C) |
| fs/bcs/typ | 125 | -0.11 % | -1.07 % (1.08 V, 25 °C) | +1.41 % (1.08 V, 125 °C) | PASS | FAIL | 139 | -6.61 % (1.08 V, -15 °C) | +28.56 % (1.32 V, 125 °C) |
| fs/bcs/bcs | 156 | -0.10 % | -1.05 % (1.08 V, 25 °C) | +1.50 % (1.08 V, 125 °C) | PASS | FAIL | 172 | -6.67 % (1.08 V, -40 °C) | +28.57 % (1.32 V, 125 °C) |
| fs/bcs/wcs | 100 | -0.05 % | -1.02 % (1.08 V, 25 °C) | +1.40 % (1.08 V, 125 °C) | PASS | FAIL | 113 | -6.64 % (1.08 V, -15 °C) | +28.45 % (1.32 V, 125 °C) |
| fs/wcs/typ | 50 | +0.04 % | -1.06 % (1.08 V, 85 °C) | +0.33 % (1.32 V, 25 °C) | PASS | PASS | 69 | -7.10 % (1.08 V, -40 °C) | +30.33 % (1.32 V, 125 °C) |
| fs/wcs/bcs | 72 | +0.01 % | -1.06 % (1.08 V, 85 °C) | +0.29 % (1.32 V, 25 °C) | PASS | PASS | 93, 94 | -7.29 % (1.08 V, -40 °C) | +30.47 % (1.32 V, 125 °C) |
| fs/wcs/wcs | 33 | -0.08 % | -1.20 % (1.08 V, 85 °C) | +0.22 % (1.32 V, 25 °C) | PASS | unresolved | 50 | -7.16 % (1.08 V, -40 °C) | +30.17 % (1.32 V, 125 °C) |
| sf/typ/typ | 83 | +0.09 % | -1.27 % (1.08 V, 125 °C) | +0.54 % (1.32 V, -15 °C) | PASS | FAIL | 88, 89 | -3.97 % (1.08 V, -40 °C) | +11.29 % (1.32 V, 125 °C) |
| sf/typ/bcs | 109 | +0.10 % | -1.22 % (1.08 V, 125 °C) | +0.53 % (1.32 V, -15 °C) | PASS | unresolved | 115 | -3.82 % (1.08 V, -40 °C) | +11.24 % (1.32 V, 125 °C) |
| sf/typ/wcs | 63 | -0.11 % | -1.51 % (1.08 V, 125 °C) | +0.35 % (1.32 V, -15 °C) | PASS | FAIL | 67 | -3.76 % (1.08 V, -40 °C) | +11.18 % (1.32 V, 125 °C) |
| sf/bcs/typ | 124 | +0.10 % | -1.04 % (1.08 V, 125 °C) | +0.62 % (1.32 V, -15 °C) | PASS | PASS | 127 | -3.78 % (1.08 V, -40 °C) | +10.60 % (1.32 V, 125 °C) |
| sf/bcs/bcs | 156 | -0.10 % | -1.19 % (1.08 V, 125 °C) | +0.40 % (1.32 V, -15 °C) | PASS | unresolved | 158 | -3.72 % (1.08 V, -40 °C) | +10.74 % (1.32 V, 125 °C) |
| sf/bcs/wcs | 100 | -0.09 % | -1.27 % (1.08 V, 125 °C) | +0.44 % (1.32 V, -15 °C) | PASS | FAIL | 102 | -3.77 % (1.08 V, -40 °C) | +10.55 % (1.32 V, 125 °C) |
| sf/wcs/typ | 50 | -0.04 % | -1.54 % (1.08 V, 125 °C) | +0.34 % (1.32 V, 0 °C) | PASS | FAIL | 57 | -3.93 % (1.08 V, -40 °C) | +11.62 % (1.32 V, 125 °C) |
| sf/wcs/bcs | 72 | -0.04 % | -1.50 % (1.08 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | PASS | FAIL | 80 | -3.98 % (1.08 V, -40 °C) | +11.62 % (1.32 V, 125 °C) |
| sf/wcs/wcs | 32 | +0.15 % | -1.40 % (1.08 V, 125 °C) | +0.53 % (1.32 V, 0 °C) | PASS | FAIL | 39 | -3.95 % (1.08 V, -40 °C) | +11.53 % (1.32 V, 125 °C) |

## Requests

| Request | Decks | Returned | Not returned |
|---|---:|---:|---|
| revised calibration | 48 | 48 | — |
| revised fine | 68 | 68 | — |
| revised fine2 | 8 | 8 | — |
| revised checks | 36 | 36 | — |
| revised longer | 4 | 3 | rel-ff-wcs-wcs-035-1.08-+000 (timeout) |
| revised nominal | 1 | 1 | — |
| revised cold-ss | 2 | 2 | — |
| revised offset | 4 | 4 | — |
| baseline calibration | 720 | 720 | — |
| baseline fine | 44 | 44 | — |
| baseline fine2 | 8 | 8 | — |
| baseline grid | 1344 | 1344 | — |

The nominal release, two cold ss units and four offset checks ran locally
without a worker stamp. Only fleet measurements enter selection and grading.
The offset checks used ngspice 47 and IHP-Open-PDK `v0.3.0` (`5cccb161`),
with OSDI models built using OpenVAF-Reloaded and `--compile-model-generic`.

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
archives and the rest from this directory. It regenerates the decks, checks
their digests and matches the inherited calibration, repeats and grid against
the previous record's fleet reports. Added fleet results use this record's
reports. The leakage and local checks include transcripts and unit metadata.
Replay recomputes selection over all 256 codes, both verdicts and the terms.
`tables.py` prints the code, corner and term tables. `pack.py` made the original
archives. To repeat the separate offset check from this directory with
`PDK_ROOT` set, use a fresh work directory.

```sh
python3 -c 'import replay as r; r.b.h.write_request(r.Path("../../_build/offset"), r.offset_entries((r.HERE / "core-revised.spice").read_text()))'
cd ../../_build/offset
klt sim request.json --backend local-parallel --max-workers 2 -o out --report-out report.json
```

`offset-revised.tar.xz` holds each unit's deck, `unit.json`, `stdout.bin` and
`stderr.bin` under `out/`. Replay checks the deck and circuit title against
`offset_entries` and records the deck and transcript digests in the summary.
