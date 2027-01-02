# Schematic held-code verdict and baseline comparison (#48)

**The schematic passes ±2.5 %.** At each of the 45 joint corners the code
nearest 16 MHz over all 256 is established, and all 1,080 points of the 45 held
codes are inside the limit: −2.16 % (ff/wcs/wcs code 35) to +1.50 % (fs/bcs/bcs
code 156), both at 1.08 V and 125 °C, or −2.27 % to +1.62 % with uncertainty.

**The ±1.2 % stretch fails.** 67 points at 28 corners miss it and 18 more
straddle it.

**The baseline fails both bounds at every corner.** Of its 1,080 held
points, 757 miss ±2.5 % and 10 straddle it. Code 86 at ff/wcs/typ gives
−7.53 % at 1.08 V and −40 °C. Code 112 at ff/wcs/bcs gives +33.88 %
at 1.32 V and 125 °C. Including uncertainty, the range is −7.58 % to
+34.03 %. Calibration excludes code 113 at ff/wcs/bcs, which gave the
lower minimum in the earlier comparison across candidates.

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
per switched bottom plate. IHP-Open-PDK 0.3.0, ngspice 47. Both full
calibrations and both grids ran on the batch fleet. The requests below
identify local measurements used to resolve close pairs and check the method.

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
and expressed in ppm of 16 MHz. Values follow code order at tight tolerance.
Slashes separate passes. On the baseline, the last pass for each of the
eight initially unresolved pairs is the local retargeting described below.

### Present core

| Corner | Codes | Offset (mV) | Correction (ppm) | Share | Lead (ppm) | Half-width sum (ppm) | Possible |
|---|---|---:|---:|---:|---:|---:|---|
| tt/typ/typ | 83, 84 | +8.44, +8.51 | -235.3, -235.3 | 20% | 306.5 | 181.6 | 84 |
| tt/typ/bcs | 109, 110 | +11.02, +11.08 | -279.8, -279.2 | 20% | 464.7 | 231.3 | 110 |
| ff/typ/bcs | 112, 113 | +16.95, +17.02 / +10.06, +10.14 | -434.1, -432.8 / -261.7, -261.8 | 7% | 69.9 | 16.5 | 112 |
| ff/bcs/typ | 127, 128 | +18.28, +18.36 | -416.7, -415.4 | 7% | 153.0 | 142.9 | 128 |
| ff/bcs/wcs | 102, 103 | +17.04, +17.13 | -423.8, -422.7 | 7% | 259.4 | 140.8 | 103 |
| ff/wcs/typ | 52, 53 | +13.48, +13.57 | -449.7, -449.3 | 7% | 456.3 | 163.2 | 53 |
| ss/bcs/bcs | 151, 152 | +11.37, +11.41 | -235.4, -234.7 | 20% | 485.3 | 430.9 | 152 |
| ss/bcs/wcs | 96, 97 | +3.73, +3.79 | -94.4, -95.1 | 20% | 464.5 | 111.7 | 96 |
| ss/wcs/bcs | 68, 69 | +8.07, +8.13 | -252.2, -252.3 | 20% | 470.0 | 331.0 | 68 |
| fs/typ/typ | 83, 84 | +10.97, +11.05 | -305.0, -304.8 | 7% | 343.3 | 132.3 | 84 |
| fs/typ/bcs | 109, 110 | +12.71, +12.78 | -321.8, -321.2 | 7% | 278.4 | 150.1 | 110 |
| fs/bcs/typ | 124, 125 | +13.08, +13.15 | -295.3, -294.6 | 7% | 184.1 | 123.1 | 125 |
| fs/bcs/bcs | 155, 156 | +14.69, +14.74 | -295.8, -294.8 | 7% | 191.9 | 139.8 | 156 |
| sf/typ/bcs | 109, 110 | +10.64, +10.68 | -270.8, -270.0 | 20% | 310.1 | 306.6 | 109 |
| sf/bcs/typ | 124, 125 | +8.72, +8.77 | -198.2, -197.8 | 20% | 280.8 | 159.0 | 124 |
| sf/bcs/bcs | 155, 156 | +12.29, +12.33 / +0.31, +0.36 | -248.8, -247.9 / -6.4, -7.2 | 20% | 145.1 | 69.7 | 156 |
| sf/wcs/wcs | 32, 33 | +2.27, +2.35 | -80.8, -82.8 | 20% | 143.4 | 124.2 | 32 |

### Baseline

| Corner | Codes | Offset (mV) | Correction (ppm) | Share | Lead (ppm) | Half-width sum (ppm) | Possible |
|---|---|---:|---:|---:|---:|---:|---|
| tt/typ/bcs | 117, 118 | +30.21, +30.33 / +2.07, +2.08 | -766.3, -763.7 / -54.2, -54.0 | 20% | 258.7 | 97.4 | 118 |
| tt/bcs/bcs | 160, 161 | +33.13, +33.25 / +23.33, +23.47 / +2.81, +2.83 | -673.3, -671.0 / -478.3, -477.7 / -59.1, -59.1 | 20% | 52.1 | 31.9 | 160 |
| tt/wcs/bcs | 82, 83 | +27.97, +28.08 | -849.1, -846.1 | 20% | 864.6 | 455.0 | 82 |
| ff/typ/bcs | 149, 150 | +52.24, +52.40 / +6.04, +6.06 | -1106.1, -1101.5 / -137.9, -137.5 | 20% | 217.2 | 120.5 | 149 |
| ff/bcs/typ | 159, 160 | +54.55, +54.72 / +6.10, +6.12 | -1044.2, -1039.5 / -126.5, -126.1 | 20% | 584.6 | 110.9 | 159 |
| ff/bcs/bcs | 194, 195 | +57.87, +58.04 | -964.5, -960.3 | 20% | 487.9 | 454.3 | 195 |
| ff/wcs/bcs | 112, 113 | +47.99, +48.14 / +5.49, +5.51 | -1232.9, -1227.5 / -151.1, -150.7 | 20% | 623.4 | 135.2 | 112 |
| ss/bcs/wcs | 86, 87 | +9.56, +9.63 | -269.2, -269.1 | 20% | 258.3 | 207.5 | 86 |
| fs/typ/wcs | 78, 79 | +34.92, +35.07 / +24.25, +24.41 / +2.26, +2.27 | -986.7, -983.0 / -691.5, -690.5 / -66.4, -66.2 | 20% | 190.3 | 114.1 | 78 |
| fs/wcs/bcs | 93, 94 | +35.76, +35.89 / +2.46, +2.48 | -1008.9, -1005.1 / -72.2, -72.2 | 20% | 123.6 | 115.5 | 94 |
| sf/typ/typ | 88, 89 | +22.14, +22.23 / +1.85, +1.87 | -638.0, -635.7 / -54.6, -54.7 | 20% | 191.7 | 106.0 | 88 |

The baseline's archived second pass covered only tt/bcs/bcs and fs/typ/wcs.
Eight corners still had two candidates each. For each of those 16 codes,
fit a line through the first pass's two measurements of mean plate versus
initial plate voltage. Start a fresh run at the initial voltage that line
predicts for equilibrium. Measure the slope with a second start 30 mV
higher. The first start now misses equilibrium by 1.85 to 6.12 mV.
Repeating all 16 codes at ultra changes the tight estimates by −3.27
to −2.53 ppm, within the 5 ppm solver allowance.
The full 20 % allowance applies to its remaining correction. This resolves
seven pairs. At tt/bcs/bcs the retargeted intervals still overlap.

### Crossing timing for the two remaining pairs

The short setup estimates the plate offset. Its `coarse` measures rising
edges only during setup. The original fleet checks omitted that measurement
after the reset. Their windows remain useful for the empirical comparisons
above, but supply no two-sided selection intervals. Charging the full
50 ps maximum step to those windows leaves ff/typ/bcs unresolved. After
all intersections, 112 could be 1,099.61 to 1,221.54 ppm from target
and 113 could be 1,141.21 to 1,262.71 ppm away.

New local runs measure `long_coarse` after the second `tran`, across every
rising half-supply crossing of that run. For a final frequency `f` over 20
cycles and maximum step `s`, allow one step at each endpoint. Widen the
range between the two final frequencies at both ends by the larger of
the two values of `f × (2sf / 20) / (1 − 2sf / 20) + 5e-6 × f`.
Replay rejects a missing, repeated or invalid long-run step.

The revised runs last 40 µs and the baseline runs 48 µs, all at 1.20 V
and 25 °C. The table shows each side's first and last plate offsets from
the grid equilibrium. Steps and frequencies list the run from below first.
Distance is the absolute error interval against 16 MHz before intersection.

| Core | Corner, code | Below (mV) | Above (mV) | Long steps (ps) | Last windows (Hz) | Distance (ppm) |
|---|---|---:|---:|---:|---:|---:|
| revised | ff/typ/bcs 112 | -4.899 to -0.459 | +14.422 to -0.446 | 1.9196, 1.9180 | 16,018,338.9, 16,018,344.5 | 1138.10 to 1154.62 |
| revised | ff/typ/bcs 113 | -4.818 to -0.454 | +14.458 to -0.441 | 1.9190, 1.9189 | 15,980,535.9, 15,980,542.7 | 1208.03 to 1224.57 |
| baseline | tt/bcs/bcs 160 | -1.255 to -0.671 | +0.440 to -0.075 | 2.8784, 2.8784 | 16,016,322.8, 16,016,526.0 | 1010.55 to 1042.50 |
| baseline | tt/bcs/bcs 161 | -1.276 to -0.682 | +0.414 to -0.082 | 2.8780, 2.8766 | 15,982,641.1, 15,982,842.8 | 1062.74 to 1094.52 |

### Checks on the present core

The smallest final gap is 3.55 ppm at sf/typ/bcs. At fs/bcs/bcs the fine
measurements alone put 155 at least 1,086 ppm from 16 MHz and 156 at most
1,035 ppm away. This selection sets the high extreme. The two-sided fleet
windows for 155 check the 7 % share without narrowing either interval.

To check the transfer of the 7 % allowance to ff/bcs/typ and fs/bcs/typ,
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

These four local intervals independently select 128 and 125. They serve
only as a cross-check.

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

**The original fleet oscillator checks from both sides of equilibrium.**
Offsets are from the equilibrium the grid's deck computed.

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
| tt/bcs/bcs | 156 | -0.06 % | -0.79 % (1.08 V, 85 °C) | +0.35 % (1.32 V, -15 °C) | PASS | PASS | 160 | -4.25 % (1.08 V, -40 °C) | +18.43 % (1.32 V, 125 °C) |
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
| revised timing | 4 | 4 | — |
| baseline calibration | 720 | 720 | — |
| baseline fine | 44 | 44 | — |
| baseline fine2 | 8 | 8 | — |
| baseline retarget | 32 | 32 | — |
| baseline timing | 4 | 4 | — |
| baseline grid | 1344 | 1344 | — |

The nominal release, two cold ss units, four revised offset checks, both
timing requests and the baseline retarget request ran locally without a
worker stamp. The last three requests refine selection. Both grids use
only worker-stamped results. The local offset, timing and retarget decks
used ngspice 47 and IHP-Open-PDK `v0.3.0` (`5cccb161`), with OSDI models
built using OpenVAF-Reloaded and `--compile-model-generic`.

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
Replay rejects duplicate unit IDs in the archives or reports. It recomputes
selection over all 256 codes, both verdicts and the terms.
`tables.py` prints the code, timing, corner and term tables. `pack.py` made
the original archives.

**Regenerate the subsets.** From this directory, run
`python3 replay.py --requests ../../_build/repeat`. This writes the two
`fine2` requests and the three local selection requests. With the default
20 % share, `order.py fine --after` generates 20 revised and 32 baseline
decks. The archived revised subset uses 7 % at ff and fs, leaving ff/typ/bcs
and sf/bcs/bcs. The historical baseline subset uses tt/bcs/bcs and fs/typ/wcs.
Each contains two codes at each of two tolerances for each corner, eight
decks per core. Replay checks all 16 digests.

With `PDK_ROOT` set, repeat any local selection request in its own directory
using `klt sim request.json --backend local-parallel --max-workers 4 -o out --report-out report.json`.
The archives `timing-revised.tar.xz`, `timing-baseline.tar.xz` and
`retarget-baseline.tar.xz` keep the same four files per unit as the offset
check below. The retarget request was run in two groups by tolerance.

To repeat the separate offset check, use a fresh work directory.

```sh
python3 -c 'import replay as r; r.b.h.write_request(r.Path("../../_build/offset"), r.offset_entries((r.HERE / "core-revised.spice").read_text()))'
cd ../../_build/offset
klt sim request.json --backend local-parallel --max-workers 2 -o out --report-out report.json
```

`offset-revised.tar.xz` holds each unit's deck, `unit.json`, `stdout.bin` and
`stderr.bin` under `out/`. Replay checks the deck and circuit title against
`offset_entries` and records the deck and transcript digests in the summary.
