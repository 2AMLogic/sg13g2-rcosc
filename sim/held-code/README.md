# Held-code frequency campaign (#48)

A C5 grade requires an independently calibrated trim code for each of the 45
MOS × resistor × capacitor corners. Each code stays fixed over three supplies
(1.08, 1.20, 1.32 V) and eight temperatures (−40 through 125 °C). Both cores
use the schematic bank of record 0010, a 20 fF output load, 50 fF on the
timing bus and 0.27 fF per bottom plate.

**C5 status: not met; full campaign not run.** A
[five-corner steady-state pilot](records/20261231-210000-52577ec/record.md)
measures the revised core at −3.10 / +2.98 % (schematic, code held from 25 °C /
1.20 V, 1.08–1.32 V, −40 to 125 °C, five joint MOS / R / C corners), outside
±2.5 %. The 45-corner, 256-code campaign below has not been run with the
steady-state measurement.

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

The one slow state is the voltage of the floating bottom plate (`boff` in the
reduced bank). `steady.py` starts it on both sides of its equilibrium with
`.ic v(vc)=0 v(boff)={x0}` and bisects `x0` inside one deck, using
`alterparam` and `reset`. Each 5 µs transient (maximum step 0.1 ns) gives:

- the average of `boff` over 16 cycles, from 1 µs and from 3.5 µs;
- 20 cycles from 3.5 µs, with each cycle's extrema.

A falling average means the node started above equilibrium, a rising one below.
Frequency rises with the node voltage, so the steady-state frequency lies
between the two, without any transient having to reach equilibrium. Both ends
are then widened by 100 ppm: an independent long transient disagreed with the raw
edge by 27 ppm. A change below 20 µV has no direction:
it does not narrow the interval, and the search continues on both sides of it.

| Status | Meaning |
|---|---|
| `converged` | raw interval width at most 100 ppm |
| `too_wide` | bounded, but wider than 100 ppm (slow cold corners) |
| `unbracketed` | one side of the equilibrium was never shown; no frequency |
| `no_oscillation` | fewer than 21 rises in a run; no frequency |

Collection recomputes the interval from every retained run and rejects a row
that disagrees with it, a frequency that does not rise with node voltage, or an
inverted interval. At code 255 no unit is off; that deck runs once and requires
its two windows to agree.

**Limits.** The method assumes a single slow state. That is checked against
independent long transients at the points listed in the records, not at every
point. It is a schematic with ideal static trim drives; the equilibrium is set
by switch leakage in the PSP model.

## Selection and grading

Calibration selects the code nearest 16 MHz over all 256 codes per corner at
1.20 V and 25 °C, the lower code on a tie. `select` refuses a corner whose
intervals do not decide between codes. Selection requires 11,520 qualified
intervals and an interior winner at each corner. Grid grading requires the
45-code map and exactly 1,080 matching unique rows. A point passes a bound only
if its whole interval is inside it. A point is a measured miss only if its
whole interval is outside; a straddling interval, silence, an unbracketed
equilibrium or weak swing also prevent a pass, under their own reasons.

A converged point typically takes 3 to 10 transients (roughly 1 to 5 minutes
of one core), so plan the 12,600 decks per core accordingly.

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

The same request works with `--backend local-parallel --max-workers N` in place
of the batch flags. Preserve each stage's request, submitted decks, KLT report
and `out/` directory, including each worker's deck copy, `unit.json`,
`stdout.bin` and `stderr.bin`. Replay with `collect`, `select` and `grade`.
Collection checks both report and unit completion, deck identity and
diagnostics in both streams.
