# Held-code frequency campaign (#48)

A C5 grade requires an independently calibrated trim code for each of the 45
MOS × resistor × capacitor corners. Each code stays fixed over three supplies
(1.08, 1.20, 1.32 V) and eight temperatures (−40 through 125 °C). Both cores
use the schematic bank of record 0010, a 20 fF output load, 50 fF on the
timing bus and 0.27 fF per bottom plate.

**Settled campaign status: incomplete, grade pending.** The
[partial settled campaign](records/20261231-194000-d8bbecd/record.md) has 420
of 1,080 grid points; at the tested bracket winners of two corners, errors at
1.08 V miss ±2.5 %. That is neither a 0–255 selection nor a proven steady
state. It also records a slow downward frequency drift, which the settling
test below can accept too early, and a rounding defect in that test, now fixed.
#48 remains open.

Older records: [settling spot checks](records/20261231-162700-7b4f751/record.md)
(replay from a checkout of `d8bbecd`), the
[merged-bank screen](records/20261231-160500-d96dd31/record.md) of rising
crossings 10–30 with local code brackets, and the
[earlier screen and attribution](records/20261231-152500-da16911/record.md) on
the bank before record 0010.

## Measurement and grading

Calibration and grid decks use the same ngspice transient at a maximum step
of 0.1 ns. Each attempt starts from the bench's original `.ic` release.
After delays of D and 2D µs, take the first 21 rising output crossings at
half the actual supply in each window. Divide each window into two ten-cycle
intervals, timed with `TRIG`/`TARG` because ngspice rounds a stored `WHEN`
result to about seven digits. The deck prints the four stored intervals and
`collect` applies the same test to them. Accept the later window when the windows are disjoint and the
longest of the four intervals divided by the shortest is ≤ 1.00002. The
20 ppm tolerance is about 320 Hz at 16 MHz. Comparing separated windows
also tests for drift between two locally steady intervals.

D starts at 4 µs and doubles through 64 µs by default. For a longer campaign,
set the same power-of-two `--max-delay-us` on `calibrate` and `grid`, and set
`--timeout-s` to the worker budget appropriate for that horizon. Each transient runs to 2D + 4 µs.
The worker counts rising transitions before attempting crossing measurements.
At the last attempt, zero late rises, fewer than 21 rises, or excessive period
spread are reported as point failures. An incomplete worker run stops collection.

The qualifying frequency is 20 divided by the time between the first and last
rise in the later window. Every rise-to-rise cycle must reach ≤ 0.1 VDD and
≥ 0.9 VDD. The CSV retains all 21 crossing times, both extremes for each of
the 20 cycles, the comparison crossings, counts, final simulation time and
average current in the graded window. Full worker logs retain earlier attempts.

Select the closest measured frequency to 16 MHz across all 256 codes per
corner at 1.20 V and 25 °C, taking the lower code on a tie. Selection requires
11,520 qualified frequencies and an interior winner at each corner. Grid
grading requires the 45-code map and exactly 1,080 matching unique rows. At
each bound a failed point is counted once, including silence, too few cycles,
drift, insufficient swing or frequency error. Extrema use qualifying points.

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
Collection checks both report and unit completion, deck identity, diagnostics
in both streams, transient duration and finite ordered measurements.

To reproduce the historical screens, run the commands in their records in a
checkout of the recording revision (`7b4f751` for the merged-bank archive).
