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
Neither check is a grade. In the replay commands below, `design/rcosc_core.spice`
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
using `alterparam` and `reset`. Each 7 µs transient (maximum step 0.1 ns) gives:

- the average of `boff` over 16 cycles, from 1 µs and from 3.5 µs;
- 20 cycles from 3.5 µs, with each cycle's extrema.

The late window has room for 21 rises even at 6 MHz, below the slowest
endpoint of 9.20 MHz in the [same-bank screen](../trim-bank/records/20261231-143026-ce60f8e/record.md).

A falling average means the node started above equilibrium, a rising one below.
Frequency rises with the node voltage, so the steady-state frequency lies
between the two under that model. An independent long transient disagreed with
the raw edge by 27 ppm, so both ends are widened by a provisional 100 ppm.
A change below 20 µV leaves the interval unchanged and the search continues
on both sides of that initial voltage.

| Status | Meaning |
|---|---|
| `converged` | raw interval width at most 100 ppm |
| `too_wide` | bounded, but wider than 100 ppm (slow cold corners) |
| `unbracketed` | one side of the equilibrium was never shown; no frequency |
| `insufficient_cycles` | 1–20 rises in the late window; no frequency |
| `no_oscillation` | no rises in the late window; no frequency |

Collection recomputes the interval from the retained runs and rejects a row
that disagrees with it. It checks every pair more than 1 mV apart for a
frequency reversal exceeding 100 ppm. Every rising run and every falling run
must also bracket a common equilibrium, even at smaller voltage separations.
All codes use the floating-node measurement. At code 255 the 511-unit bank
still has 256 switched-off units.

**Limits.** Independent long transients in the record cover two temperatures
of one corner at 1.20 V. Validation at limiting cold and hot points, including
from the physical release, remains open. The schematic uses ideal static trim
drives and switch leakage in the PSP model sets the equilibrium.

## Selection and grading

Calibration selects the code nearest 16 MHz over all 256 codes per corner at
1.20 V and 25 °C. `select` accepts a winner only when its worst-case distance
to the target beats every rival's best case, applying the lower-code rule
at equality. Selection requires 11,520 usable provisional intervals and an
interior winner at each corner. Grid screening requires the 45-code map and
exactly 1,080 matching unique rows. An interval wholly outside a bound counts
as a provisional miss. Straddling the bound, insufficient cycles, silence,
an unbracketed equilibrium and weak swing are reported separately.
Both bounds in `grade` have status `provisional` and `pass: false` even with
complete coverage and zero misses. Certifying a pass requires validation of
the measurement at limiting points.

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
