# Held-code frequency campaign (#48)

A C5 grade requires an independently calibrated trim code for each of the 45
MOS × resistor × capacitor corners. Each code stays fixed over three supplies
(1.08, 1.20, 1.32 V) and eight temperatures (−40 through 125 °C). Both cores
use the schematic bank of record 0010, a 20 fF output load, 50 fF on the
timing bus and 0.27 fF per bottom plate.

**The schematic passes ±2.5 % and fails the ±1.2 % stretch.** With one proven
code per corner, all 1,080 points of the present core lie between −2.16 %
(ff/wcs/wcs code 35) and +1.50 % (fs/bcs/bcs code 156), both at 1.08 V and
125 °C, or −2.27 % to +1.62 % with uncertainty. Schematic, code held from
1.20 V / 25 °C, 1.08 to 1.32 V, −40 to 125 °C, 45 joint corners, no mismatch,
error against 16 MHz. The [latest record](records/20270102-150000-verdict/record.md)
also covers the baseline core. Its 1,080 points span −7.53 % (ff/wcs/typ
code 86, 1.08 V, −40 °C) to +33.88 % (ff/wcs/bcs code 112, 1.32 V, 125 °C).
It fails both bounds at all 45 corners. The formal C5 grade is the extracted
one, issue #50.

The [record before it](records/20270102-093500-campaign/record.md) holds the
calibration at 42 corners and the grid that this verdict uses.

The [balance record](records/20270102-070000-balance/record.md) introduced
the charge-balance measurement, with six-code windows at 1.20 V / 25 °C
(−2.16 % to +1.71 % over 1,464 fleet points) and a local check of the 24
points the fleet had not returned.

**An older five-corner pilot ([record](records/20261231-210000-52577ec/record.md), −3.10 / +2.98 %) predates the present core.** The core has changed twice
since (decision record 0011). It first gained supply compensation, with a
[screen and partial real-bank check](records/20270101-035000-supcomp/record.md).
It now has a two-stage low comparator and a peaking bias instead, with a
[45-corner screen and partial real-bank check](records/20270101-090000-lowcmp2/record.md).
Neither check is a grade. The
[qualification record](records/20270101-123000-qualify/record.md) then checks
the steady-state measurement on that core against transients that do not use
it, repairs its windows, and adds real-bank held-code grids at four corners
(−1.63 % at ss/wcs/wcs to +1.72 % at fs/bcs/bcs, both at 1.08 V / 125 °C;
schematic, code held over 24 points, error against 16 MHz, provisional). It
is not a grade either. In the replay commands below, `design/rcosc_core.spice`
is the present core. To regenerate older decks, check out `1eb8a28` for the
supply-compensated core and `9fb587c` for the pilot's revised core.

**Every earlier frequency in `records/` is from an unsettled transient.** Those
records started each run from the `.ic v(vc)=0` release and read a window 1 to
128 µs later. The floating bottom plates of the switched-off trim units take
far longer than that to reach equilibrium, so their codes and errors must not
be quoted as steady state. Replay them from a checkout of `5a40780` or earlier
(the revision each record names): their scripts use the removed `settling.py`.

Older records: [partial campaign](records/20261231-194000-d8bbecd/record.md),
[settling spot checks](records/20261231-162700-7b4f751/record.md), the
[merged-bank screen](records/20261231-160500-d96dd31/record.md) and the
[first screen and attribution](records/20261231-152500-da16911/record.md).

## Charge-balance measurement (`balance.py`, current method)

A switched-off trim unit leaves its bottom plate floating, and the frequency
follows that plate by tens of ppm per millivolt. In steady state the off switch
passes no net charge per cycle. `balance.py` uses that condition directly:

1. `leak`: the static I(V) curve of the off switch for each MOS corner and
   temperature, `abstol=1e-18`. 40 decks.
2. Each point is one transient of about 3 µs, started near the expected plate
   voltage. It gives 20 cycles from 1.5 µs, every crossing and extremum, the
   plate average, and for the first and last code of a unit one cycle of the
   plate waveform and a second start 30 mV above the first.
3. The collector finds the mean voltage at which the curve, averaged over that
   waveform, is zero. It moves the frequency there with the slope measured
   between the two starts.

The interval includes the measured sample step at both end crossings, 5 mV
of plate voltage, 20 % of the correction, the uncertainty of the slope and
a solver allowance. The slope uses the sum of the two starts' timing
allowances. If their mean plates coincide, their frequencies must agree
within that sum and the full slope range applies. Every start must pass the
swing check. Grid collection always keeps all 20 pairs of extrema and their
times. Use `collect --extrema` to retain them for calibration blocks too.

**Why not wait or bisect.** The bisection below reads the direction of the
plate's drift in the oscillator's transient. That transient runs with
`abstol=1e-12`, and below about 25 °C the plate's leakage is smaller than that
(7e-14 S at ss, −40 °C). The drift it sees there is solver error.

```sh
set -eu
B=sim/held-code/balance.py
W=sim/held-code/_build/balance
simulate() {
    klt sim "$1/request.json" --backend batch --wait-for-capacity 600 \
        --max-units-per-job "$2" --max-concurrent-jobs 15 -o "$1/out" --report-out "$1/report.json"
}
python3 $B leak $W/leak; simulate $W/leak 40
campaign() {  # directory, core netlist, comparator window about mid-supply over VDD
    python3 $B calibrate "$2" $W/leak "$1/cal" --swing "$3"; simulate "$1/cal" 48
    python3 $B collect "$1/cal" "$1/cal.jsonl.xz"
    python3 $B select "$2" $W/leak "$1/cal.jsonl.xz" "$1/codes.json" --swing "$3"
    python3 $B grid "$2" "$1/codes.json" $W/leak "$1/grid" --swing "$3"; simulate "$1/grid" 216
    python3 $B collect "$1/grid" "$1/grid.jsonl.xz"
    python3 $B grade "$2" $W/leak "$1/grid.jsonl.xz" "$1/codes.json" "$1/grade.json" --swing "$3"
}
git show dcbc37ce78befe3746c560c284a1c0763d251b66:design/rcosc_core.spice > $W/baseline.spice
campaign $W/revised design/rcosc_core.spice 0.25
campaign $W/baseline $W/baseline.spice 0.17
```

`--swing` only sets where the transients start. Where the calibration leaves
two codes possible, `grid` holds both, and `ties` writes repeats with
tighter tolerances that `select --ties` uses to order them.

`select` and `grade` regenerate the decks and check their digests. `codes.json`
binds the selection to the core, leakage curves, solver settings and window.
It retains the frequencies, intervals and swing checks for all 11,520
calibration points and any tight repeats. Regenerate older files with
`select`. Each later stage recomputes the nearest and possible codes.
Tight repeats narrow the original intervals by intersection. The grid
measurement at 1.20 V / 25 °C must overlap the resulting calibration
interval. A disjoint repeat stops selection or grading.

**Ordering the last codes (`order.py`).** Where two codes stay possible, `fine`
measures each with tighter tolerances and again at a third tolerance level.
The second start uses an offset from the first transient. Its measured plate
still lies 2.27 to 18.36 mV above equilibrium on the present core's first pass.
`fine --after` retargets open corners using the first pass's equilibrium.
Every repeat must overlap the earlier interval. Selection uses their intersection.

Both methods use `balance.corrected`. The fine measurement charges the crossing
error, a 5 ppm solver allowance (the third level changes frequency by at most
3.32 ppm), 1 mV of plate error, a share of the remaining correction at the
highest allowed slope, and half the slope range times the remaining distance.
The share defaults to **20 %**. Only the verdict record's fine calibration of
the present core at ff and fs uses **7 %**. There, uncorrected final windows
from both sides differ from the corrected estimates by at most 5.57 % and
3.58 % of the correction respectively. Replay checks both ends at both
tolerances before accepting that allowance. The grid and baseline retain 20 %.
`checks` generates the two-sided runs of the oscillator and single trim units,
and the physical releases that check the plate allowance.

The short setup and long transient each measure the largest time step across
a rising half-supply crossing. A two-sided interval uses only `long_coarse`
from the run that produced the final 20 cycles. The collector rejects a
setup-only log. The original fleet windows still check the correction share.
The [verdict record](records/20270102-150000-verdict/record.md#replay) gives
the command to regenerate its two eight-deck second passes, the local baseline
repeats and the two-sided timing measurements. Running `fine --after` with the
default 20 % on both cores generates a larger set.

```sh
O=sim/held-code/order.py
python3 $O fine design/rcosc_core.spice codes.json $W/leak $W/fine --swing 0.25; simulate $W/fine 34
python3 $O collect $W/fine fine.jsonl.xz
python3 $O checks design/rcosc_core.spice grid.jsonl.xz $W/leak $W/checks --swing 0.25; simulate $W/checks 12
```

The fleet stops a job after one hour, so a release is limited to about 250 µs.
`checks/nominal` takes 90 minutes and runs locally as one deck, as do the two in
`checks/cold-ss`. Four additional local runs at ff/bcs/typ and fs/bcs/typ
check the selected codes with the full 20 % allowance. Local measurements also
refine calibration at ff/typ/bcs and the eight open baseline pairs. Both
1,080-point grades use the original fleet grids.

**Range.** The method is checked against runs that settle at 25 °C and, for
ff, fs, sf and ss, at one or more temperatures from 85 to 125 °C. At −40 °C it is
checked from both sides of equilibrium: single units settle at ff, close in at tt,
fs and sf, and at ss only move in the right direction. No run reaches equilibrium
from the release at −40 °C.

A corner fails only if all its possible codes fail. A campaign pass requires
one interior code at each of the 45 corners with all 24 intervals inside the
inclusive limit (±400,000 Hz for the target, ±192,000 Hz for the stretch).

## Bisection (`steady.py`, superseded)

The measurement assumes one slow state, the floating bottom-plate voltage
(`boff` in the reduced bank). `steady.py` tries two initial voltages
with `.ic v(vc)=0 v(boff)={x0}`. If they show opposite drift, the deck
bisects `x0` using `alterparam` and `reset`. Each 9.5 µs transient (maximum
step 0.1 ns) measures the average of `boff` over 16 cycles from 3.5 µs
and again from 6 µs. It also measures 20 cycles from 6 µs and records
each cycle's extrema.

The late window has room for 21 rises even at 6 MHz, below the slowest
endpoint of 9.20 MHz in the [same-bank screen](../trim-bank/records/20261231-143026-ce60f8e/record.md).

A falling average means the node started above equilibrium, a rising one below.
Frequency rises with the node voltage, so the steady-state frequency lies
between the two under that model. Both ends are widened by 100 ppm.
The deck treats a change below 20 µV as unresolved and continues on both sides
of that initial voltage.

**When a drift counts.** ngspice's AVG integrates whole time steps, from the last
sample before its start to the first after its end. The plate is far from its
mean at those edges, so the difference of two averages can be wrong by more
than 20 µV and even have the wrong sign. The collector bounds that error by
VDD times the absolute difference of the printed slips plus the effect of
one unseen step at the start of the average (at most 0.1 ns),
107 to 160 µV in the archived runs. A run gives an edge only if its drift exceeds
20 µV plus the bound. Otherwise the interval falls back to the last runs that do,
so it can be wider than the one the deck stopped at. Tables of records before
20270101-123000-qualify replay with `recorded=True`, without this bound.

**Two starts that meet.** The deck tries the upper start even if the lower
start's drift is too small to classify. If the lower start falls, the deck
repeats that start and the point is `unbracketed`. The two outer starts are
0.8 V apart. They can end within 20 µV of one another while both are still
approaching equilibrium from the same side. Without a resolved rise and fall,
the collector records this agreement as `starts_met` when the lower start
does not fall and the upper start does not rise beyond the drift floor.
The qualification report keeps the individual frequencies in `start_readings`
and any release measurements. Selection and grading have no interval to use.

| Status | Meaning |
|---|---|
| `converged` | raw interval width at most 100 ppm |
| `too_wide` | bounded, but wider than 100 ppm (slow cold corners) |
| `starts_met` | close final averages without a demonstrated bracket, no interval |
| `unbracketed` | no bracket and no agreement of the two outer starts |
| `insufficient_cycles` | 1–20 rises in the late window; no frequency |
| `no_oscillation` | no rises in the late window; no frequency |
| `mistimed_windows` | a plate average was not taken at its intended time; no frequency |

`meas` waits for the first rise after a window's start, however late it comes.
If the oscillation begins late, both averages can read the same cycles and the
plate then appears not to move. Collection therefore reads the crossing times:
a window must open within 1.25 cycles of its start and its average must span
16 ± 0.25 cycles.

ngspice also rounds the crossing times passed to MIN and MAX. Collection
checks the reported time of each extremum against the full-precision
rise-to-rise interval. Every cycle in both bounding runs needs a minimum
at or below 10 % of supply and a maximum at or above 90 %, both strictly
inside that cycle. An out-of-cycle result leaves `swing` false. The frequency
is still reported, but selection and grading require verified swing. Collect
older rows again from the original transcripts to supply the timestamps.

Collection recomputes the interval from the retained runs and rejects a row
that disagrees with it. It checks every pair more than 1 mV apart for a
frequency reversal exceeding 100 ppm. Every rising run and every falling run
must also bracket a common equilibrium, even at smaller voltage separations;
node averages closer than 20 µV are not ordered, because two runs that have
both settled differ by microvolts either way.
All codes use the floating-node measurement. At code 255 the 511-unit bank
still has 256 switched-off units.

ngspice keeps seven digits of a `meas` result in the vector it creates.
Collection requires one finite measurement for each plate average, period
and extremum. Each vector must agree with its measurement within 0.51 ppm.
Replay uses the same seven digits as the deck.

Collection also repeats the deck's decisions from the retained runs and refuses
a unit whose start voltages or stop differ, or whose start voltage is not a
finite number. The decks name their models through
`$PDK_ROOT`, which the deck hash does not cover, so each unit must carry the
worker's stamp of the PDK release pinned in [`toolchain.json`](../toolchain.json).
A unit without a stamp (a local run) is refused as well. The submitted deck
title and every ngspice `Circuit:` line must identify the requested corner,
code, supply and temperature. A missing or conflicting title fails that unit.
The title also carries a digest of everything below it, so a transcript of
another core at the same point is refused. Decks written before the digest are
checked by the node names in each operating point instead, which does not tell
apart circuits that differ only in device sizes.

A unit reused with its own deck passes all of that, so `qualify.py` and the
qualification record's `bank.py` also check the submitted deck. Everything
before its control block must be the generated bench and bank of its point
around the campaign's core: the one given to `qualify.py report --core`
(default: the committed core), or the hash pinned in `bank.py`. Its hash must
also be the one in the fleet report kept beside the request, if a report names
that unit. A deck that fails either check, or cannot be read, excludes only its
own unit.

The control block can change the supply, a device or the crossing level after
the bench is read. Every collector therefore requires it to match, to the byte,
one that `steady.py` or `qualify.py` generates for the supply of the point. `steady.REVISIONS`
lists the five versions whose units have been collected. When `control()` or its
constants change, add the version they replace, or its units are refused. Each
analysis in the transcript must also report the temperature of the point, and
its operating point the supply.

The error bounds assume a largest time step of 0.1 ns. Collection refuses a unit
if any transient in its deck has another step, whatever its hash.

**What has been checked.** The
[qualification record](records/20270101-123000-qualify/record.md) compares the
estimate with transients that do not use it, at twelve points of four corners
on the present core.

- **None of the twelve releases demonstrates settlement.** In seven runs
  at fs/bcs/bcs and ff/wcs/typ the unseen start of the plate average alone
  allows more error than the 64 µV limit. Their five-window means are within
  3.2 ppm of the original raw intervals and every single end window is within
  4.3 ppm. The other five runs at ss/bcs/wcs and sf/typ/typ show movement
  beyond the limit. Runs lasted 30 µs at 125 °C and 240 µs at 25 and −40 °C.
- Holding the two bracket edges found the earlier windows (1 and 3.5 µs) wrong
  at five of twelve points: the window at 1 µs read the node 46 to 175 µV high
  and a run below equilibrium was read as falling. At ff/wcs/typ, codes 52 and
  53, its later rise shows only between the ends of the hold. At sf/typ/typ, 1.32 V,
  −40 °C the upper hold read 78 ppm higher at the end. **Intervals in records
  made with those windows can be low at −40 °C.**
- With the present windows, eight of the ten points that have bracket edges
  close from both sides when the edges are held for 20 to 80 µs. At sf/typ/typ,
  125 and −40 °C the plates move too little to show a direction. The held runs
  cross by at most 3.8 ppm in the mean of their end windows, and by up to
  16.5 ppm in a single window. Five of the seven inconclusive releases have
  a bracket and all their end windows lie inside the raw intervals. The two
  releases at fs/bcs/bcs code 155, 125 °C, 1.08 and 1.32 V have
  `starts_met` bisections. At −40 °C and at the ss corner this hold is the only
  check, and it tests the one-slow-state model for consistency; it is not an
  independent frequency. Nothing confirms the brackets at sf/typ/typ.
- At fs/bcs/bcs, 1.20 V and 25 °C, the release frequencies of codes 155 and
  156 differ by 33.924 kHz (2,120 ppm of 16 MHz). Their **absolute distances
  to 16 MHz** differ by only 1.472 kHz (92 ppm). With a 100 ppm allowance on
  each side, `select` keeps both codes.

## Selection and grading

Calibration selects the code nearest 16 MHz over all 256 codes per corner at
1.20 V and 25 °C. `select` accepts a winner only when its worst-case distance
to the target beats every rival's best case, applying the lower-code rule
at equality. Selection requires 11,520 usable provisional intervals and an
interior winner at each corner. Grid screening requires the 45-code map and
exactly 1,080 matching unique rows. An interval wholly outside a bound counts
as a provisional miss. Straddling the bound, insufficient cycles, silence,
an unbracketed equilibrium and unverified swing are reported separately.
The status `swing_below_10_90` covers both a missed threshold and an
extremum outside its cycle.
Both bounds in `grade` have status `provisional` and `pass: false` even with
complete coverage and zero misses. Certifying a pass requires validation of
the measurement at limiting points.

A point took 2 to 13 transients of 9.5 µs in the qualification record, each
about a minute of one core, so plan the 12,600 decks per core accordingly.

## Qualify the measurement

`qualify.py` builds three kinds of unit from a record's `points.json`: a long
transient from the release with only `v(vc)=0` set, the bisection deck followed
by long transients from its two final bracket edges, and the plain bisection.
Its report compares each estimate with the runs that did not use it, replays
the deck's start voltages and stop from what the collector read, and lists
units the fleet did not return. Decks of two revisions can read at different
times, so each point is compared at the time its own bisection deck used. A release or hold with a missing or mistimed
window fails as a unit. Plan 18.5 to 1,000 µs for each release and hold.
The shortest run includes the 6 µs reading and five end windows 2 µs apart,
starting at 8 µs. Beyond 1 ms the edges passed to the plate averages would
be cut to steps of 10 ns, which allows a correction of millivolts against
the 64 µV limit for settlement.

```sh
R=sim/held-code/records/20270101-123000-qualify
W=sim/held-code/_build/qualify
python3 sim/held-code/qualify.py decks $R/points.json $W
klt sim $W/request.json --backend batch --wait-for-capacity 600 \
    --max-units-per-job 12 --max-concurrent-jobs 3 -o $W/out --report-out $W/report.json
python3 sim/held-code/qualify.py report $W /tmp/qualified
```

A release run counts as settled only if the plate moves less than 64 µV over
the last five windows (8 µV/µs over 8 µs). ngspice rounds window edges to six
digits, in 1 ns steps beyond 100 µs. That can move an average by 300 µV.
The report fits drift and the effect of rounding together. It rejects a fit
that needs an edge offset larger than the supply. AVG can start up to one
step before its printed start. The resulting error can mimic a straight
drift. The report bounds that bias in addition to the 95 % fit uncertainty.
It also includes the unseen step in the independent bound on net movement.
Both intervals must fit inside ±64 µV. The
[record](records/20270101-123000-qualify/record.md#what-ran) gives the model,
its limits and a direct plate measurement. The summary counts every measured
release, including one without a bisection. `with_interval` counts the
available frequency comparisons. Unresolved (`settled: null`) and moving runs
contribute no settlement statistics or calibration order.

A plate can move little over 8 µs and still have further to go. Release
ordering requires settlement with no resolved drift, a bound on the remaining
voltage change and an independent upper limit on frequency sensitivity over
that range. Ratios from earlier windows cannot establish that limit. The
physical runs lack this characterization, so the report leaves
`equilibrium_hz`, `residual_hz` and the release order at `null`. In synthetic
tests with a known `max_hz_per_v`, the voltage bound assumes the plate's rate
relative to its distance from equilibrium never falls on the way in.

The cycle CSV reports the extrema verbatim, their `min_at_s` and `max_at_s`
times, and whether they verify swing in that cycle. A release or hold needs
verified swing in every cycle of its final window to order codes. The
[qualification record](records/20270101-123000-qualify/record.md) retains
the frequency comparisons but has gaps in swing evidence for both pairs.
Neither the releases nor the holds select a code.

Held runs are accepted only as a repeat of their own bisection: both must be
present when it has two edges, and each must start at its edge's voltage and
repeat its frequency within 1 ppm. A unit with invalid result metadata or a
failed check is listed under `failed` and none of its data is used. A mismatch
in the bisection starts or stop is also listed under `deck_agreement.disagreeing`
and excludes the unit from the bank grid. A release is reported even if its
bisection is missing. A pair of held edges is consistent
only if both moved inward by more than the error of their averages, neither
turned back, every window from the bisection reading onward
stayed inside the widened interval, and one equilibrium frequency and one plate
voltage fit all of those windows. Turning back is tested between every two of those windows: a fall
of the lower plate or a rise of the upper one beyond its averaging error plus
20 µV, or the same in frequency beyond the timing allowance. `below_reversal`
and `above_reversal` give the clearest case. The lower run cannot read above the equilibrium, nor the upper
run below it, so the largest lower bound from below (`common_low_hz`) must not
exceed the smallest upper bound from above (`common_high_hz`). Both bounds
include the timing allowance below. Likewise for the plate: each run can move the
right way and still pass the other. Every average is allowed its largest error at
VDD, separately for the two runs, and the highest lower bound from below
(`common_low_node`) may exceed the lowest upper bound from above
(`common_high_node`) by at most 20 µV. Both codes need consistent holds with
verified swing and end-window means that did not cross to establish an order.
For ordering, each crossing can lie anywhere within its sample step. A
20-cycle duration *T* therefore gives a frequency range from 20 / (*T* + 0.2 ns)
to 20 / (*T* − 0.2 ns). The report uses the lowest such endpoint from the
lower hold and the highest from the upper hold across the five end windows.
It applies the same timing allowance to releases before adding residual
motion. This allows a common timing error even when every repeat agrees.
The bisection's separate 100 ppm allowance remains provisional.

## Run both cores

From the repository root, set `PDK_ROOT` to the parent of the IHP 0.3.0
`ihp-sg13g2` installation with its compiled OSDI models. Use a batch runner
with a configured KLT provisioner and fleet credentials.

```sh
set -eu
W=sim/held-code/_build/settled
H=sim/held-code/held_code.py
mkdir -p "$W"
git show dcbc37ce78befe3746c560c284a1c0763d251b66:design/rcosc_core.spice > "$W/baseline.spice"

simulate() {
    klt sim "$1/request.json" --backend batch --wait-for-capacity 600 \
        --max-units-per-job 16 --max-concurrent-jobs 4 \
        -o "$1/out" --report-out "$1/report.json"
}
campaign() {
    d="$1"
    net="$2"
    python3 "$H" calibrate "$net" "$d/calibrate"
    simulate "$d/calibrate"
    python3 "$H" collect "$d/calibrate" "$d/calibrate.csv"
    python3 "$H" select "$d/calibrate.csv" "$d/codes.json"
    python3 "$H" grid "$net" "$d/codes.json" "$d/grid"
    simulate "$d/grid"
    python3 "$H" collect "$d/grid" "$d/grid.csv"
    python3 "$H" grade "$d/grid.csv" "$d/codes.json" "$d/grades.json"
}
campaign "$W/revised" design/rcosc_core.spice
campaign "$W/baseline" "$W/baseline.spice"
```

The campaign has to run on the batch fleet. `collect` refuses units without a
worker's PDK stamp, and local runs (`--backend local` or `local-parallel`) have
none, so they serve only to debug a deck. Preserve each stage's request,
submitted decks, KLT report and `out/` directory, including each worker's deck
copy, `unit.json`, `stdout.bin` and `stderr.bin`. Replay with `collect`,
`select` and `grade`.
Collection checks both report and unit completion, deck identity and
diagnostics in both streams.
