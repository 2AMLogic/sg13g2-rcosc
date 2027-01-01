# Held-code frequency campaign (#48)

A C5 grade requires an independently calibrated trim code for each of the 45
MOS × resistor × capacitor corners. Each code stays fixed over three supplies
(1.08, 1.20, 1.32 V) and eight temperatures (−40 through 125 °C). Both cores
use the schematic bank of record 0010, a 20 fF output load, 50 fF on the
timing bus and 0.27 fF per bottom plate.

**C5 grade pending.** A
[five-corner steady-state pilot](records/20261231-210000-52577ec/record.md)
estimates revised-core extrema of −3.10 / +2.98 %, outside ±2.5 %. The cold
extremum is conditional on holding code 48 at `ss/wcs/typ`, where the pilot
cannot distinguish codes 48 and 49. The full 45-corner, 256-code campaign
and independent validation at limiting points remain open.

**The pilot above predates the present core.** The core has changed twice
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

## Steady-state measurement

The measurement assumes one slow state, the floating bottom-plate voltage
(`boff` in the reduced bank). `steady.py` starts it on both sides of its
equilibrium with `.ic v(vc)=0 v(boff)={x0}` and bisects `x0` inside one deck
using `alterparam` and `reset`. Each 9.5 µs transient (maximum step 0.1 ns) gives:

- the average of `boff` over 16 cycles, from 3.5 µs and from 6 µs;
- 20 cycles from 6 µs, with each cycle's extrema.

The late window has room for 21 rises even at 6 MHz, below the slowest
endpoint of 9.20 MHz in the [same-bank screen](../trim-bank/records/20261231-143026-ce60f8e/record.md).

A falling average means the node started above equilibrium, a rising one below.
Frequency rises with the node voltage, so the steady-state frequency lies
between the two under that model. Both ends are widened by 100 ppm.
A change below 20 µV leaves the interval unchanged and the search continues
on both sides of that initial voltage.

**Two starts that meet.** Hot, at fast corners, the node reaches its
equilibrium before the first averaging window, so a run can show less than
20 µV of drift and cannot be classified by it. The deck therefore makes a
second run, from the upper start, unless the first one fell. (A falling lower
start puts the equilibrium below the range searched: the deck repeats that
start and the point is `unbracketed`.) If the two runs, which start
0.8 V apart, end with node averages within 20 µV of each other, the lower
start is not still falling and the upper one not still rising, both have
arrived and the interval is the span of their two frequencies. A lower
frequency from the upper start by more than 100 ppm is refused, as it is for a
rising and a falling run. Decks
generated before the qualification record stopped after a first run that did
not rise and reported such a point `unbracketed`.

| Status | Meaning |
|---|---|
| `converged` | raw interval width at most 100 ppm |
| `too_wide` | bounded, but wider than 100 ppm (slow cold corners) |
| `unbracketed` | neither a bracket nor two starts that met; no frequency |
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

ngspice keeps seven digits of a `meas` result in the vector it creates. The
deck's decisions and the collector both use those seven digits, so they agree;
the rounding moves a 20-cycle period by at most 0.4 ppm.

Collection also repeats the deck's decisions from the retained runs and refuses
a unit whose start voltages or stop differ, or whose start voltage is not a
finite number. The decks name their models through
`$PDK_ROOT`, which the deck hash does not cover, so each unit must carry the
worker's stamp of the PDK release pinned in [`toolchain.json`](../toolchain.json).
A unit without a stamp (a local run) is refused as well.

**What has been checked.** The
[qualification record](records/20270101-123000-qualify/record.md) compares the
estimate with transients that do not use it, at twelve points of four corners
on the present core.

- Seven transients from the release, with no initial condition on the plates,
  settled within 30 to 240 µs (fs/bcs/bcs at 25 and 125 °C over the supply
  range, ff/wcs/typ at 1.20 V / 25 °C). The mean of each run's five end windows
  is within 3.2 ppm of the raw interval, the worst single one within 4.3 ppm.
  None of the ss or sf releases demonstrated settlement. They ran for 30 µs
  at 125 °C and 240 µs at 25 and −40 °C.
- Holding the two bracket edges found the earlier windows (1 and 3.5 µs) wrong
  at four of twelve points: the window at 1 µs read the node 46 to 175 µV high
  and a run just below equilibrium was read as falling. At sf/typ/typ, 1.32 V,
  −40 °C that estimate was 189 to 236 ppm low, outside the allowance.
  **Intervals in records made with those windows can be about 0.02 % low at
  −40 °C.**
- With the present windows, the ten of those points that have bracket edges
  all close from both sides when the edges are held for 20 to 80 µs, from −40
  to 125 °C. The held runs cross by at most 3.8 ppm in the mean of their end
  windows, and by up to 16.5 ppm in a single window; why is not known. The
  seven settled release runs end within 0.1 ppm of the raw interval in the
  mean, 0.4 ppm in any end window. At −40 °C and at the ss
  and sf corners this hold is the only check, and it tests the one-slow-state
  model for consistency; it is not an independent frequency.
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
units the fleet did not return. A release or hold with any window not taken at
its intended time fails as a unit. Runs beyond 1 ms are not generated: the
edges passed to the plate averages would be cut to steps of 10 ns, which allows
a correction of millivolts against the 64 µV limit for settlement.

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
The report fits drift and the effect of this rounding together. It rejects a
fit that needs a plate excursion from the mean larger than the supply. Both
the 95 % drift interval and the net change allowing for **every** constant
edge offset up to one supply in magnitude must fit inside ±64 µV. The
[record](records/20270101-123000-qualify/record.md#what-ran) gives the model,
its limits and a direct plate measurement. Unresolved runs (`settled` is
`null`) and moving runs give only upper bounds.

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
and excludes the unit from the bank grid. A pair of held edges is consistent
only if both moved inward and every window from the bisection reading onward
stayed inside the widened interval. Both codes need consistent holds with
verified swing and end-window means that did not cross to establish an order.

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
