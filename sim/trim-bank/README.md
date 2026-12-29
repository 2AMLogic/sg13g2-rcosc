# Trim bank runs (#5)

Rules: [decision record 0005](../../spec/decision-records/0005-trim-bank.md).
Schematic stage, **ideal-comparator bench**: these results do not close #5
until they are repeated on the merged #4 core.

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
WORK=_build/work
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

To collect the default sweep submitted elsewhere, use the newest map (record
`20261229-192200-8cdba93`); the `20261229-110300-0a1562c` map is superseded for
resuming. `klt` fingerprints the deck's contents, so the old jobs can only be
collected from the revision that submitted them, `8cdba93`. The fixed decks
exit 1 with a fingerprint mismatch. From `sim/trim-bank`:

```sh
export PDK_ROOT=$HOME/share/pdk
S=$PWD/_build/submitted          # the submitted revision
W=$PWD/_build/work/sweep         # its map and report
mkdir -p $S $W
git -C ../.. archive 8cdba93 | tar -x -C $S    # from the root: the netlist is outside sim/
cp records/20261229-192200-8cdba93/shards/sweep/batch-shards.json $W/
(cd $S/sim/trim-bank && klt sim sweep.request.json --backend batch \
  --attach $W/batch-shards.json --collect-partial -o $W --max-units-per-job 96)
```

It exits 4 while units are missing. Run the copy step once: copying the
recorded map again would discard the newer state in `_build/work`. A single
request writes `<outdir>/report.json`, so give each request its own `-o`, and
never attach to a map under `records/`.

**Check for superseded jobs before any `--resume`.** Four unit groups have a
different job id in the two maps. Run `klt sim --job-status <id>` on **both**
ids of each, and do not replace work that either one is still running or has
finished:

| Units | Id in `…110300` | Id in `…192200` |
|---|---|---|
| ff 128 to 223 | `klt-sim-33f70fa08e98` | `klt-sim-ed7f0b0274f0` |
| ff 224 to 255, ss 0 to 63 | `klt-sim-42d843a1a603` | `klt-sim-cf5b0c364148` |
| ss 64 to 159 | `klt-sim-8ee2f929d1eb` | `klt-sim-ca8217341e2e` |
| ss 160 to 255 | `klt-sim-6478bf59f445` | `klt-sim-0e66630581b9` (`launching`) |

A needed `--resume` runs in the same subshell, in place of `--attach` and
`--collect-partial`; what it launches uses the old deck too.

Then run codes 3, 6 and 7 at all three corners (9 units) on the fixed deck,
into a separate directory:

```sh
python3 make_requests.py ulp_fix
klt sim sweep_ulp_fix.request.json --backend batch --wait-for-capacity 600 -o _build/work/sweep_ulp_fix
```

`analyze.py sweep _build/work` drops codes 3, 6 and 7 from any report made on an
old deck (by the report's `netlist_sha256`) and takes them from
`sweep_ulp_fix`, so each unit is graded from one measurement. Without the
second run those codes are missing and the corner is incomplete. It refuses a
report from any other deck (including the other solver setting's), a unit whose
corner, code, temperature or supply was not requested, and a unit reported
twice. Each run of `analyze.py sweep` first deletes the grades, calibration
windows and codes left in `$WORK` by an earlier one.

**Refined sweep.** There are two recorded campaigns, both on the old refined
deck: 8 × 96 units in `…110300` (every shard too large for the 3600 s limit)
and 24 × 32 in `…192200` (16 `submitted`, 8 `launching`, none seen to start).
Do not resume either. Before submitting the fixed refined request fresh into
an empty directory with `--max-units-per-job 32` (above), check every job id
in both maps with `--job-status`, and `klt sim --cancel <id>` any that is still
outstanding so it does not run beside the new campaign.

A batch-set writes each member to `<outdir>/<name>/report.json`; `analyze.py`
reads that, or a flat `<name>.report.json`, untouched. Intermediates
(`cal_predictions.json`, `calibration.json`, `mc_codes.json`, the grades) stay
in `$WORK`. If `analyze.py cal` finds no measured bracket of 16 MHz it widens
that window: rerun the two `cal` steps.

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
