# Held-code error with the plate equilibrium taken from charge balance (#48)

**All 1,464 held-code points are inside ±2.5 %: −2.16 % (ff/wcs/wcs code 35, 1.08 V, 125 °C) to +1.71 % (fs/bcs/bcs code 155, 1.08 V, 125 °C), and −2.27 % to +1.81 % with their uncertainty.**
**The ±1.2 % stretch fails**: 25 of 45 corners miss it at every code that can be nearest. At 5 more the result depends on which of two codes is nearest.

**This is not the C5 grade.** The codes come from a window of six per corner, not from all 256, 16 corners still have two possible codes, and the baseline core was not measured with this method. The campaign verdict at ±2.5 % is therefore unresolved. #48 stays open.

## Conditions

Schematic, nothing extracted. Core `design/rcosc_core.spice`, sha256 `d6f2a5c9…`,
unchanged by this record. Bank `design/netlist/rcosc_trim.spice`, sha256
`595f252c…`, in its reduced form with the unit counts as parameters, `ctim_l=9.5u`.
20 fF on `out`, 50 fF on the timing bus, 0.27 fF per switched bottom plate.
IHP-Open-PDK 0.3.0, ngspice 47, batch fleet. One code per joint corner, nearest
16 MHz at 1.20 V / 25 °C, **held** over 1.08, 1.20 and 1.32 V and −40, −15, 0, 25,
55, 85, 105 and 125 °C. Errors are against 16 MHz and include the calibration
residual. The corners are deterministic and **exclude local mismatch**.

## The earlier cold equilibria were solver error

`steady.py` looks for the starting voltage at which the plates of the
switched-off trim units stop drifting in the oscillator's own transient. That
transient uses `abstol=1e-12`. At ss and −40 °C the off switch has a slope
conductance of 7e-14 S, so the plate's whole leakage is below the solver's
current tolerance, and the drift it shows is the residual.

Shown with one trim unit alone, driven by the recorded timing waveform at
ss/−40 °C, 1.08 V from the same start: with `abstol=1e-12` the plate average fell
3.4 mV in 57 µs, with 1e-18 it fell 58 µV in 29 µs, the rate the switch's
static curve gives. These two runs were local probes and are not archived.

Effect at the points both methods measured (1.20 V / 25 °C or as stated):

| Point | Plate by bisection (V) | Plate by charge balance (V) | Frequency by bisection, raw bracket (MHz) | By charge balance (MHz) |
|---|---|---:|---|---:|
| fs/bcs/bcs 155, 25 °C | 0.1733 to 0.1775 | 0.1774 | 16.016798 to 16.018171 | 16.0182 |
| ss/bcs/wcs 96, 25 °C | 0.1276 to 0.1949 | 0.1911 | 15.989869 to 16.018363 | 16.0168 |
| ss/bcs/wcs 96, 1.08 V, −40 °C | 0.0115 to 0.0488 | 0.1684 | 15.828959 to 15.845023 | 15.8921 |
| sf/typ/typ 83, 1.32 V, −40 °C | 0.0868 to 0.1465 | 0.2191 | 16.011285 to 16.037631 | 16.0680 |

**Steady-state frequencies at −40 °C in earlier records are low by about 0.2 to
0.4 %.** The 25 °C figures stand. None of the earlier extremes at 125 °C changes:
there the leakage is far above the tolerance.

On silicon the equilibrium at −40 °C takes tens of milliseconds to reach in this
model (time constant 55 ms at ss). Until then the frequency is higher, by up to
about 1.5 % after a start. The grid is the steady state, as the spec requires.

## Method

`balance.py`, described in the [README](../../README.md#charge-balance-measurement-balancepy-current-method).
The plate's mean voltage is where the off switch's static I(V) curve, averaged
over the simulated plate waveform, is zero. One 3 µs transient near that voltage
gives the frequency; a second start gives the slope to move it there.

**Checked against runs that do not use it** (all in `summary.json`):

| Check | Result |
|---|---|
| Transient from the physical release, tight tolerances, 150 µs, fs/bcs/bcs 1.20 V / 25 °C | Code 155 ends at 16.018775 MHz with its plate 0.9 mV above the computed equilibrium; moved by the measured slope it agrees within 10 ppm with a tight repeat of the grid's deck (16.018610 MHz, one local run, not archived). Code 156 behaves the same |
| The same deck with tolerances ten times tighter or more and half the step, 7 points at 1.08, 1.20 and 1.32 V and −40, 25 and 125 °C | −77 to −32 ppm. The campaign settings always read low |
| One trim unit alone to its own equilibrium from either side, `abstol=1e-18`, up to 4 ms | Where it settles, within 0.1 to 1 mV of the static curve at tt, fs and ss and **3.7 mV at sf, 25 °C**, which sets the 5 mV allowance. At −40 °C sf closes on the computed value from both sides without reaching it in 4 ms, fs ends 1.9 mV away. ss moves toward it from below only |

Not covered: no physical release reaches equilibrium at −40 °C or at a slow
corner, where that takes up to 0.7 s. There the result rests on the static curve and the
direction of the cell runs. A job with further releases, at 125 °C among others, had not
returned when this record was written. One of its decks run locally (fs/bcs/bcs 155, 1.08 V / 125 °C, from the
release, not archived) ended 3 ppm from the grid's value.

**Interval.** Each half-width is the sum of: two sample steps at the two end
crossings, as they were (at most 17 ps, 14 ppm each); 5 mV of plate voltage times
the highest slope the pair of starts allows; 20 % of the correction applied; the
uncertainty of the slope times the distance to equilibrium; and 100 ppm for the
solver. It is a sum of worst cases, 0.02 to 0.11 % of frequency.

**Slope.** It is the frequency difference of the two starts over the distance their
plates really were apart, ± 5 ppm over that distance. The 39 pairs that
ended within 0.02 mV of each other agree within 1.1 ppm. The result is limited to
0.01 to 0.2 /V; the pairs that resolve a slope give 0.018 to 0.17 /V. Two things
make the distance small:

- **Hot plates settle before the window.** At ff from 105 °C and at fs at 125 °C, starts 36 to
  51 mV apart end within 0.4 mV, and both are then within about 0.5 mV of the computed
  equilibrium. The correction is negligible there, but the slope is hardly known, so the
  5 mV allowance is charged at up to 0.2 /V. This gives the widest intervals.
- **The first decks could cancel the kick.** They aimed the second start 30 mV above
  the target with the offset updated in between. At some points, most of them at ff or
  1.32 V, the plates ended less than 3 mV apart, in either direction, while 23 to 40 mV
  above equilibrium. `balance.py` now starts the second run 30 mV above the first.

An earlier version of this record used 0.03 /V for every pair less than 3 mV apart.
That understated the intervals and missed the sign of reversed kicks.

**Retries with the corrected deck** (`retries` in `summary.json`). Six points: each
new frequency is inside the interval of the first run.

| Point | First run, error and half-width | Retry |
|---|---|---|
| ff/bcs/wcs 103, 1.32 V, 25 °C | +0.02 % ± 0.05 % | +0.02 % ± 0.04 % |
| fs/bcs/wcs 100, 1.32 V, 25 °C | +0.04 % ± 0.58 % | +0.32 % ± 0.04 % |
| tt/wcs/bcs 72, 1.08 V, 125 °C | −1.24 % ± 0.05 % | −1.24 % ± 0.05 % |
| ff/wcs/wcs 35, 1.08 V, 125 °C | −2.16 % ± 0.11 % | −2.16 % ± 0.11 % |
| ff/wcs/wcs 35, 1.32 V, −15 °C | −0.02 % ± 0.11 % | −0.02 % ± 0.05 % |
| fs/bcs/bcs 155, 1.08 V, 125 °C | +1.71 % ± 0.08 % | +1.71 % ± 0.09 % |

**Resistor-model `vmax` warnings.** Record 20270101-123000-qualify left their
effect open. In `r3_cmc.va` of the pinned PDK the message is a bare `$warning`
when |V(i,c)| exceeds `vmax`, which the PDK leaves at its default of 9.9e9 V. It
changes no equation, and only a diverging iterate of the operating-point search
can reach that voltage. An accepted solution cannot. **No effect on the verdict.**

## Codes

Six codes around the expected winner were measured at each of the 45 corners
(1.20 V / 25 °C). Frequency falls with every code step and each window crosses
16 MHz, so it holds the nearest code. At 16 corners the
intervals leave two codes possible (tt/typ/typ 83/84, tt/typ/bcs 109/110, ff/typ/bcs 112/113, ff/bcs/typ 127/128, ff/bcs/wcs 102/103, ff/wcs/typ 52/53, ss/bcs/bcs 151/152, ss/wcs/bcs 68/69, fs/typ/typ 83/84, fs/typ/bcs 109/110, fs/bcs/typ 124/125, fs/bcs/bcs 155/156, sf/typ/bcs 109/110, sf/bcs/typ 124/125, sf/bcs/bcs 155/156, sf/wcs/wcs 32/33). The grid holds both, so the
verdict does not depend on which is nearest. The selection itself stays unresolved there. The acceptance criterion asks for all 256 codes. **That
calibration has not been run**; `balance.py calibrate` writes its 720 decks.

## Held-code result

Every cycle of every point swings below 10 % and above 90 % of its supply. The
widest half-interval is 1123 ppm. Each verdict below is for one code.

| Corner | Code | Lowest error | Highest error | ±2.5 % | ±1.2 % |
|---|---:|---|---|---|---|
| ff/bcs/bcs | 159 | −1.22 % (1.32 V, 125 °C) | +0.14 % (1.32 V, 0 °C) | PASS | unresolved |
| ff/bcs/typ | 127 | −1.18 % (1.32 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | PASS | unresolved |
| ff/bcs/typ | 128 | −1.42 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/bcs/wcs | 102 | −1.26 % (1.32 V, 125 °C) | +0.34 % (1.32 V, 0 °C) | PASS | unresolved |
| ff/bcs/wcs | 103 | −1.52 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/typ/bcs | 112 | −1.41 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/typ/bcs | 113 | −1.64 % (1.32 V, 125 °C) | +0.01 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/typ/typ | 86 | −1.58 % (1.32 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/typ/wcs | 65 | −1.65 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | FAIL |
| ff/wcs/bcs | 75 | −1.95 % (1.08 V, 125 °C) | +0.03 % (1.32 V, 25 °C) | PASS | FAIL |
| ff/wcs/typ | 52 | −1.86 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 25 °C) | PASS | FAIL |
| ff/wcs/typ | 53 | −2.15 % (1.08 V, 125 °C) | −0.02 % (1.32 V, 25 °C) | PASS | FAIL |
| ff/wcs/wcs | 35 | −2.16 % (1.08 V, 125 °C) | +0.11 % (1.32 V, 25 °C) | PASS | FAIL |
| fs/bcs/bcs | 155 | −0.85 % (1.08 V, 25 °C) | +1.71 % (1.08 V, 125 °C) | PASS | FAIL |
| fs/bcs/bcs | 156 | −1.05 % (1.08 V, 25 °C) | +1.50 % (1.08 V, 125 °C) | PASS | FAIL |
| fs/bcs/typ | 124 | −0.84 % (1.08 V, 25 °C) | +1.65 % (1.08 V, 125 °C) | PASS | FAIL |
| fs/bcs/typ | 125 | −1.07 % (1.08 V, 25 °C) | +1.41 % (1.08 V, 125 °C) | PASS | FAIL |
| fs/bcs/wcs | 100 | −1.02 % (1.08 V, 25 °C) | +1.40 % (1.08 V, 125 °C) | PASS | FAIL |
| fs/typ/bcs | 109 | −0.88 % (1.08 V, 55 °C) | +0.47 % (1.32 V, 0 °C) | PASS | PASS |
| fs/typ/bcs | 110 | −1.12 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | PASS | PASS |
| fs/typ/typ | 83 | −0.88 % (1.08 V, 55 °C) | +0.50 % (1.32 V, 0 °C) | PASS | PASS |
| fs/typ/typ | 84 | −1.14 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | PASS | PASS |
| fs/typ/wcs | 63 | −1.08 % (1.08 V, 55 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS |
| fs/wcs/bcs | 72 | −1.06 % (1.08 V, 85 °C) | +0.29 % (1.32 V, 25 °C) | PASS | PASS |
| fs/wcs/typ | 50 | −1.06 % (1.08 V, 85 °C) | +0.33 % (1.32 V, 25 °C) | PASS | PASS |
| fs/wcs/wcs | 33 | −1.20 % (1.08 V, 85 °C) | +0.22 % (1.32 V, 25 °C) | PASS | unresolved |
| sf/bcs/bcs | 155 | −0.98 % (1.08 V, 125 °C) | +0.61 % (1.32 V, −15 °C) | PASS | PASS |
| sf/bcs/bcs | 156 | −1.19 % (1.08 V, 125 °C) | +0.40 % (1.32 V, −15 °C) | PASS | unresolved |
| sf/bcs/typ | 124 | −1.04 % (1.08 V, 125 °C) | +0.62 % (1.32 V, −15 °C) | PASS | PASS |
| sf/bcs/typ | 125 | −1.27 % (1.08 V, 125 °C) | +0.38 % (1.32 V, −15 °C) | PASS | FAIL |
| sf/bcs/wcs | 100 | −1.27 % (1.08 V, 125 °C) | +0.44 % (1.32 V, −15 °C) | PASS | FAIL |
| sf/typ/bcs | 109 | −1.22 % (1.08 V, 125 °C) | +0.53 % (1.32 V, −15 °C) | PASS | unresolved |
| sf/typ/bcs | 110 | −1.45 % (1.08 V, 125 °C) | +0.29 % (1.32 V, −15 °C) | PASS | FAIL |
| sf/typ/typ | 83 | −1.27 % (1.08 V, 125 °C) | +0.54 % (1.32 V, −15 °C) | PASS | FAIL |
| sf/typ/wcs | 63 | −1.51 % (1.08 V, 125 °C) | +0.35 % (1.32 V, −15 °C) | PASS | FAIL |
| sf/wcs/bcs | 72 | −1.50 % (1.08 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | PASS | FAIL |
| sf/wcs/typ | 50 | −1.54 % (1.08 V, 125 °C) | +0.33 % (1.32 V, 0 °C) | PASS | FAIL |
| sf/wcs/wcs | 32 | −1.40 % (1.08 V, 125 °C) | +0.53 % (1.32 V, 0 °C) | PASS | FAIL |
| sf/wcs/wcs | 33 | −1.71 % (1.08 V, 125 °C) | +0.21 % (1.32 V, 0 °C) | PASS | FAIL |
| ss/bcs/bcs | 151 | −1.20 % (1.08 V, 85 °C) | +0.84 % (1.32 V, −15 °C) | PASS | unresolved |
| ss/bcs/bcs | 152 | −1.41 % (1.08 V, 85 °C) | +0.63 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/bcs/typ | 121 | −1.38 % (1.08 V, 85 °C) | +0.70 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/bcs/wcs | 96 | −1.28 % (1.08 V, 105 °C) | +0.85 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/typ/bcs | 106 | −1.59 % (1.08 V, 125 °C) | +0.57 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/typ/typ | 80 | −1.56 % (1.08 V, 125 °C) | +0.66 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/typ/wcs | 60 | −1.72 % (1.08 V, 125 °C) | +0.55 % (1.32 V, −15 °C) | PASS | FAIL |
| ss/wcs/bcs | 68 | −1.63 % (1.08 V, 125 °C) | +0.66 % (1.32 V, 0 °C) | PASS | FAIL |
| ss/wcs/bcs | 69 | −1.88 % (1.08 V, 125 °C) | +0.39 % (1.32 V, 0 °C) | PASS | FAIL |
| ss/wcs/typ | 47 | −1.84 % (1.08 V, 125 °C) | +0.50 % (1.32 V, 0 °C) | PASS | FAIL |
| ss/wcs/wcs | 30 | −1.93 % (1.08 V, 125 °C) | +0.46 % (1.32 V, 0 °C) | PASS | FAIL |
| tt/bcs/bcs | 156 | −0.79 % (1.08 V, 85 °C) | +0.35 % (1.32 V, −15 °C) | PASS | PASS |
| tt/bcs/typ | 125 | −0.84 % (1.08 V, 85 °C) | +0.34 % (1.32 V, −15 °C) | PASS | PASS |
| tt/bcs/wcs | 100 | −0.81 % (1.08 V, 85 °C) | +0.40 % (1.32 V, −15 °C) | PASS | PASS |
| tt/typ/bcs | 109 | −0.80 % (1.08 V, 125 °C) | +0.49 % (1.32 V, 0 °C) | PASS | PASS |
| tt/typ/bcs | 110 | −1.03 % (1.08 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | PASS | PASS |
| tt/typ/typ | 83 | −0.85 % (1.08 V, 125 °C) | +0.51 % (1.32 V, 0 °C) | PASS | PASS |
| tt/typ/typ | 84 | −1.11 % (1.08 V, 125 °C) | +0.24 % (1.32 V, 0 °C) | PASS | PASS |
| tt/typ/wcs | 63 | −1.09 % (1.08 V, 125 °C) | +0.33 % (1.32 V, 0 °C) | PASS | PASS |
| tt/wcs/bcs | 72 | −1.24 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 0 °C) | PASS | unresolved |
| tt/wcs/typ | 50 | −1.28 % (1.08 V, 125 °C) | +0.32 % (1.32 V, 0 °C) | PASS | FAIL |
| tt/wcs/wcs | 33 | −1.45 % (1.08 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | PASS | FAIL |

**By corner, at ±1.2 %:**

| Outcome | Corners |
|---|---|
| Misses at every possible code | 25 |
| Misses at one of two possible codes | 5: ff/bcs/typ, ff/bcs/wcs, ss/bcs/bcs, sf/typ/bcs, sf/bcs/typ |
| Inside at every possible code | 11: tt/typ/typ, tt/typ/bcs, tt/typ/wcs, tt/bcs/typ, tt/bcs/bcs, tt/bcs/wcs, fs/typ/typ, fs/typ/bcs, fs/typ/wcs, fs/wcs/typ, fs/wcs/bcs |
| Uncertainty reaches the limit | 4: tt/wcs/bcs, ff/bcs/bcs, fs/wcs/wcs, sf/bcs/bcs |

**Supply, temperature and their interaction**, over all 45 corners. The
interaction is what the sum of the other three terms leaves.

| Term | Lowest | Highest |
|---|---|---|
| Calibration residual | −0.17 % (sf/wcs/wcs code 33, 1.20 V, 25 °C) | +0.16 % (ff/wcs/typ code 52, 1.20 V, 25 °C) |
| Supply alone, at 25 °C | −1.02 % (ss/bcs/wcs code 96, 1.08 V, 25 °C) | +0.55 % (ss/bcs/wcs code 96, 1.32 V, 25 °C) |
| Temperature alone, at 1.20 V | −2.10 % (ff/wcs/wcs code 35, 1.20 V, 125 °C) | +0.33 % (fs/bcs/bcs code 156, 1.20 V, 125 °C) |
| Interaction | −0.86 % (fs/bcs/bcs code 155, 1.32 V, 125 °C) | +2.23 % (fs/bcs/bcs code 155, 1.08 V, 125 °C) |

Both extremes are at 1.08 V and 125 °C. At the fs corners with a bcs resistor
the interaction is positive: the high comparator switches early there, as decision
record 0011 found. Elsewhere the hot slowdown dominates, most at ff with a wcs
resistor. No device attribution beyond that record was made.

## Coverage

- Grid: all 1,464 points (61 corner and code pairs × 24).
- Four grid requests: `first` held codes predicted from earlier screens, and its points
  are used where the code can be nearest. `a` and `b` hold the codes of the window.
  `retry` holds ss/wcs/bcs code 69 and the six retries, and replaces the first run of those six.
- Baseline core of `dcbc37c`: a first code window was lost to a reclaimed Spot
  instance. Nothing is recorded.
- All 256 codes: not run.

## Replay

`python3 replay.py` recomputes `summary.json` from the archives beside it:
`revised-window.jsonl.xz` and `revised-grid*.jsonl.xz` hold every rising
crossing, and for the grids every cycle's extrema with their times;
`qualification.tar.xz` holds the leakage and qualification requests with decks,
unit metadata and transcripts. The decks of the window and the grids are not
stored. `replay.py` writes them again from `core.spice`, the archived leakage curves and
the bank in `design/`, and stops if a unit's recorded sha256 differs.
