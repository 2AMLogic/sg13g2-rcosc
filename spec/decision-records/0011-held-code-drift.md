# 0011 — Core revision to reduce held-code drift

- **Status**: proposed
- **Date**: 2026-12-31
- **Issue**: #48
- **Classification**: design record. It changes circuit devices and sets or
  relaxes no spec row or bound. The ±2.5 % bound and ±1.2 % stretch stay
  proposed.

## Problem

In the early-window schematic screen the held-code error was −7.79 / +33.65 % over supply and
temperature (25 °C slice: −6.17 / +6.51 %). Measured substitutions put most of
it in the high comparator: its pair output cannot fall below the tail node,
which rises with temperature towards the threshold of the skewed 1.5n/0.5p
output inverter, so the comparator trips early (83 mV at ff/wcs/wcs, 125 °C).

## Decision

In the standalone core (`design/rcosc_core.spice`):

| Change | From | To |
|---|---|---|
| High comparator output | skewed inverter | PMOS common-source stage (2/0.5) on an NMOS sink (5/0.5), two inverters |
| Comparator pair / mirror length | 0.5 / 1 µm | 0.25 / 0.5 µm |
| Bias resistor `rppd` length | 170 µm | 110 µm |
| Ladder `rhigh` | 88 / 88 / 88 µm (⅔, ⅓ VDD) | 66 / 132 / 66 µm (¾, ¼ VDD) |
| `R_tim` `rppd` length | 78 µm | 50 µm |
| Low comparator tail width | 10 µm | 20 µm |

This record does not change the trim bank or `C_tim` (record 0010 does). `rcosc_enabled` is unchanged.

## Measured result

The full settled calibration and both C5 grids are pending. The later-window
[verification record](../../sim/held-code/records/20261231-162700-7b4f751/record.md)
shows why the earlier extrema and counts cannot grade this design.

In the early-window schematic screen, code held from 25 °C / 1.20 V, 45 joint corners, 1.08–1.32 V,
−40–125 °C, on the trim bank of record 0010: **−3.10 / +3.23 %, FAIL** at
±2.5 % (78 of 1,080 points) and at ±1.2 %. The unrevised core on the same bank
gives −7.74 / +33.79 % (760 points outside ±2.5 %). See the
[early-window record](../../sim/held-code/records/20261231-160500-d96dd31/record.md).

The per-change before/after table, the drift attribution and the settling
limitation were measured on the bank before record 0010 and are in the
[first record](../../sim/held-code/records/20261231-152500-da16911/record.md),
which graded −3.05 / +3.16 %.

A later [partial settled campaign](../../sim/held-code/records/20261231-194000-d8bbecd/record.md)
measures misses at tested bracket winners: ss/wcs/typ and ss/bcs/wcs are
below −2.5 % at 1.08 V (−2.96 % and −2.78 % at −40 °C). The settled grade is
pending: the codes were not selected across 0–255, and these windows are not
shown to be steady state. It also shows that
frequency falls by up to 1.1 % after release, so early-window numbers,
including those above, are biased.

The revision is kept because it removes the large temperature error. It is not
the schematic that meets the target.

## Steady state (2026-12-31, later than everything above)

The slow drift is the floating bottom plate of each switched-off trim unit
settling to its leakage equilibrium. Moving only that node's initial voltage
moves the frequency. Bracketing from both sides estimates the steady-state
interval (`sim/held-code/steady.py`). The 136 µs checks cover two temperatures
at one corner. The interval and its numerical allowance remain provisional
pending independent checks at limiting points, including from physical release.

The frequencies above were all read before equilibrium, about 1 % high at
nominal, so their held codes are too high and their errors must not be quoted
as steady state. A
[five-corner pilot](../../sim/held-code/records/20261231-210000-52577ec/record.md)
estimates the steady-state intervals on both cores. Its revised cold
extremum is conditional on holding code 48 at ss/wcs/typ, where code 49
is also consistent with the provisional calibration. The C5 grade is pending.

This is circuit behaviour in the model, not only a simulation artefact: after
enable, a part with these floating nodes would drift by about the same amount.
How long that takes on silicon depends on leakage that no measurement here
establishes. Holding the off-state nodes at a defined voltage is the obvious
repair candidate; it has not been designed or simulated.

## Tradeoffs

- Supply current at the nominal point rises from 58.1 to 90.6 µA.
- The wider window puts the comparators' inputs nearer the rails: the high
  reference reaches 0.99 V at 1.32 V, the low one 0.27 V at 1.08 V. A ⅘ / ⅕
  window did worse in the screen (−5.0 / +6.9 % on the subset).
- `R_tim` is shorter, so its end resistance is a larger share. Record 0007's
  resistor pair was sized for 39.8 kOhm and would need sizing again.
- The extracted-circuit allowance stays 50 fF on `cap`. Comparator internal
  nodes are now faster and unextracted, so layout parasitics matter more.
- Mismatch of the new second stage is not simulated.
- Startup was run only with the `.ic` release of the trim bench. Records from
  `sim/core-period-split/`, `sim/trim-bank/` and `sim/period-jitter/` describe
  the earlier core.

## Alternatives screened

Single-supply-and-temperature-subset screens, not graded evidence: more bias
current alone; a beta-multiplier bias; other second-stage sizes; wider input
pairs; a delay capacitor; larger drive devices. None brought the subset inside
±2.5 %.

## Open

- The low-supply failures: comparator delay still changes the overshoot
  fraction with supply. Candidates are a supply-independent bias with resized
  tails, or a delay term that rises with supply.
- Complete the settled calibration and both grids. Investigate the cause of the
  slow drift, and reach steady state at cold, where the 20 ppm test can pass
  too early. More bias current alone is not enough (about 0.25 % for 44 µA in an
  early-window screen).
- `rcosc_enabled` has the same skewed high-comparator inverter.

## Supply compensation (2027-01-01, later than everything above)

The standalone core changes again:

| Change | From | To | Purpose |
|---|---|---|---|
| Ladder end segments | `rhigh` only | plus diode-connected NMOS 0.22/1.5 (`vl`) and PMOS 0.66/1.5 (`vh`) | Their current rises steeply with supply, which widens the comparator window and offsets the delay effect |
| Bias `rppd` length | 110 µm | 80 µm | Less comparator delay |
| `R_tim` | `rppd` 50 µm | `rppd` 49 µm plus `rhigh` 2/0.96 µm | Negative tempco offsets the hot slowdown from the diodes |

Every figure, pilot and extremum earlier in this record, the "Steady state"
section included, is for the core **before** this change.

An [ideal-capacitor screen](../../sim/held-code/records/20270101-035000-supcomp/record.md)
(schematic, five joint corners, 1.08–1.32 V, −40 / 25 / 125 °C, trim held,
bank replaced by one capacitor, error relative to 1.2 V / 25 °C) gives
−2.99 / +3.25 % before and **−2.53 / +2.03 %** after. The screen is not a C5
grade, and ±2.5 % is not met even in it.

Tradeoffs: `vdd` current at 1.2 V / 25 °C rises from 75–91 to 93–112 µA. The
window now depends on two weak-inversion devices whose mismatch, and whose
leakage against the model, are not checked. The slow corners keep about −2.2 %
at low supply. Drift was not re-attributed to devices, and the floating
off-state nodes are unchanged.

A [partial check on the real bank](../../sim/held-code/records/20270101-035000-supcomp/record.md)
(seven supply/temperature points per corner, codes predicted and several steps
high at three corners) measures drift of −2.83 / +1.90 % from each corner's own
1.2 V / 25 °C point. At ss/bcs/wcs, with code 93 held from the 1.2 V / 25 °C
calibration check, the provisional error at 1.08 V / −40 °C spans −2.655 %
to −2.622 % relative to 16 MHz. **±2.5 % is not met.**

## Two-stage low comparator and a supply-flat bias (2027-01-01, later than everything above)

The standalone core changes again:

| Change | From | To | Purpose |
|---|---|---|---|
| Low comparator | first stage drives the latch; tail 20/1 | NMOS common-source second stage (2/0.5) on a PMOS source (5/0.5), one inverter; tail 10/1 | Its trip point no longer depends on the swing from the tail node to the latch threshold, which moved with supply and temperature |
| Bias | `rppd` 80 µm into an NMOS diode 10/0.5 | the same into an NMOS 5/0.5 with a second `rppd` (7 µm) between its gate and drain | A peaking source: the mirrored current sits near its maximum against the resistor current, so it is nearly flat against supply |
| Ladder diodes | NMOS 0.22/1.5 (`vl`), PMOS 0.66/1.5 (`vh`) | removed | They over-compensated at fast corners and slowed the core when hot |
| `R_tim` | `rppd` 49 µm plus `rhigh` 2/0.96 µm | `rppd` 46.5 µm plus `rsil` 0.5/37 µm | Positive tempco offsets the speed-up with temperature that the peaking bias adds |

Every figure earlier in this record is for a core **before** this change.

**Named contributions, measured at one corner.** A local probe at ss/wcs/typ,
25 °C, with the bank replaced by an ideal capacitor, times the loop from the
timing node crossing a tap to the drive node. From 1.08 to 1.32 V the delay
after the low tap fell by 1.37 ns on the previous core and falls by
0.27 ns now; after the high tap, 0.68 ns and 0.27 ns.
The low tap moved from 0.2468 / 0.2439 / 0.2400 of the supply (the NMOS diode) and is now
constant to four digits. Frequency at 1.08 / 1.32 V against 1.20 V goes from
−2.08 / +1.14 % to −0.90 / +0.43 %. What remains at this corner is not split further
between the comparators' residual delay change, the logic and the drive.

**Screen.** An
[ideal-capacitor screen](../../sim/held-code/records/20270101-090000-lowcmp2/record.md)
(schematic, all 45 joint corners, 1.08–1.32 V, −40 / 25 / 125 °C, bank replaced
by one capacitor trimmed per corner at 1.2 V / 25 °C and held, error relative
to that point) gives −2.53 % (ss/bcs/wcs, 1.08 V, −40 °C) / +2.11 % (ff/bcs/bcs, 1.32 V, 125 °C) on the previous core and
**−1.24 % (ss/wcs/wcs, 1.08 V, 125 °C) / +2.23 % (fs/bcs/bcs, 1.08 V, 125 °C)** on this one. The previous core's screen in this record
used five corners and no ff corner. The screen is not a C5 grade.

The low side is repaired and the high side is not. 42 corners lie within
−1.24 / +0.96 %. The three fs corners with a bcs resistor reach +2.20 to +2.23 % at
one point, 1.08 V / 125 °C, and lie within −0.92 / +0.90 % at their other
eight. The values were chosen on seven corners that had no fs corner with a bcs
resistor, where they read −1.23 / +0.61 %, and were not chosen again after the
45-corner screen.

**Real bank.** A
[check on the real bank](../../sim/held-code/records/20270101-090000-lowcmp2/record.md#real-bank-check)
(schematic, bank of record 0010, 20 fF on `out`, 50 fF on `cap`, 0.27 fF per
bottom plate, eight joint corners, trim code nearest 16 MHz at 1.20 V / 25 °C
within a window of codes and held, 1.08 and 1.32 V at −40 / 25 / 125 °C plus
the calibration point, provisional steady-state intervals, error relative to
16 MHz including the calibration residual) has a held-code result at two
corners. The error spans **−1.17 % to +0.54 %** at ss/bcs/wcs (code 96),
where the previous core measured −2.655 to −2.622 % at 1.08 V / −40 °C, and
**−1.29 % to +0.37 %** at sf/typ/typ (code 83). All seven points of both are
inside ±2.5 %.

At fs/bcs/bcs, the corner that limits the screen, the window could not tell
codes 155 and 156 apart. The limiting points ran at codes 160 to 162. Drift
relative to those codes' own 1.20 V / 25 °C points spans −0.98 % to +1.66 %.
Neither candidate has a held-code result. At ff/wcs/typ the window could
not distinguish codes 52 and 53, and only two limiting points ran, both
at 49. At fs/wcs/wcs eight limiting points ran at codes 32 and 33 without
any calibration points. Three corners had no measurements. In all, 132
of 252 points did not run for lack of fleet capacity.

**The C5 grade is still pending.** The full calibration over 256 codes, the
1,080-point grid on both cores and the validation of the steady-state
measurement are not done, the screen leaves 0.27 points at fs/bcs, and the real
bank has no held-code result there. The ±2.5 % bound is not shown to be met.

Tradeoffs:

- `vdd` current at 1.2 V / 25 °C over the 45 corners goes from 93–136 to
  86–116 µA.
- The result depends on the bias operating point. In the seven-corner screen a
  bias diode 4 µm wide instead of 5 µm reaches +5.3 % at fs/wcs/wcs, 1.08 V,
  125 °C, and a 5 µm peaking resistor instead of 7 µm reaches +2.1 %. The
  fs/bcs excursion above is the same effect at the resistor corner with the
  most bias current. Mismatch between the bias diode and its mirrors is not
  simulated.
- The weak-inversion ladder diodes, whose mismatch and leakage were unchecked,
  are gone.
- The low comparator has one more internal node and one more bias branch.
  Startup was run only from the `.ic` release.
- `R_tim` now has a silicided-poly piece (7 Ω/sq, about 0.5 kΩ of 24 kΩ). Record
  0007's resistor pair would need sizing again.

Alternatives screened (seven corners, in the same record): the second stage
with the diodes kept (worse at ff corners, −5.0 / +3.3 %); the peaking bias
without the second stage (−2.5 / +2.4 %); the second stage without the peaking
bias (−1.8 / +1.6 %); a silicided peaking resistor that tracks temperature
(no better after re-trimming the tempco, and two units failed to converge).

Open:

- The hot, low-supply, fast-NMOS excursion is the largest remaining term and is
  not removed at its cause. A local probe at fs/bcs/bcs places it in the high comparator, which switches 2.4 ns sooner at 1.08 V / 125 °C than at 25 °C while the delay after the low tap moves 0.2 ns. Its input pair leaving saturation under the PMOS mirror is the suspected cause. A second probe with the mirror and second-stage PMOS three times wider no longer switches early at that corner (−1.05 % instead of +2.23 % at that point, against its own 1.20 V / 25 °C); it is a lead with no screen behind it and is not in the committed core.
- The ss corners keep about −0.9 to −1.2 % at 1.08 V in the screen.
- The floating off-state nodes, the measurement validation and the full
  campaign, as before.

## Measurement qualification (2027-01-01, later than everything above)

The core does not change in this section. The
[qualification record](../../sim/held-code/records/20270101-123000-qualify/record.md)
checks the steady-state measurement on the committed core against transients
that do not use it, at twelve points of four corners (schematic, real bank,
codes of the previous record's calibration windows). It is not a grade.

- **No release demonstrates settlement within 30 to 240 µs.** Seven runs at
  fs/bcs/bcs and ff/wcs/typ are inconclusive. Their five-window means end
  within 3.2 ppm of the original raw intervals and each end window is within
  4.3 ppm. AVG can start up to one sample before its printed start. At the
  assumed maximum plate excursion of VDD this allows 107 to 132 µV of error
  in those runs, already above the 64 µV limit over 8 µs. This error can mimic
  drift, so the report includes it in both the fitted drift interval and the
  independent net movement bound. The five runs at ss/bcs/wcs and sf/typ/typ
  show movement beyond the limit in 30 µs at 125 °C or 240 µs at 25 and −40 °C.
  At −40 °C they were still 0.9 % above the estimate after 240 µs. No release
  run validates a cold point.
- **The bisection's windows were wrong at slow and cold points.** Holding its two
  bracket edges for 20 to 80 µs showed the upper edge rising, not falling, at
  five of twelve points, at two of them only between the ends of the hold. The window at 1 µs read the plate average 46 to
  175 µV high. `steady.py` now reads at 3.5 and 6 µs. At sf/typ/typ, 1.32 V,
  −40 °C the held upper run read 78 ppm higher at the end. **The cold points of
  every earlier steady-state result in this record can be low**. None of them has
  been run again.
- **The sign of a small drift was not reliable either.** ngspice averages whole
  time steps, and the error of the two averages can exceed the 20 µV floor. The
  collector now bounds it and uses only runs whose drift exceeds it. That
  widens 139 of 207 intervals, by up to 0.76 %. Earlier results in this record
  were collected without the bound, so their intervals can be too narrow.
- **With both repairs, eight of the ten points that have bracket edges close
  from both sides when held.** At sf/typ/typ, 125 and −40 °C the plates move too
  little to show a direction, and nothing confirms those brackets. The held runs
  cross by at most 3.8 ppm in the mean of their last five windows and by up to
  16.5 ppm in a single window, which is unexplained. Five inconclusive releases have a
  retimed bracket, all at 25 °C. All 25 end windows lie inside their respective
  raw intervals.
- **The two hot fs/bcs/bcs releases have no retimed bracket.** At code
  155, 125 °C and 1.08 or 1.32 V, both retimed readings are within 12 Hz
  of the measured release mean. The deck tries both starts even when the
  first drift is unresolved. They can meet on the same side of equilibrium,
  so the collector reports `starts_met` without an interval at both points.
  A bracket requires a resolved rise and fall. The rising run's final
  plate average may exceed the falling run's by up to 20 µV.
- **Nearest code remains unresolved.** At 1.20 V and 25 °C, the release
  means of codes 155 and 156 at fs/bcs/bcs differ in distance to 16 MHz by
  92 ppm of the target. Codes 52 and 53 at ff/wcs/typ differ by 190 ppm.
  Neither pair has complete in-cycle swing evidence from releases or holds.
  The releases also lack an independent bound on frequency sensitivity near
  equilibrium. Held intervals now allow one 0.1 ns step at each crossing,
  about 160 ppm each way at 16 MHz over 20 cycles. This error can repeat
  across windows. All bisection cycles have verified swing, and the provisional
  100 ppm allowance each way leaves both codes of each pair in `select`.
- **Real bank at fs/bcs/bcs**, the corner of the screen's +2.23 % point, with
  the code held over all 24 points (1.08 / 1.20 / 1.32 V, −40 to 125 °C, error
  against 16 MHz including the calibration residual, provisional intervals
  from the 1 and 3.5 µs windows): −0.86 % (1.08 V, 25 °C) to +1.72 % (1.08 V,
  125 °C) at code 155 and −1.07 % to +1.51 % at code 156. Either code is
  inside ±2.5 % at all 24 points and outside ±1.2 % at one.
- **Real bank at the ss/wcs limit**, same conditions: −1.63 % (1.08 V, 125 °C) to
  +0.57 % (1.32 V, 25 °C) at ss/wcs/wcs code 29, unique in its calibration
  window, and −1.57 % (1.08 V, 125 °C) to +0.58 % (1.32 V, 25 °C) at ss/wcs/typ
  code 46. Both are inside ±2.5 % at all 24 points and outside ±1.2 % at four,
  all at 1.08 V, with one more straddling it. **Code 47 can also win at ss/wcs/typ
  and has only a calibration reading.** The ideal-capacitor screen gave
  −1.24 % at the 125 °C point of ss/wcs/wcs, so the real bank is about
  0.4 points lower there.
- **Real bank at tt/typ/typ**, same conditions, where codes 83 and 84 can both
  win: −0.86 % to +0.47 % at code 83 and −1.12 % to +0.21 % at code 84 (low at
  1.08 V / 125 °C, high at 1.32 V / 0 °C), inside ±1.2 % at all 24 points.
- All six grids run at these four corners are inside ±2.5 % at all 24 points,
  from −1.63 % to +1.72 %, both at 1.08 V / 125 °C. At ss/wcs/typ that covers one
  of the two codes that can win.
- The corners are deterministic and exclude local mismatch. Six of these grid
  points logged resistor-model `vmax` warnings whose effect is not established;
  none is a quoted extreme.

**The C5 grade is still pending.** This is four corners of 45 and a window of
codes at each; the ±2.5 % bound is not shown to be met.

Open:

- No release establishes a steady-state frequency. The ss corner relies on
  the hold check. Both sf/typ/typ brackets remain unconfirmed.
- The deck's plate averages need interpolated ends before a campaign. With the
  present ones most slow points stop at a bracket the collector cannot use.
- The grid at ss/wcs/typ code 47.
- The largest error at every corner measured is at 1.08 V and 125 °C: +1.7 %
  at fs/bcs/bcs (the high comparator, as above) and −1.6 % at ss/wcs.
- `select` cannot name one code where adjacent codes are closer than the
  100 ppm allowance. The allowance is unchanged.
- The hot, low-supply, fast-NMOS excursion, the floating off-state nodes and
  the full campaign on both cores, as before.

## Plate equilibrium from charge balance (2027-01-02, later than everything above)

The core and the bank do not change in this section. The
[record](../../sim/held-code/records/20270102-070000-balance/record.md)
replaces the bisection as the steady-state measurement and repeats the
held-code grid (schematic, real bank, code nearest 16 MHz at 1.20 V / 25 °C held,
error against 16 MHz including the calibration residual, no mismatch).

- **The bisection was wrong where the plate's leakage is small.** It read the
  plate's drift in a transient whose current tolerance, 1e-12 A, exceeds that
  leakage at −40 °C. Every −40 °C steady-state frequency earlier in this record
  is low by about 0.2 to 0.4 %. The figures at 25 °C stand, and so do the
  quoted extremes at 125 °C.
- **The equilibrium now comes from the off switch's static curve**, averaged over
  the simulated plate waveform. Tight-tolerance transients from the physical
  release confirm it where the plate settles within a practical run.
- **The `vmax` warnings are resolved.** The model only prints them, at 9.9e9 V,
  during the operating-point search. They cannot affect a frequency.
- **The 1,464 fleet points fall inside ±2.5 %.** Errors range from −2.16 %
  (ff/wcs/wcs code 35, 1.08 V, 125 °C) to +1.71 % (fs/bcs/bcs code 155,
  1.08 V, 125 °C), or −2.27 % to +1.83 % with uncertainty. The ±1.2 %
  stretch fails at every candidate in 24 corners and at one candidate in
  six more.
- **The six-code windows require 1,488 points.** Accounting for both starts'
  crossing uncertainty in the slope adds ss/bcs/wcs code 97 alongside 96.
  The windows leave 17 of 45 corners with two candidates. All 24 local
  checks of code 97 meet ±2.5 % and four miss ±1.2 %. They lack a worker
  PDK stamp, so the fleet grid for this code remains open.
- **Terms.** Supply alone −1.02 % (ss/bcs/wcs code 96, 1.08 V, 25 °C) to +0.55 % (ss/bcs/wcs code 96, 1.32 V, 25 °C);
  temperature alone −2.10 % (ff/wcs/wcs code 35, 1.20 V, 125 °C) to +0.33 % (fs/bcs/bcs code 156, 1.20 V, 125 °C);
  interaction −0.86 % (fs/bcs/bcs code 155, 1.32 V, 125 °C) to +2.23 % (fs/bcs/bcs code 155, 1.08 V, 125 °C).
- **No circuit repair follows from this.** The measured points leave at least
  0.23 percentage points to the target, uncertainty included. The C5 grade stays pending on the items below.

Further work includes calibration over all 256 codes, the baseline core on the
same method, mismatch, and the floating off-state nodes themselves. They settle over
tens of milliseconds at ss, −40 °C, so a part started cold runs up to about
1.5 % fast until then.

## All 256 codes calibrated and every candidate held (2027-01-02, later than everything above)

The core and the bank do not change. The
[record](../../sim/held-code/records/20270102-093500-campaign/record.md)
calibrates all 256 codes at 1.20 V / 25 °C on the present core and holds every
code that can be nearest 16 MHz over the 24 points (schematic, real bank, no
mismatch, error against 16 MHz including the calibration residual).

- **The calibration confirms the six-code windows.** At 42 of 45 corners
  (10,752 of 11,520 points) the nearest code and the set of possible codes are
  the window's. The frequency falls with the code at every step (17.2 to
  80.4 kHz) and every nearest code is interior (30 to 159). A reclaimed Spot
  instance took the sf/typ row; those three corners keep the window's codes.
- **All 1,488 fleet points are inside ±2.5 %**, uncertainty included: −2.27 %
  to +1.83 %. The ±1.2 % stretch fails at every candidate in 25 corners and at
  one of two in five more. ss/bcs/wcs code 97 now has fleet points and misses
  at both codes.
- **The verdict stays unresolved** because 17 corners keep two possible codes
  and three corners lack the full calibration. The intervals (half-widths 112
  to 727 ppm over the calibration) rest on the 100 ppm solver allowance and the
  5 mV plate allowance; at the open corners the candidates' absolute errors differ by
  81 to 614 ppm and the half-widths sum to 544 to 781 ppm. Tight repeats agree
  with the calibration (+16 to +90 ppm) and do not separate them. Any
  admissible selection would meet ±2.5 %; the record does not claim the pass.
- **Terms** as above: supply −1.02 % to +0.55 %, temperature −2.10 % to
  +0.33 %, interaction −0.86 % (1.32 V, 125 °C) to +2.23 % (1.08 V, 125 °C).
- **The baseline core did not run**, so the before/after comparison this
  record owes stays open with it.
- **No circuit repair follows.** Every candidate meets the target. What is
  left is to establish which code is nearest at 17 corners, a measurement
  question (a plate allowance per MOS corner, or an independent settled
  release at 25 °C), not a circuit one.

Still open for #48: the baseline core on this method, all 256 codes at the
three sf/typ corners, the 17 selections, a release check at −40 °C or a slow
corner, and mismatch.

## Schematic verdict and baseline comparison (2027-01-02, later than everything above)

The core and the bank do not change. The
[record](../../sim/held-code/records/20270102-150000-verdict/record.md) completes
the calibration over all 256 codes at all 45 corners of both cores, proves the
nearest code at the 17 corners left open, and measures the core this record
started from (`dcbc37c`) on the same bank with the same method. Schematic, code
held from 1.20 V / 25 °C over 1.08 to 1.32 V and −40 to 125 °C, 45 joint corners,
no mismatch, error against 16 MHz including the calibration residual.

- **The schematic meets ±2.5 %.** All 1,080 points lie between −2.16 %
  (ff/wcs/wcs code 35) and +1.50 % (fs/bcs/bcs code 156), both at 1.08 V and
  125 °C, or −2.27 % to +1.62 % with uncertainty. Nothing blocks the verdict: one
  proven interior code at each corner and no missing point.
- **It misses the ±1.2 % stretch** at 28 of 45 corners.
- **The baseline fails both bounds at every corner** on the same bank. With
  one code held per corner, the 1,080 points span −7.53 % at ff/wcs/typ
  code 86, 1.08 V and −40 °C to +33.88 % at ff/wcs/bcs code 112, 1.32 V
  and 125 °C. Code 113 at ff/wcs/bcs is excluded by calibration.
- **Supply and temperature effects shrink**, including their interaction.
  The table gives each term's frequency error from lowest to highest.

  | Term | Before (`dcbc37c`) | Now |
  |---|---|---|
  | Calibration residual | −0.11 to +0.14 % | −0.13 to +0.15 % |
  | Supply alone, at 25 °C | −6.05 to +6.38 % | −1.02 to +0.55 % |
  | Temperature alone, at 1.20 V | −4.29 to +22.73 % | −2.10 to +0.33 % |
  | Interaction of the two | −4.78 to +4.68 % | −0.85 to +2.23 % |
- **Identified contributions.** The high comparator's early trip when hot was the
  baseline's largest term and is repaired (first section). The delay after the low
  tap moved with supply and no longer does (two-stage section). What is left at
  fs/bcs is the high comparator switching 2.4 ns sooner at 1.08 V / 125 °C.
  **Unexplained:** the slowdown at 125 °C that sets the low extreme at ff/wcs/wcs is
  not attributed to a device.
- **No further repair is made.** The target is met with 0.23 points to spare on the
  low side, uncertainty included. That margin has to cover extraction (#50) and the
  mismatch this record does not simulate. The wider PMOS mirror of the two-stage
  section remains the lead if more is needed on the high side.
- **Measurement.** The steady state is checked against seven runs from the physical
  release and against runs started on both sides of equilibrium. At −40 °C only the
  two-sided runs apply.
- **Selection.** Each two-sided interval uses the maximum rising-edge step
  measured in the long transient itself. Local repeats with that measurement
  resolve ff/typ/bcs on the present core and tt/bcs/bcs on the baseline.
  Targeting the initial plate voltage independently for each code resolves the
  other seven baseline pairs. Both grids use fleet results throughout.
- **Calibration uncertainty.** Retargeting the plate still leaves corrections
  up to 450 ppm on the revised core's first fine pass. The interval charges
  20 % of the correction at the upper slope in addition to the slope spread,
  except for fine calibration at ff and fs on this core. There it charges 7 %
  based on comparisons with uncorrected two-sided runs (at most 5.57 % at ff
  and 3.58 % at fs). Independent local starts near equilibrium confirm codes
  128 at ff/bcs/typ and 125 at fs/bcs/typ with 20 %. The baseline and all
  grid points keep the full 20 %.

Tradeoffs stay as listed in the sections above: 86 to 116 µA at 1.2 V / 25 °C,
dependence on the bias operating point, one more internal node and bias branch in
the low comparator, and a silicided piece in `R_tim`. `rcosc_enabled` still has the
earlier comparators, so a layout that integrates enable needs the schematic grade
repeated on that revision (#49).
