# Trim bank runs (#5)

## Transistor-level core

The [integrated campaign record](records/20261230-131945-5c49ccb/record.md) contains the
45 measured calibration settings, worker evidence and replay commands.

The integrated bench connects the bank top plates to the core's `cap` pin and
sets the length of its existing fixed MIM to 10.5 µm. The width is 25.8 µm.
Each code holds 46 ideal gate drives at ground or the supply. The 20 fF output
load, 50 fF timing-node allowance and 0.27 fF on each of the 511 trim nodes
remain present throughout. The output's rising and falling half-supply
crossings 10, 20 and 30 give two independent 20-period frequency measurements
and a comparison between successive ten-period windows. An initial condition
holds the timing node at zero during the operating-point solve and releases it
at the start of the transient.

`core_campaign.py` checks every capacitor and switch connection and model in
the generated bank before grouping nominal cells. At a held code, cells with
the same gate voltage have identical inputs, parameters and initial conditions.
A zero-volt source senses one cell's timing-terminal current and a controlled
source draws the other copies of that current at the timing pin. This retains
the unit MIM's series resistance, nonlinear switch capacitance, leakage and
trim-node allowance. This reduction reproduces the current at the timing
pin. Total gate-supply current requires the expanded circuit. In the
ideal-switch comparison only the switch changes
to 1 Ω on or 1 GΩ off. The expanded comparisons instantiate the schematic
bank directly. Every mismatch draw also uses all 511 devices and runs both
codes in one ngspice process after a single seeded reset.

From this directory, set `PDK_ROOT` to the directory containing the pinned
`ihp-sg13g2` install and its compiled OSDI files. Use a separate work
directory for each campaign. The commands below use KLT's bounded local
worker pool. The generated requests are portable deck lists with runner-side
PDK paths.

```sh
(
set -eu
W=_build/integrated
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
run_stage() {
    python3 core_campaign.py "$1" "$W"
    D="$W/$1"
    if [ "$1" = topup ] && [ ! -e "$D/request.json" ]; then return; fi
    klt sim "$D/request.json" --backend local-parallel --max-workers 4 \
        -o "$D/out" --report-out "$D/report.json"
    python3 collect_core.py "$1" "$W"
}
for stage in sizing range loads sweep refined expanded cal topup supply mismatch standin_mismatch; do
    run_stage "$stage"
done
python3 grade_core.py "$W" > "$W/grades.json"
)
```

`sizing` measures the 9 µm candidate. `range` repeats both endpoints with
the selected 10.5 µm length. Their measurements identify the extreme corners
and initialize the calibration search by linear interpolation in period.
`cal` measures the five codes around each prediction. `topup` uses the
measured local slope where a bracket still needs a neighbour. Each `supply`
deck uses its corner's measured selection. The CSV files contain the crossing
times, the input deck and log hashes, and the per-code replica readings for
mismatch. The collector checks successful execution and the deck against the
generator for the requested stage. The grader can run on those CSV files
without the simulator. It reports the worst adjacent pair at each solver
setting and exits unsuccessfully if a nominal step misses the target. Use
`klt sim --resume` with the same request and output directory to reuse
verified per-deck completion records after an interruption.

The additional `standin_mismatch` stage applies the same one-reset pairing
to the historical ideal-comparator circuit. For this bench the capacitor
check reads `@c.xcp.c1[capacitance]` on the sampled PDK device after each
transient. On the historical bench the small ramp current varied with
code beyond the pairing tolerance. The frequency measurement uses
the 10th, 20th and 30th rising 0.8 V and falling 0.4 V crossings at its
timing node. It uses the original fixed MIM, comparator delay, driver
and solver shunt capacitance. The two benches have separate measurements
and mismatch grades.

## Span repair (#49)

[Record](records/20261231-143026-ce60f8e/record.md) and [decision record 0010](../../spec/decision-records/0010-trim-span-repair.md)
revise the unit MIM to 1.50 µm and the fixed MIM length to 9.5 µm.
`span_campaign.py` runs the comparison on the batch fleet and `span_grade.py`
regrades it from the committed CSVs.

The generators above now read the revised values. To replay the decks of an
earlier record, check out that record's recipe commit.

## Ideal-comparator bench

The earlier runs below use the sizing and comparator model in
[decision record 0005](../../spec/decision-records/0005-trim-bank.md).

| File | What it is |
|---|---|
| `make_requests.py` | writes the decks and `klt sim` requests: `sweep` (every code, three corners), `sweep_refined` (the same units at 0.05 ns), `cal` (45 corners, 17-code windows), `supply_real_*` / `supply_ideal_*` (held code, 1.08 to 1.32 V, real against ideal switches), `mc_mismatch_*` / `mc_control_*` (the segment boundary) |
| `bench*.spice`, `ideal_trim.spice` | the decks (generated) |
| `analyze.py` | grades a set of reports and writes the JSON the record reads |
| `ac_step.py` | small-signal bank capacitance against code at 25 °C and all 15 MOS × capacitor corners: every segment boundary with the fine step on each side (`decks` writes a fleet request, `grade` writes `ac_step.json`); not the transient verdict |
| `records/<id>/` | append-only records |

```sh
(
set -e                                    # stop at the first failed step
cd sim/trim-bank
export PDK_ROOT=$HOME/share/pdk
WORK=_build/ce744b2                       # this campaign's own directory
python3 make_requests.py round1
mkdir -p $WORK/sweep $WORK/sweep_refined
klt sim sweep.request.json --backend batch --wait-for-capacity 600 --max-units-per-job 96 --max-concurrent-jobs 4 -o $WORK/sweep & P1=$!
klt sim sweep_refined.request.json --backend batch --wait-for-capacity 600 --max-units-per-job 32 --max-concurrent-jobs 4 -o $WORK/sweep_refined & P2=$!
R=0; wait $P1 || R=1; wait $P2 || R=1     # wait for both, keep either failure
[ $R = 0 ]
python3 analyze.py sweep $WORK            # writes cal_predictions.json
python3 make_requests.py cal $WORK
klt sim cal.request.json --backend batch --wait-for-capacity 600 --max-units-per-job 96 -o $WORK/cal --report-out $WORK/cal.report.json
python3 analyze.py cal $WORK              # writes calibration.json, mc_codes.json
python3 make_requests.py hold $WORK
klt sim --batch-set supply_*.request.json mc_*.request.json --backend batch --wait-for-capacity 600 -o $WORK/hold
python3 analyze.py final $WORK
)
```

The two sweeps go in separate invocations, each with its own `-o`, because
their shard sizes differ (`--max-units-per-job` applies to a whole invocation,
and the generated requests carry no `batch.max_units_per_job` of their own).
`--max-concurrent-jobs 4` keeps each client to 4 shard jobs in flight; without
it every shard of both is launched at once. The fleet kills a job at 3600 s
(`BATCH_MAX_JOB_SECONDS`).
A default shard of 96 units is 12 rounds of 213 to 239 s on 8 workers, 2668 s
measured (record `20261229-110300-0a1562c`); a refined unit runs two to three
times as long, and the one 96-unit refined shard the fleet started
(`klt-sim-072b4d897105`) was killed at 3600 s with nothing kept. So the refined
sweep is 24 shards of 32 units (4 rounds), and its map of 8 × 96 (record
`20261229-110300-0a1562c`) must not be resumed: every shard of it times out.

The AC probe is its own run (15 decks, one fleet job):

```sh
python3 ac_step.py decks _build/ac25
klt sim _build/ac25/request.json --backend batch --wait-for-capacity 600 -o _build/ac25/out
python3 ac_step.py grade _build/ac25
```

### Collecting the sweeps from recorded shard maps

Record `20261230-091500-5405ba6` has the complete sweeps, the 45-corner
calibration, the supply comparison and the mismatch frequency measurements
for this bench. The mismatch verdict requires the original per-code probe
readings and seeds to verify pairing, plus the per-sample decks to verify
the historical mismatch and nominal control model sections. The integrated
campaign above records fresh paired runs on both circuits.

The current maps are those of record `20261230-061000-ce744b2`, bound to the
committed decks. Collect, resume and grade them in a directory of their own
(`_build/ce744b2`). An earlier directory such as `_build/work` may hold a
superseded map, which `cp -n` would keep, or a `sweep_ulp_fix` report, which
makes the grader reject a fixed-deck report. From `sim/trim-bank`:

```sh
export PDK_ROOT=$HOME/share/pdk
M=records/20261230-061000-ce744b2/shards
W=_build/ce744b2                  # this campaign only: never an earlier run's
mkdir -p $W/sweep $W/sweep_refined
cp -n $M/sweep/batch-shards.json $W/sweep/            # -n: keep newer state
cp -n $M/sweep_refined/batch-shards.json $W/sweep_refined/
klt sim sweep.request.json --backend batch --attach $W/sweep/batch-shards.json \
  --collect-partial -o $W/sweep --max-units-per-job 96
klt sim sweep_refined.request.json --backend batch --attach $W/sweep_refined/batch-shards.json \
  --collect-partial -o $W/sweep_refined --max-units-per-job 32
```

Each exits 4 while units are missing. To launch the missing shards, first check
the jobs the record lists as running with `klt sim --job-status <id>`, then
replace `--attach ... --collect-partial` with `--resume --wait-for-capacity 600
--max-concurrent-jobs 4` (`--resume` takes no argument; it reads the map in
`-o`). The later record confirms that the unlaunched default job was cancelled
and its replacement collected. Never attach to a map under `records/`. Once both
sweeps are complete, grade them from the same directory with
`python3 analyze.py sweep $W`, and keep `$W` as `WORK` for the later steps
above.

The maps of records `20261229-110300-0a1562c` and `20261229-192200-8cdba93`
are evidence only: they belong to the old decks and their never-started jobs
are cancelled. `analyze.py` still accepts an old-deck report, dropping codes 3,
6 and 7 and taking them from `make_requests.py ulp_fix`.

A batch-set writes each member to `<outdir>/<name>/report.json`; `analyze.py`
reads that, or a flat `<name>.report.json`, untouched. Intermediates
(`cal_predictions.json`, `calibration.json`, `mc_codes.json`, the grades) stay
in `$WORK`. If `analyze.py cal` finds no measured bracket of 16 MHz it widens
that window: rerun the two `cal` steps. Keep each submitted request with its
generated bench in `sim/trim-bank` while grading. When a separate
`cal_topup` request supplies extra codes, keep both original reports in
`$WORK` so the grader can check each one against its own request.

The transient bench and AC probe share half-integer thresholds for the
thermometer lines. In ngspice-47 `alterparam code=3` gives 3 + 4.4e-16, and
the old thresholds closed one extra fine unit at each of codes 3, 6 and 7
(record `20261229-192200-8cdba93`). The regression tests exercise both
code inputs through ngspice. The bank has one switch per unit (511), so a
unit takes 209 to 254 s at the default step. The 768-unit sweep takes
about 50 core-hours, and the refined sweep takes two to three times as
long. The deck's `.save` keeps six vectors
(`options.save_mode: netlist`), so a run is a few MB, not the 1 GB of a
`save all`.
