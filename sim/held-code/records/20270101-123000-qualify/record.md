# Steady-state measurement checked against transients that do not use it (#48)

**Not a grade.** The steady-state measurement of `steady.py` was compared, on
the committed schematic core with the real trim bank, with transients that do
not use it, at twelve points of four corners.

- **Seven of twelve releases settled within 30 to 240 µs.** They cover
  fs/bcs/bcs at 1.08 to 1.32 V, 25 and 125 °C, and ff/wcs/typ at 1.20 V / 25 °C.
  The mean of their last five windows is within 3.2 ppm of the original raw
  interval (worst single window 4.3 ppm). With the new windows, five of those
  seven have brackets and every end window lies inside its raw interval. At
  the two hot points the starts meet without proving a bracket. At ss and sf
  the releases did not demonstrate settlement in 30 µs at 125 °C or 240 µs
  at 25 and −40 °C. The seven pass both a drift fit and an independent bound on how
  much rounding the averaging windows can change the net movement.
- **The measurement had a defect at slow and cold points, now repaired.** Its
  first window, at 1 µs, read the plate average 46 to 175 µV high. At four of
  twelve points a run below equilibrium was taken for the upper bracket edge.
  At sf/typ/typ, 1.32 V, −40 °C the estimate was 189 to 236 ppm low, outside
  its own 100 ppm allowance. The windows are now at 3.5 and 6 µs. Run again,
  the ten points that have bracket edges all close from both sides when the
  edges are held for 20 to 80 µs. Single windows of the two held runs cross by
  up to 16.5 ppm and leave the raw interval by up to 5.4 ppm; the means of
  their last five windows cross by up to 3.8 ppm and stay inside it.
- The deck tries a second start even when the first run shows no drift.
  `starts_met` records close readings without assigning a frequency interval.
  A rising run may end up to 20 µV above a falling run because the plate
  averages cannot resolve the order at that scale.
- **Neither calibration pair is resolved.** The widened bisections retain
  155 and 156 at fs/bcs/bcs and 52 and 53 at ff/wcs/typ. The release and hold
  logs lack evidence of full swing in some cycles of each pair. The releases
  also lack a bound on frequency sensitivity near equilibrium. Their frequency
  comparisons stand, but neither check establishes the nearest code.
- **Real bank, code held, four corners.** With the code nearest 16 MHz at
  1.20 V / 25 °C (within a window of codes) held over 1.08, 1.20 and 1.32 V at
  eight temperatures from −40 to 125 °C, every code that can win is inside
  ±2.5 % at all 24 points of its corner: **−1.63 % (ss/wcs/wcs, 1.08 V, 125 °C)
  to +1.72 % (fs/bcs/bcs code 155, 1.08 V, 125 °C)** over fs/bcs/bcs,
  ss/wcs/wcs, ss/wcs/typ and tt/typ/typ. Error against 16 MHz, provisional
  intervals from the old windows. Three of the four corners have points
  outside ±1.2 %.

This is not the C5 campaign: four corners of 45, windows of codes, and cold
points checked only for consistency. The ±2.5 % bound is **not shown to be
met** and #48 stays open.

## Conditions

Schematic. Core `design/rcosc_core.spice`, sha256 `d6f2a5c9850a79bd7b43b2865a2260bb22df6442381f5ae0803aadb30fade023`
(the two-stage low comparator and peaking bias of
[the previous record](../20270101-090000-lowcmp2/record.md)); the real trim bank
`design/netlist/rcosc_trim.spice`, sha256 `595f252c40165934f069b6272403f5494f83e4e1890fba7704bac557fcf1b7a0`,
in the reduced form of record 0010. 20 fF on `out`, 50 fF on the timing bus,
0.27 fF per bottom plate, `reltol=1e-4`, 0.1 ns maximum step. IHP-Open-PDK
0.3.0, ngspice 47, one thread per unit, batch fleet (KLT runner 0.10.9).
Nothing here is extracted. Frequencies are steady-state estimates or long
transients, as each table says; errors are against 16 MHz and include the
calibration residual.

The corners are deterministic. **Local mismatch is not covered by any figure
here**, in the trim bank, the comparators or the bias mirrors.

Six of the bank grid's units logged resistor-model `vmax` warnings ("voltage is
greater than specified by vmax"): on two resistors of the reference divider at
ss/wcs/wcs code 29 and ss/wcs/typ code 46, each at 1.20 V / −15 °C and 1.32 V /
−40 °C, and on the timing resistor `Rt` at fs/bcs/bcs codes 155 and 156, 1.32 V /
0 °C. All 104 messages come before the initial solution of a transient is printed, none
during one. **Their effect on the frequency has not been established.** The
six points are kept in the table of the bank; none of them is a quoted lowest
or highest point.

## What ran

| Request | Units | `steady.py` that wrote the decks | Returned |
|---|---:|---|---|
| `qualify` | 12 from the release, 12 bisections with both edges held, 12 plain bisections | stop rule and windows as merged before this record (1 and 3.5 µs, 7 µs runs) | 36 of 36 |
| `bank/cal` | 47 calibration points, three corners | the same | 47 of 47 |
| `bank/known` | 34 grid points at fs/bcs/bcs | second run always made; windows still 1 and 3.5 µs | 34 of 34 |
| `bank/grid-*` | 92 grid points, three corners | the same as `bank/known` | 92 of 92, on the second submission |
| `qualify-retimed` | the 12 bisections with both edges held, again | as committed here (3.5 and 6 µs, 9.5 µs runs) | 12 of 12 |

The twelve validation points are in [`points.json`](points.json): five at
fs/bcs/bcs (codes 155 and 156 at 1.20 V / 25 °C, code 155 at 1.08 V / 25 °C,
1.08 V / 125 °C and 1.32 V / 125 °C), codes 52 and 53 at ff/wcs/typ, three at
ss/bcs/wcs code 96 (1.20 V / 25 °C, 1.08 V / 125 °C, 1.08 V / −40 °C) and two at
sf/typ/typ code 83 (1.32 V at 125 and −40 °C). They are the corners the
[previous record](../20270101-090000-lowcmp2/record.md) calibrated, so every
code is one that record could select.

Three kinds of unit, all from [`qualify.py`](../../qualify.py):

- **From the release.** The bench with only `.ic v(vc)=0`: no voltage is set on
  the floating bottom plates, so the run does not depend on the bisected
  initial condition in any way. 240 µs at 25 and −40 °C, 30 µs at 125 °C. Each
  of its windows gives the frequency over 20 cycles and the plate average over
  16; the last five windows are 2 µs apart.
- **Both edges held.** The bisection deck of `steady.py`, unchanged, followed
  in the same ngspice process by an 80 µs (20 µs at 125 °C) transient from each
  of its two final bracket edges.
- **Plain bisection.** The deck the campaign uses.

A run from the release counts as **settled** only if the plate is shown to
drift by less than 8 µV/µs over its five end windows (64 µV over their 8 µs).
That is the rate the bisection cannot resolve (20 µV over the 2.5 µs between
its windows).

*Rounding of the window edges.* The deck passes the edges of each plate average
as `$&qa` and `$&qb`, which ngspice cuts to six significant digits: steps of
10 ps up to 10 µs, 0.1 ns up to 100 µs and **1 ns beyond 100 µs**. The plate
carries the oscillation, so a window that is too long or too short by part of
a nanosecond reads a different average. ngspice prints the crossing times to
16 digits and, beside each average, the edges it used. Let *s* be the excess
duration over 16 cycles divided by the duration actually averaged. Both edges
are rising crossings. If the plate there is *e* volts above its cycle mean,
the window reads *s·e* high. This model assumes the same *e* across the five
windows and neglects changes in the waveform over the slipped fractions.

*Two checks on movement.* `qualify.py` fits a straight drift and *e* to the
five averages. The residuals give a 95 % interval for the drift (Student's
*t*, two degrees of freedom). A small residual alone can be misleading when
frequency and plate voltage relax together. We discard a fit that requires
|*e*| greater than VDD or cannot separate drift from slip. Independently of
the fit, the largest possible correction to the **net** movement is
VDD × |*s*₅ − *s*₁|. It covers every constant *e* from −VDD to +VDD.

The supply bound allows a full rail-to-rail excursion from the mean in either
direction. The resistor-driven timing bus drives the floating plate through
`Xcoff`, with `Cpoff` and the off NMOS to ground. That capacitive divider
attenuates the bus swing. The bound concerns ripple around the mean, so the
plate itself can go negative. A [separate probe](#plate-excursion-probe)
at ff/wcs/typ code 53 measured about −0.276 V at the crossing relative to the
mean at 1.20 V. This checks the scale at one point. The bound and common
edge offset remain model assumptions for the other points.

- **Settled** requires the whole fitted interval inside ±64 µV and the
  absolute net movement plus its maximum correction below 64 µV.
- **Not settled** means the fitted interval is wholly outside ±64 µV. If
  the fit was discarded, the net movement must still exceed or equal 64 µV
  in magnitude even after the largest possible correction.
- **Not resolved** covers the remaining cases. Only a settled release can
  order codes, and only under the further conditions below. Other releases
  give upper bounds under the assumption that the plate approaches
  equilibrium from above.

*Change still to come.* Settlement limits movement during the last 8 µs.
A plate with a 31 µs time constant can pass while the frequency is still
63 Hz from equilibrium, enough to reverse two codes whose distances differ
by 100 Hz. Ordering needs independent bounds on both the remaining voltage
change and its effect on frequency.

For a single relaxing plate, consider an earlier window from 6 µs on, at least
5 mV from the final reading after allowing for edge slip. Let *movement* be
the minimum voltage change since that window and *drift* the upper limit on
movement over the final 8 µs. The model in `distance_left` solves for the
remaining voltage *R* using

ln(1 + drift / *R*) / 8 µs = ln(1 + movement / *R*) / time since the window.

An exponential gives equality for exact movements. The bound assumes that
the plate's rate relative to its distance from equilibrium never falls as it
approaches equilibrium. A second, slower state can violate that assumption.

Converting *R* to hertz requires an independent upper limit on the magnitude
of the frequency slope over the remaining voltage range. The largest ratio
of frequency change to voltage change from the earlier windows gives no such
limit. **No release in this archive has an independently established slope
limit.** The report leaves `max_hz_per_v`, `residual_hz` and `equilibrium_hz`
unset (`null`) and withholds all release orders. It still compares measured
frequencies with both bisection intervals.

The synthetic tests in `sim/tests/test_qualify_record.py` supply limits from
their frequency laws. With a known limit, the comparison widens the span of
the five end readings on both sides by the largest *R* times that limit.
A resolved drift, an unusable relaxation estimate or unverified swing still
precludes ordering.

- For a linear 400 kHz/V response and a 31 µs time constant, the drift
  excludes zero at 240 µs. At 401 µs the bounded intervals identify code 52.
- For a plate displacement *z* in volts and a frequency shift in hertz of
  400000·*z* + 5000·*z*/(0.0005 + *z*), the slope reaches 10.4 MHz/V at
  equilibrium. Ratios from the earlier windows peak near 1.16 MHz/V. At
  219 µs the smaller value would incorrectly select 53 over 52. The analytic
  limit leaves both possible. At equilibrium 52 is closer by 50 Hz.

Two synthetic ngspice 47 regressions in `sim/tests/test_qualify_record.py`
exercise the checks. In `DRIFTING`, a plate drifting at −34 µV/µs reads a net
−5 µV, but the fit recovers −272 ± 6 µV. In `COUPLED`, frequency and voltage
relax with the same 5 µs time constant. The fit would remove the entire
transient by assigning *e* about +39.77 V. The measured change is −215.48 µV
and the maximum correction at 1.20 V is 6.50 µV. The report discards the fit
and rejects settlement, so the still-moving frequency cannot pick the wrong
code.

*Window times.* `meas` takes the first rise after a window's start, however
late it comes, so an oscillation that begins late can give several windows the
same cycles and a plate that appears not to move. The collector checks the
printed crossings of every window of every run: it must open within 1.25 cycles
of its start, and its average must span 16 ± 0.25 cycles. A bisection that
fails has the status `mistimed_windows` and no frequency; a release or hold
that fails is a failed unit. **No run here fails.** Over the 1,959 bisection
runs and all the long runs, every window opened within one cycle of its start,
and the spans were within 0.08 cycles of 16. Two ngspice 47 regressions
(`SyntheticOscillator`) cover an output that appears at 6.035 µs in the
bisection and at 27.5 µs in a 30 µs release. Before the timing and bracket
checks the first was `converged` at 16.0127 to 16.0159 MHz for a 16 MHz
equilibrium. A long run must also have room for the 6 µs reading and five
end windows at 2 µs spacing. The minimum length is 18.5 µs. An earlier deck
could omit that reading at 18 µs. Such a unit now fails individually.

*Swing in each cycle.* The MIN and MAX cards also receive rounded crossing
times. For each of the 20 cycles in the last window the collector checks the
reported `at=` times against the full-precision rising crossings. Both extrema must
lie strictly inside their assigned cycle and reach the 10 % and 90 % supply
thresholds. A missing threshold or an out-of-cycle extremum leaves swing
unverified. The frequency still comes from the original crossings.

For example, cycle 0 of the fs/bcs/bcs code 155 release at 1.20 V and 25 °C
starts at 237.516106451 µs. Its reported minimum of −35.474 mV occurred at
237.516065453 µs, in the preceding cycle. In a synthetic ngspice 47 regression
the same effect gives 0 V for a cycle whose minimum is actually 0.24 V, above
the 0.12 V limit.

Counting the reused releases once, **72 of 1,120** reported minima in the
release and hold runs fell outside their assigned cycles. Even allowing for
a neighbouring card's reading, **53 cycles** contain no reported minimum.
All maxima were inside their cycles. Every one of the 39,180 bisection
cycles had both thresholds inside its own crossings. A “no” in a swing column
here indicates incomplete evidence. The archive cannot distinguish a weak
cycle from a missed minimum.

The tables distinguish the **mean of a run's five end windows**, the
**worst single end window** of a release and, for holds, the **worst single
window** from the one the bisection reads to the end.

## From the release

<!-- table first 0 -->
| Corner | Code | Supply | Temp. | Run (µs) | Settled | Plate net move / range as read (µV) | Max. correction to net move (µV) | Fitted drift ± 95 % (µV) | Reading at the bisection's window, above raw upper edge (ppm) | Mean of the five end windows (MHz) | Their spread (ppm) | Mean outside raw interval (ppm) | Worst end window outside raw interval (ppm) | Mean outside widened interval (ppm) | Swing verified |
|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | 240 | yes | -21 / 21 | 6.81 | -17 ± 44 | +8108 | 16.024917 | 0.9 | +0.0 | +0.0 | +0.0 | no |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | 240 | yes | -26 / 300 | 14.80 | -26 ± 32 | +8071 | 15.978116 | 2.3 | +3.2 | +4.3 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | 240 | yes | -5 / 10 | 40.84 | -4 ± 32 | +4848 | 15.864207 | 2.8 | +0.0 | +0.0 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | 30 | yes | +0 / 24 | 0.02 | +0 ± 6 | +1 | 16.274004 | 0.6 | -0.7 | -1.0 | +0.0 | yes |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | 240 | yes | -1 / 270 | 14.66 | -6 ± 51 | +5224 | 16.017698 | 1.5 | +0.0 | +0.0 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | 30 | yes | +0 / 30 | 2.62 | -0 ± 5 | +1 | 15.990983 | 0.4 | +0.1 | +0.4 | +0.0 | no |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | 240 | yes | +1 / 4 | 7.40 | +1 ± 12 | +5198 | 15.983774 | 2.2 | +0.0 | +0.0 | +0.0 | no |
| sf/typ/typ | 83 | 1.32 V | 125 °C | 30 | not resolved | -718 / 726 | 51.14 | -668 ± 1150 | +7213 | 15.879096 | 34.6 | +0.0 | +12.8 | +0.0 | yes |
| sf/typ/typ | 83 | 1.32 V | -40 °C | 240 | no | -1275 / 1275 | 1454.66 | -1685 ± 226 | +10213 | 16.169944 | 42.9 | +9133.9 | +9155.9 | +9033.0 | no |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | 30 | no | -52502 / 52502 | 13.24 | — | +7365 | 15.870576 | 1472.8 | +3518.8 | +4261.2 | +3418.4 | yes |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | 240 | no | -843 / 864 | 26.35 | -848 ± 8 | +9514 | 15.980379 | 15.6 | +9033.9 | +9042.3 | +8933.0 | no |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | 240 | no | -1411 / 1411 | 24.29 | -1394 ± 97 | +8184 | 16.113672 | 28.9 | +7334.1 | +7350.1 | +7233.4 | no |
<!-- end -->

The raw interval is the span of the bisection's last rising and last falling
run; the widened one adds 100 ppm at each end and is what `steady.py` reports.

- **Seven runs settled, and all seven end inside the widened interval.** Their
  fitted drift over the last 8 µs is at most 26 µV. The closest a 95 %
  interval comes to the 64 µV limit is 61 µV at ff/wcs/typ code 52. The
  largest absolute net change including the maximum correction is 46.2 µV.
  For the two runs with ranges of 270 and 300 µV, the fit gives *e* near
  −0.27 V and the net changes including that allowance are at most 16.2
  and 41.1 µV respectively. The furthest mean is 3.2 ppm outside the raw
  interval and the furthest single end window 4.3 ppm. These runs cover the five
  fs/bcs/bcs points (1.08, 1.20 and 1.32 V at 25 or 125 °C) and the two ff/wcs/typ codes at
  1.20 V / 25 °C. Their last five windows agree within 2.8 ppm.
- Of those seven, only fs/bcs/bcs code 155 at 1.08 V and 125 °C has verified
  swing in every cycle of its final window. All four calibration releases
  at 1.20 V and 25 °C lack at least one in-cycle minimum.
- **Five are not shown to settle**: every point at ss/bcs/wcs and sf/typ/typ.
  Four are still moving. At ss/bcs/wcs, 1.08 V, 125 °C the fitted offset of
  7.36 V is implausible (dash in the drift column). The plate falls 52.5 mV
  with at most 13.24 µV of net correction. At sf/typ/typ, 1.32 V, 125 °C
  the plate falls 718 µV, mostly between the first two of the five windows.
  A straight drift fits poorly and the result is unresolved. After 240 µs
  at −40 °C the frequency is still 0.90 to 0.91 % above the estimate and
  the plate still moving. The five runs do not contradict the estimate (none is
  below its raw interval, as an upper bound must not be) and they do not confirm it.
- The reading at the bisection's window is what a transient from the release reads in the window the
  bisection uses. At 25 °C it is 0.48 to 0.82 % above the estimate, and 0.95 to
  1.02 % at −40 °C. That is the size of the error in every frequency recorded
  before the steady-state measurement, and the reason a release run of
  practical length cannot validate a cold point.

## Holding the two edges

<!-- table first 1 -->
| Corner | Code | Supply | Temp. | Bisection | Runs | Raw width (ppm) | Hold (µs) | Lower edge's node moved (µV) | Upper edge's node moved (µV) | Edges bracket | Outside raw interval, mean of five end windows (ppm) | Outside raw interval, worst window (ppm) | Crossed, mean of five end windows (ppm) | Crossed, worst window (ppm) | Swing verified on both runs |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | converged | 9 | 65.7 | 80 | +1790 | +161 | **no** | +2.1 | +11.8 | 0.0 | 9.4 | no |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | converged | 9 | 57.5 | 80 | +1727 | +50 | yes | +3.2 | +19.4 | 0.0 | 14.9 | yes |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | converged | 9 | 65.8 | 80 | +1830 | -1428 | yes | +0.0 | +0.2 | 0.0 | 2.6 | yes |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | converged | 2 | 0.0 | 20 | +12 | -10 | yes | -0.6 | -0.8 | 0.5 | 1.3 | yes |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | converged | 9 | 56.1 | 80 | +975 | -1561 | yes | +0.0 | -0.3 | 0.0 | 0.0 | no |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | converged | 2 | 0.0 | 20 | -11 | +14 | yes | -0.4 | -0.8 | 0.3 | 0.7 | no |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | converged | 9 | 53.5 | 80 | +887 | -1673 | yes | +0.0 | -0.3 | 0.0 | 0.1 | yes |
| sf/typ/typ | 83 | 1.32 V | 125 °C | converged | 6 | 97.7 | 20 | +1712 | -609 | yes | +0.0 | +0.3 | 3.5 | 5.7 | no |
| sf/typ/typ | 83 | 1.32 V | -40 °C | converged | 15 | 76.9 | 80 | +3971 | +2873 | **no** | +78.1 | +82.2 | 0.0 | 0.0 | no |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | converged | 9 | 81.4 | 20 | +1789 | -269 | yes | +0.0 | +0.3 | 0.0 | 0.0 | yes |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | converged | 15 | 95.8 | 80 | +2051 | +773 | **no** | +30.4 | +41.7 | 0.0 | 0.0 | yes |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | too_wide | 12 | 107.2 | 80 | +1786 | +258 | **no** | +8.2 | +10.7 | 0.0 | 0.0 | no |
<!-- end -->

The lower edge is the last run the bisection classified as rising, the upper
the last it classified as falling. Held for longer, the lower edge's plate
must keep rising and the upper edge's keep falling. The collector accepts a pair
of held runs only as a repeat of its own bisection: each starts at the voltage
of its edge and reads that edge's frequency in the bisection's window within
1 ppm (the worst here is 0.35 ppm). **At four of the twelve
points the upper edge rose instead** (by more than the 100 µV the comparison
allows for the rounding of window edges, which is at most about 30 µV here): the run the bisection had read as falling was
below the equilibrium. The steady state is then above where that run ended, and
nothing bounds it from above. For these four, the mean of the end windows
outside the raw interval is therefore a lower bound on how far the steady state
is outside: at sf/typ/typ, 1.32 V, −40 °C the frequency was 78 ppm above the
raw upper edge after 80 µs and still climbing. The widened interval still held every one of
these runs as far as they went, but nothing in this request bounds where the
cold ones end. The second request below does: **at sf/typ/typ, 1.32 V, −40 °C
the steady state is 189 to 236 ppm above the raw upper edge, outside the
100 ppm allowance.**

At the other eight points neither edge moved the wrong way by more than 50 µV.
Five closed on each other. At ff/wcs/typ code 53 the upper edge rose 50 µV,
inside the tolerance, so that point is within one such step of the same
defect. At the two fs/bcs/bcs points at 125 °C the edges stayed within
14 µV. Over all twelve the end-window means
of the two held runs crossed by at most 3.5 ppm. Single windows crossed by up
to 14.9 ppm (ff/wcs/typ code 53, at 14 µs), where the run from the lower edge
read 19.4 ppm above the raw upper edge.

### Cause: the first window was read too early

<!-- table first 3 -->
| Corner | Code | Supply | Temp. | Edge | 1 to 3.5 µs (µV) | 3.5 to 6 µs (µV) | 6 µs to the end (µV) |
|---|---:|---|---:|---|---:|---:|---:|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | upper | -93 | +72 | +88 |
| ff/wcs/typ | 52 | 1.20 V | 25 °C | lower | +1089 | +757 | +1033 |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | upper | -159 | +16 | +34 |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | lower | +1005 | +703 | +1024 |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | upper | -319 | -250 | -1178 |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | lower | +378 | +332 | +1498 |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | upper | -16225 | +1 | -10 |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | lower | +345 | -0 | +12 |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | upper | -396 | -305 | -1256 |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | lower | +188 | +182 | +793 |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | upper | -30687 | -3 | +17 |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | lower | +305 | +1 | -12 |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | upper | -414 | -316 | -1357 |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | lower | +170 | +161 | +726 |
| sf/typ/typ | 83 | 1.32 V | 125 °C | upper | -2082 | -478 | -131 |
| sf/typ/typ | 83 | 1.32 V | 125 °C | lower | +6328 | +1324 | +388 |
| sf/typ/typ | 83 | 1.32 V | -40 °C | upper | -28 | +110 | +2762 |
| sf/typ/typ | 83 | 1.32 V | -40 °C | lower | +27 | +171 | +3799 |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | upper | -177 | -102 | -168 |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | lower | +1066 | +677 | +1111 |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | upper | -24 | +29 | +744 |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | lower | +32 | +84 | +1967 |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | upper | -36 | +10 | +248 |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | lower | +28 | +74 | +1712 |
<!-- end -->

The plate average of each held edge, differenced between the windows. Where the
plate is far from equilibrium the three columns have one sign. At the eight
edges nearest it (both ff/wcs/typ upper edges and both edges of the three slow
or cold points), the step from 1 to 3.5 µs is 46 to 175 µV lower than the step
from 3.5 to 6 µs: the window at 1 µs still carries a faster start-up transient
and reads high. A run slightly below equilibrium therefore showed a falling
average, was classified as above, and became the upper edge. The slow cold
points are where the true drift over 2.5 µs is smallest, so the transient
decides the sign there. What that faster transient is was not probed. From
3.5 µs on, the step of each of the 24 runs either has the sign of the rest of
its hold or is below the 20 µV floor.

## Three repairs to `steady.py`

1. **Windows at 3.5 and 6 µs, run 9.5 µs** (was 1 and 3.5 µs, 7 µs). This is the
   repair for the defect above. With the new windows every one of the ten
   points that has bracket edges closes from both sides when held. Five of
   these also have a settled release.
2. **Try both starts when drift is unresolved.** At ff/wcs/bcs, code 52,
   1.32 V, 125 °C the first run moved 18.6 µV between its windows, under the
   20 µV floor. The old deck stopped there. With the new stop rule the same
   netlist gave two runs ending 10.5 µV apart, at 16.706972 and 16.706777 MHz.
   The collector reports `starts_met` and leaves the interval empty. If the
   lower start falls, the deck repeats that start and the point remains
   `unbracketed`.
3. **Allow for the resolution of the plate averages.** At fs/bcs/bcs, code 155,
   1.08 V, 125 °C the rising run ended 1.7 µV above the falling one and the
   collector raised `bracket is inverted`. Plate averages closer than 20 µV are
   no longer ordered; a frequency reversal beyond 100 ppm still is an error,
   for a rising and a falling run and for two starts that met.

Repairs 2 and 3 were found with three single-point local runs (one ngspice
process each), whose decks and transcripts are under `probe/` in the archive.
Each has a regression case with the measured values in
`sim/tests/test_qualify_record.py`.

The `SyntheticOscillator` regression shows why meeting alone cannot bound
frequency. A clamp brings both starts to 0.18 V. A 10 ms leakage time constant
governs the remaining 40 mV to equilibrium. Both runs rise only 10 µV between
windows and end 0.5 µV apart. At 400 kHz/V they still read about 16 kHz low.
Using the two readings as bounds, even with the 100 ppm allowance, would pick
synthetic code 52. At equilibrium code 53 is exactly on target. Neither
observation now supplies an interval for selection.

## The same twelve points with the new windows

`qualify-retimed` runs the twelve hold units again with decks written by the
committed `steady.py`. The release runs are the first request's: a release deck
contains no bisection, the two requests' release decks are byte-identical, and
the collector checks each copied unit against its deck's sha256.

<!-- table retimed 1 -->
| Corner | Code | Supply | Temp. | Bisection | Runs | Raw width (ppm) | Hold (µs) | Lower edge's node moved (µV) | Upper edge's node moved (µV) | Edges bracket | Outside raw interval, mean of five end windows (ppm) | Outside raw interval, worst window (ppm) | Crossed, mean of five end windows (ppm) | Crossed, worst window (ppm) | Swing verified on both runs |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | converged | 8 | 67.3 | 80 | +1033 | -1027 | yes | +0.0 | +0.1 | 0.0 | 0.0 | no |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | converged | 8 | 72.7 | 80 | +1024 | -1074 | yes | +0.0 | -0.2 | 0.0 | 16.5 | no |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | converged | 9 | 57.1 | 80 | +1498 | -1178 | yes | +0.0 | +0.0 | 0.0 | 2.6 | yes |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | converged | 8 | 85.7 | 80 | +3052 | -1256 | yes | +0.0 | +0.3 | 3.8 | 12.1 | no |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | converged | 8 | 85.5 | 80 | +3001 | -1357 | yes | +0.0 | +0.3 | 2.7 | 16.0 | yes |
| sf/typ/typ | 83 | 1.32 V | 125 °C | converged | 5 | 30.2 | 20 | +616 | -131 | yes | +0.0 | +0.2 | 0.0 | 0.0 | no |
| sf/typ/typ | 83 | 1.32 V | -40 °C | converged | 10 | 47.3 | 80 | +95 | -226 | yes | +0.0 | +5.4 | 0.0 | 0.0 | no |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | converged | 9 | 53.0 | 20 | +1111 | -168 | yes | +0.0 | +0.3 | 0.0 | 0.0 | yes |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | too_wide | 13 | 131.5 | 80 | +744 | -690 | yes | +0.0 | +0.4 | 0.0 | 0.0 | yes |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | too_wide | 13 | 107.2 | 80 | +650 | -570 | yes | +0.0 | +0.2 | 0.0 | 0.0 | yes |
<!-- end -->

- **Every lower edge rose and every upper edge fell**, at all ten points that
  have edges, including the four that failed above. The end-window means of
  every held run are inside the raw interval. Single windows left it by up to
  5.4 ppm (sf/typ/typ, 1.32 V, −40 °C, the upper edge at 10 µs).
- The two fs/bcs/bcs points at 125 °C have no edges. At 1.08 and 1.32 V the
  starts end 0.9 and 0.2 µV apart respectively. Neither point shows both a
  rise and a fall, so the deck makes no hold runs. The settled release means
  are within 12 Hz of both readings at each point. The report retains these
  measurements and marks the missing interval comparisons with a dash.
- The end-window means of the two held runs crossed by at most 3.8 ppm
  (fs/bcs/bcs code 155, 1.20 V, 25 °C, where the run from the lower edge ended
  108 µV above the other). **Single windows crossed by up to 16.5 ppm**:
  ff/wcs/typ code 53 at 40 µs, then fs/bcs/bcs code 156 (16.0 ppm at 60 µs) and
  code 155 (12.1 ppm at 73.5 µs, inside the last five). Under the one-slow-state
  model the runs never cross. How much of this is scatter of single readings
  and how much a state the model leaves out was not separated, so 16.5 ppm, not
  3.8, is the disagreement seen at these points.
- ss/bcs/wcs at 25 °C and at −40 °C is `too_wide` after 13 runs (107 and
  132 ppm): bounded, and wider than the convergence limit.

<!-- table retimed 3 -->
| Corner | Code | Supply | Temp. | Edge | 1 to 3.5 µs (µV) | 3.5 to 6 µs (µV) | 6 µs to the end (µV) |
|---|---:|---|---:|---|---:|---:|---:|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | upper | -1248 | -643 | -1027 |
| ff/wcs/typ | 52 | 1.20 V | 25 °C | lower | +1089 | +757 | +1033 |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | upper | -1314 | -695 | -1074 |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | lower | +1005 | +703 | +1024 |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | upper | -319 | -250 | -1178 |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | lower | +378 | +332 | +1498 |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | upper | -396 | -305 | -1256 |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | lower | +793 | +676 | +3052 |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | upper | -414 | -316 | -1357 |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | lower | +767 | +648 | +3001 |
| sf/typ/typ | 83 | 1.32 V | 125 °C | upper | -2082 | -478 | -131 |
| sf/typ/typ | 83 | 1.32 V | 125 °C | lower | +11684 | +2245 | +616 |
| sf/typ/typ | 83 | 1.32 V | -40 °C | upper | -186 | -31 | -226 |
| sf/typ/typ | 83 | 1.32 V | -40 °C | lower | -93 | +49 | +95 |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | upper | -177 | -102 | -168 |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | lower | +1066 | +677 | +1111 |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | upper | -90 | -30 | -690 |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | lower | -24 | +29 | +744 |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | upper | -78 | -27 | -570 |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | lower | -18 | +27 | +650 |
<!-- end -->

At the six edges of the three slow or cold points the step from 1 to 3.5 µs
is still 45 to 155 µV lower than the next one. The bisection no longer reads
it.

<!-- table retimed 0 -->
| Corner | Code | Supply | Temp. | Run (µs) | Settled | Plate net move / range as read (µV) | Max. correction to net move (µV) | Fitted drift ± 95 % (µV) | Reading at the bisection's window, above raw upper edge (ppm) | Mean of the five end windows (MHz) | Their spread (ppm) | Mean outside raw interval (ppm) | Worst end window outside raw interval (ppm) | Mean outside widened interval (ppm) | Swing verified |
|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | 240 | yes | -21 / 21 | 6.81 | -17 ± 44 | +7482 | 16.024917 | 0.9 | +0.0 | +0.0 | +0.0 | no |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | 240 | yes | -26 / 300 | 14.80 | -26 ± 32 | +7439 | 15.978116 | 2.3 | +0.0 | +0.0 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | 240 | yes | -5 / 10 | 40.84 | -4 ± 32 | +4712 | 15.864207 | 2.8 | +0.0 | +0.0 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | 30 | yes | +0 / 24 | 0.02 | +0 ± 6 | — | 16.274004 | 0.6 | — | — | — | yes |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | 240 | yes | -1 / 270 | 14.66 | -6 ± 51 | +5086 | 16.017698 | 1.5 | +0.0 | +0.0 | +0.0 | no |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | 30 | yes | +0 / 30 | 2.62 | -0 ± 5 | — | 15.990983 | 0.4 | — | — | — | no |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | 240 | yes | +1 / 4 | 7.40 | +1 ± 12 | +5060 | 15.983774 | 2.2 | +0.0 | +0.0 | +0.0 | no |
| sf/typ/typ | 83 | 1.32 V | 125 °C | 30 | not resolved | -718 / 726 | 51.14 | -668 ± 1150 | +5373 | 15.879096 | 34.6 | +9.9 | +33.4 | +0.0 | yes |
| sf/typ/typ | 83 | 1.32 V | -40 °C | 240 | no | -1275 / 1275 | 1454.66 | -1685 ± 226 | +9960 | 16.169944 | 42.9 | +8895.4 | +8917.4 | +8794.5 | no |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | 30 | no | -52502 / 52502 | 13.24 | — | +6871 | 15.870576 | 1472.8 | +3522.7 | +4265.1 | +3422.4 | yes |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | 240 | no | -843 / 864 | 26.35 | -848 ± 8 | +9374 | 15.980379 | 15.6 | +8898.8 | +8907.3 | +8798.0 | no |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | 240 | no | -1411 / 1411 | 24.29 | -1394 ± 97 | +8102 | 16.113672 | 28.9 | +7261.6 | +7277.6 | +7160.9 | no |
<!-- end -->

Five of the seven settled releases have a retimed bracket. All 25 end
windows lie inside their respective raw intervals. The five releases that
did not demonstrate settlement ended above their intervals.

<!-- table retimed 4 -->
| Corner | Code | Supply | Temp. | Raw interval, first request (MHz) | Raw interval, second request (MHz) | Second's lower edge above first's raw upper edge (ppm) | Above first's widened upper edge (ppm) | First's widened interval holds the second's raw one |
|---|---:|---|---:|---|---|---:|---:|---|
| ff/wcs/typ | 52 | 1.20 V | 25 °C | 16.023921 to 16.024973 | 16.024408 to 16.025487 | -35 | -135 | yes |
| ff/wcs/typ | 53 | 1.20 V | 25 °C | 15.977146 to 15.978065 | 15.977529 to 15.978691 | -34 | -134 | yes |
| fs/bcs/bcs | 155 | 1.08 V | 25 °C | 15.863649 to 15.864693 | 15.863712 to 15.864618 | -62 | -162 | yes |
| fs/bcs/bcs | 155 | 1.08 V | 125 °C | 16.274015 to 16.274015 | starts_met | — | — | — |
| fs/bcs/bcs | 155 | 1.20 V | 25 °C | 16.017388 to 16.018286 | 16.016798 to 16.018171 | -93 | -193 | yes |
| fs/bcs/bcs | 155 | 1.32 V | 125 °C | 15.990981 to 15.990981 | starts_met | — | — | — |
| fs/bcs/bcs | 156 | 1.20 V | 25 °C | 15.983492 to 15.984348 | 15.982879 to 15.984246 | -92 | -192 | yes |
| sf/typ/typ | 83 | 1.32 V | 125 °C | 15.877716 to 15.879267 | 15.878460 to 15.878939 | -51 | -151 | yes |
| sf/typ/typ | 83 | 1.32 V | -40 °C | 16.022354 to 16.023587 | 16.026617 to 16.027375 | +189 | +89 | **no** |
| ss/bcs/wcs | 96 | 1.08 V | 125 °C | 15.813639 to 15.814927 | 15.814027 to 15.814865 | -57 | -157 | yes |
| ss/bcs/wcs | 96 | 1.08 V | -40 °C | 15.835789 to 15.837307 | 15.837344 to 15.839426 | +2 | -98 | **no** |
| ss/bcs/wcs | 96 | 1.20 V | 25 °C | 15.994639 to 15.996353 | 15.995790 to 15.997504 | -35 | -135 | yes |
<!-- end -->

**What the old windows cost.** At eight of the ten points with two brackets
the raw intervals overlap and the first request's widened interval holds
the second's raw one.
At the two −40 °C points it does not. At sf/typ/typ, 1.32 V, −40 °C the second
request's interval lies wholly above the first's widened one, by 89 to
136 ppm: the first estimate was 189 to 236 ppm (0.02 %) low, twice the
allowance. At ss/bcs/wcs, 1.08 V, −40 °C the second interval starts at the
first's raw upper edge and ends 34 ppm above its widened one. Frequencies from
decks with the 1 and 3.5 µs windows (this record's `qualify` and `bank/*`, and
every earlier steady-state record) can therefore be low by about 0.02 % at
−40 °C, at the corners tried.

<!-- table retimed 2 -->
| Corner | Measurement | Lower code: distance (kHz) | Higher code: distance (kHz) | Can be nearest |
|---|---|---|---|---|
| fs/bcs/bcs | bisection, raw interval | 155 : 16.798 to 18.171 | 156 : 15.754 to 17.121 | 155, 156 |
| fs/bcs/bcs | bisection, widened by 100 ppm | 155 : 15.197 to 19.773 | 156 : 14.156 to 18.719 | 155, 156 |
| fs/bcs/bcs | from the release, settled | — | — | not available |
| fs/bcs/bcs | between the two held edges | — | — | not available |
| ff/wcs/typ | bisection, raw interval | 52 : 24.408 to 25.487 | 53 : 21.309 to 22.471 | 53 |
| ff/wcs/typ | bisection, widened by 100 ppm | 52 : 22.806 to 27.090 | 53 : 19.711 to 24.069 | 52, 53 |
| ff/wcs/typ | from the release, settled | — | — | not available |
| ff/wcs/typ | between the two held edges | — | — | not available |
<!-- end -->

The second request's raw intervals at fs/bcs/bcs are 86 ppm wide (54 to
56 in the first) and overlap in distance to 16 MHz. The two pairs of held
means crossed by 3.8 and 2.7 ppm. At ff/wcs/typ the raw interval favours 53.
The widened intervals allow either code at both corners. Neither pair has
complete swing evidence from releases or held runs. Code 53's held runs
crossed by 16.5 ppm at 40 µs, or 0.26 kHz against the 3 kHz difference
between the two codes' measured distances.

## The deck and the collector agree

The bisection's decisions are made by the deck, inside ngspice, and checked
afterwards by the collector from the printed transcript. Both `qualify.py` and
`bank.py` require every start voltage and the stop to match the replay. A
disagreement fails that unit and excludes its interval and any holds from
comparisons and grid coverage. The qualification report keeps the reason
under both `units.failed` and `deck_agreement.disagreeing`.

- All 24 bisection transcripts of `qualify`, all 12 of `qualify-retimed` and
  all 173 of `bank/*` replay exactly, as do all 120 archived transcripts of the
  previous record under its stop rule.
- ngspice keeps seven significant digits of a `meas` result in the vector the
  deck then reads, and prints the same seven. The deck and the collector
  therefore decide on identical numbers. Across the 1,959 windows in these
  209 bisections, the largest change from the 16-digit period ngspice also
  prints is 0.405 ppm (ss/wcs/typ code 46, 1.32 V, −15 °C).
- Three points ran as both a hold unit and a plain unit in `qualify`. The
  bisection text is the same (its sha256 is in `bisections.csv`) and all runs
  are identical.

## Which code is nearest

<!-- table first 2 -->
| Corner | Measurement | Lower code: distance (kHz) | Higher code: distance (kHz) | Can be nearest |
|---|---|---|---|---|
| fs/bcs/bcs | bisection, raw interval | 155 : 17.389 to 18.287 | 156 : 15.652 to 16.508 | 156 |
| fs/bcs/bcs | bisection, widened by 100 ppm | 155 : 15.787 to 19.888 | 156 : 14.053 to 18.106 | 155, 156 |
| fs/bcs/bcs | from the release, settled | — | — | not available |
| fs/bcs/bcs | between the two held edges | — | — | not available |
| ff/wcs/typ | bisection, raw interval | 52 : 23.921 to 24.973 | 53 : 21.935 to 22.854 | 53 |
| ff/wcs/typ | bisection, widened by 100 ppm | 52 : 22.318 to 26.576 | 53 : 20.337 to 24.451 | 52, 53 |
| ff/wcs/typ | from the release, settled | — | — | not available |
| ff/wcs/typ | between the two held edges | — | — | not available |
<!-- end -->

These distances use the first request at 1.20 V and 25 °C. The raw
bisections favour 156 at fs/bcs/bcs and 53 at ff/wcs/typ. The release
means are 17.698 and 16.226 kHz from 16 MHz for 155 and 156, and 24.917
and 21.884 kHz for 52 and 53. Those differences of 92 and 190 ppm of
16 MHz are small enough that widening the bisections by 100 ppm each way
leaves both codes of each pair in `select`.

“Not available” means the measurement cannot order this pair. The release
means have no bound on the remaining frequency change. A hold requires
inward movement, every window from the bisection's reading onward inside
the widened interval, uncrossed end means and verified swing on both runs
of both codes. At ff/wcs/typ the upper
edge of code 52 rose 161 µV in the first request. Even where the edges
bracket without crossing, swing remains unverified for at least one code
in each pair.

## Real bank, held code

**Conditions.** Schematic, real bank. The code is the one nearest 16 MHz at
1.20 V / 25 °C within a window of codes (not all 256), then held over 1.08,
1.20 and 1.32 V at −40, −15, 0, 25, 55, 85, 105 and 125 °C: 24 points. Error is
against 16 MHz and includes the calibration residual. Intervals are the
provisional ones of `steady.py` with the 1 and 3.5 µs windows, so a −40 °C
point can be about 0.02 % low (the defect above). Four corners of 45.

<!-- table bank 0 -->
| Corner | Code | Selection | At 1.20 V / 25 °C (%) | Points bounded | Lowest (%) | Highest (%) | Outside / straddling ±2.5 % | Outside / straddling ±1.2 % | All 24 inside ±2.5 % |
|---|---:|---|---|---:|---|---|---|---|---|
| ss/wcs/wcs | 29 | unique in its window | -0.039 to -0.009 | 24 of 24 | -1.631 (1.08 V, 125 °C) | +0.508 (1.32 V, 25 °C) | 0 / 0 | 4 / 0 | yes |
| ss/wcs/typ | 46 | unique in its window | +0.003 to +0.033 | 24 of 24 | -1.571 (1.08 V, 125 °C) | +0.544 (1.32 V, 25 °C) | 0 / 0 | 4 / 0 | yes |
| tt/typ/typ | 83 | one of 83 / 84 | +0.110 to +0.136 | 24 of 24 | -0.863 (1.08 V, 125 °C) | +0.466 (1.32 V, 0 °C) | 0 / 0 | 0 / 0 | yes |
| tt/typ/typ | 84 | one of 83 / 84 | -0.154 to -0.129 | 24 of 24 | -1.123 (1.08 V, 125 °C) | +0.201 (1.32 V, 0 °C) | 0 / 0 | 0 / 0 | yes |
| fs/bcs/bcs | 155 | one of 155 / 156 | +0.099 to +0.124 | 24 of 24 | -0.862 (1.08 V, 25 °C) | +1.723 (1.08 V, 125 °C) | 0 / 0 | 1 / 0 | yes |
| fs/bcs/bcs | 156 | one of 155 / 156 | -0.113 to -0.088 | 24 of 24 | -1.070 (1.08 V, 25 °C) | +1.512 (1.08 V, 125 °C) | 0 / 0 | 1 / 0 | yes |
<!-- end -->

- **fs/bcs/bcs** is the corner of the ideal-capacitor screen's highest point
  (+2.23 % at 1.08 V / 125 °C). With the real bank and the code held, both
  codes that can win stay inside ±2.5 % at all 24 points: **−0.86 % to +1.72 %
  at code 155, −1.07 % to +1.51 % at code 156**. The high point is the same one
  as in the screen, 1.08 V / 125 °C, and it is the one point of each code
  outside ±1.2 %. The low point is 1.08 V / 25 °C. All 48 points are
  `converged` (raw span at most 100 ppm). Seven points of each code are units
  of `qualify`, the other 17 of `bank/known`. Both grids remain conditional
  on the code held.
- **ss/wcs/wcs**, code 29: **−1.63 % (1.08 V, 125 °C) to +0.51 % (1.32 V,
  25 °C)**, inside ±2.5 % at all 24 points. Four points are outside ±1.2 %, all
  at 1.08 V (−40, 85, 105 and 125 °C). The screen gave −1.24 % at that point of
  this corner, against its own 1.20 V / 25 °C; the real bank is about 0.4
  points lower, and why was not investigated. Nine intervals are `too_wide`,
  the widest 190 ppm.
- **ss/wcs/typ**, code 46: **−1.57 % (1.08 V, 125 °C) to +0.54 % (1.32 V,
  25 °C)**, inside ±2.5 % at all 24 points and outside ±1.2 % at the same four
  points. Ten intervals are `too_wide`, the widest 139 ppm.
- **tt/typ/typ**: codes 83 and 84 are 17.7 to 21.8 kHz and 20.6 to 24.7 kHz
  from 16 MHz at 1.20 V / 25 °C, which overlap, so both were held. **−0.86 % to
  +0.47 % at code 83 and −1.12 % to +0.20 % at code 84** (low at 1.08 V /
  125 °C, high at 1.32 V / 0 °C). Either code is inside ±1.2 % at all 24
  points. All 48 points are `converged`.
- **Calibration windows** (47 units at 1.20 V / 25 °C): codes 24 to 40 at
  ss/wcs/wcs, 42 to 56 at ss/wcs/typ, 76 to 90 at tt/typ/typ. 25 of the 47
  intervals converged and 22 were `too_wide`.
- At every one of the four corners the largest error is at 1.08 V / 125 °C:
  high at fs/bcs/bcs, low at the other three.

The calibration is a window around an estimate, so "unique" means unique among
the codes of the window, with 16 MHz bracketed inside it and the winner not at
its edge.

## Convergence rule, uncertainty and supported range

- **Rule.** A run is rising or falling when its plate average changes by more
  than 20 µV between the two windows. An interval requires both directions.
  The span of the last rising and last falling run is widened by 100 ppm at
  each end. It is `converged` when the raw span is at most 100 ppm.
- **Settled release.** The 95 % drift interval from five averages and the
  net movement allowing every constant edge offset up to VDD in magnitude
  must both lie inside ±64 µV over 8 µs. The fit assumes a straight drift.
- **Code selection.** Each measurement needs both swing thresholds within
  every cycle of each relevant final window. Release ordering also requires
  settlement with no resolved drift, a bound on the remaining voltage change
  and an independent sensitivity limit. Neither pair has a release or hold
  order here.
- **Measured against a settled release.** With the new windows, five points
  at 25 °C have both a bracket and a settled release. The raw intervals were
  57 to 86 ppm wide and contained every end window. This covers fs/bcs/bcs
  at 1.08 and 1.20 V and ff/wcs/typ at 1.20 V. At fs/bcs/bcs, 125 °C the
  releases settled but the retimed bisections supplied no intervals.
- **Release coverage excludes** −40 °C and the ss and sf points at every
  temperature tried. The releases ran for 30 µs at 125 °C and 240 µs at 25
  and −40 °C. The holds are the only check at those points.
- **Measured by holding the edges, new windows (ten points):** both edges close
  at every point, from −40 to 125 °C, at ss/bcs/wcs, sf/typ/typ, fs/bcs/bcs
  and ff/wcs/typ. The held runs cross by at most 3.8 ppm in the mean of their
  end windows and 16.5 ppm in any one window, and leave the raw interval by at
  most 5.4 ppm in any one window. This is the only
  check at −40 °C, and it is a consistency check of the one-slow-state model,
  not an independent frequency: no transient here reached the steady state at
  a cold or slow point without starting from the bisected plate voltage.
- **Allowance.** 100 ppm covered every comparison made with the new windows,
  single windows included.
  It did not cover the old windows at −40 °C (189 to 236 ppm).
- **Not covered at all:** the other 41 corners, codes outside the previous
  record's windows, the baseline core of `dcbc37c`, −15 to 0 °C and 55 to
  105 °C, local mismatch, and any extracted netlist.

## Fleet

The first submission of the three `bank/grid-*` requests (2027-01-01 12:24 to
12:27 UTC, eight jobs, 92 units) returned no unit: every unit ended
`batch_launch_unknown`, "launch timed out after 900.0s". Those reports are in
the archive as `report-launch-failed.json`. The requests were submitted again
at 12:50 UTC with `batch.launch_timeout_s` 2400. All 92 units then returned, in eight jobs.
Six of those jobs were first refused for the fleet's shared vCPU budget
(`batch_no_capacity`) and launched later; the last returned at 13:54 UTC. The
other requests (`qualify`, `bank/cal`, `bank/known`, `qualify-retimed`: 129
units) returned in full on their first submission.

## Replay

```sh
R=sim/held-code/records/20270101-123000-qualify
T=$(mktemp -d)
tar -xJf $R/evidence.tar.xz -C $T
python3 sim/held-code/qualify.py report $T/qualify $T/o
python3 sim/held-code/qualify.py report $T/qualify-retimed $T/o-retimed
python3 $R/bank.py report $T/bank $T/qualify $T/o
python3 $R/tables.py
```

The two qualification commands write `summary.json`, `bisections.csv`, `long-runs.csv`
and `last-window-cycles.csv`. The committed `*-retimed.*` files come from the
second. Collection checks both ends of held intervals, repeated edges,
rounded window times, finite start voltages and deck replay. All 233 units
have the worker stamp of the pinned PDK 0.3.0. Their deck titles and all
ngspice `Circuit:` lines match the requested corner, code, voltage and
temperature. The cycle CSVs retain the reported extrema, their times and
the result of the in-cycle swing check.

Replaying the original archive with the swing and sensitivity checks
withdraws the earlier release and hold orders. Requiring both signs of
drift also withdraws the two retimed hot intervals. The seven settled
releases, measured frequencies and original-window bank results are unchanged.
`sim/tests/test_qualify_record.py` replays all three and compares
every committed table byte for byte, and checks that the tables quoted above
are the ones `tables.py` produces. [`pack.py`](pack.py) wrote the archive.

The archive holds each request, its decks, the KLT report and every returned
unit's deck copy, `unit.json`, `stdout.bin` and `stderr.bin`. The decks of
`qualify`, `bank/cal`, `bank/known` and `bank/grid-*` were written before the
windows moved, so `qualify.py decks` and `bank.py` at this revision write
different decks from the ones archived; the collector reads the archived ones.
The decks of `qualify-retimed` are the ones this revision writes, which the
test also checks.

### Plate excursion probe

One additional local ngspice 47 transient checked the scale of the correction.
It uses the same schematic, bank, loads and solver settings as the archive at
ff/wcs/typ code 53, 1.20 V, 25 °C, with the plate set to the retimed upper
start (−0.3375 V). The models were compiled from IHP-Open-PDK v0.3.0 with
OpenVAF-Reloaded `osdi_0.4-153-g2e066436`. This short probe measures ripple
only and supplies no frequency or settlement decision.

With the archive unpacked as above and `PDK_ROOT` set to the parent of
`ihp-sg13g2`, run

```sh
sed -e '/^tran 0.1n/,$d' -e 's/^\.ic v(vc)=0$/& v(boff)=-0.3375/' \
    -e '/^\.save /s/$/ v(vc)/' -e "s|\$PDK_ROOT|$PDK_ROOT|g" \
    "$T/qualify-retimed/rel-ff-wcs-typ-053-1.20-+025.spice" > "$T/plate.spice"
cat >> "$T/plate.spice" <<'SPICE'
tran 0.1n 9.5u 0 0.1n
meas tran a WHEN v(out)=0.6 RISE=1 TD=6u
meas tran b WHEN v(out)=0.6 RISE=17 TD=6u
meas tran plate_a FIND v(boff) WHEN v(out)=0.6 RISE=1 TD=6u
meas tran plate_b FIND v(boff) WHEN v(out)=0.6 RISE=17 TD=6u
meas tran plate_avg AVG v(boff) FROM=$&a TO=$&b
meas tran plate_low MIN v(boff) FROM=$&a TO=$&b
meas tran plate_high MAX v(boff) FROM=$&a TO=$&b
meas tran bus_low MIN v(vc) FROM=$&a TO=$&b
meas tran bus_high MAX v(vc) FROM=$&a TO=$&b
quit
.endc
.end
SPICE
ngspice -b "$T/plate.spice"
```

Over those 16 cycles the timing bus ranged from 0.259559 to 0.935286 V and
the plate from −0.093824 to 0.464485 V. The plate averaged 0.183045 V.
At the two crossings it read −0.093425 and −0.093587 V, giving offsets
of −0.276470 and −0.276632 V.

## Open

- **No independent transient reaches a cold or slow steady state.** A release
  run would need milliseconds there: after 240 µs at −40 °C the plate was
  still 0.37 to 0.39 V from where the bisection puts it and moving 105 to
  210 µV/µs (drift fitted with the edge rounding removed). A millisecond is one
  to two hours of one core. `qualify.py` generates nothing longer: beyond 1 ms the edges passed to the plate averages are cut to steps of
  10 ns, and the possible correction is millivolts against the 64 µV limit. A
  longer release needs averages that do not pass times through `$&`. Until one is run,
  or the steady state is found some other way, −40 °C and the ss and sf
  corners rest on the hold check.
- What the faster transient in the 1 µs window is was not probed, and that
  3.5 µs is late enough is shown at four corners, not 45.
- Every steady-state frequency recorded with the 1 and 3.5 µs windows (the
  pilot, the two earlier real-bank checks and the grids of this record) can be
  about 0.02 % low at −40 °C. None was run again.
- At fs/bcs/bcs, 1.20 V, 25 °C, codes 155 and 156 differ in frequency by
  33.924 kHz (2,120 ppm of 16 MHz). Their distances to target differ by
  1.472 kHz (92 ppm), so the 100 ppm allowance each way leaves both in
  `select`. With the new windows all end windows of the five comparable
  settled releases are inside the raw intervals. Held runs at the ten
  bracketed points cross by up to 16.5 ppm in a single window. The allowance
  is unchanged.
- The cause of the crossings in single windows, and the effect of the `vmax`
  warnings at six bank points, are not known.
- The real-bank grids are four corners with codes from windows, measured with
  the old windows. ss/wcs is 0.4 points lower than its screen at 1.08 V /
  125 °C and that difference is unexplained.
- The full campaign on both cores (256 codes at 45 corners, 1,080 held points
  per core) and the baseline core of `dcbc37c` are not run.
