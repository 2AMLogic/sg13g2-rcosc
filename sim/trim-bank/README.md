# Trim bank runs (#5)

Rules: [decision record 0005](../../spec/decision-records/0005-trim-bank.md).
Schematic stage, **ideal-comparator bench**: these results do not close #5
until they are repeated on the merged #4 core.

| File | What it is |
|---|---|
| `make_requests.py` | writes the decks and `klt sim` requests: `sweep` (every code, three corners), `sweep_refined` (the same units at 0.05 ns), `cal` (45 corners, 17-code windows), `supply_real_*` / `supply_ideal_*` (held code, 1.08 to 1.32 V, real against ideal switches), `mc_mismatch_*` / `mc_control_*` (the segment boundary) |
| `bench*.spice`, `ideal_trim.spice` | the decks (generated) |
| `analyze.py` | grades a set of reports and writes the JSON the record reads |
| `ac_step.py` | small-signal bank capacitance against code at nine corners: every fine step next to every segment boundary (writes `ac_step.json`); not the transient verdict |
| `records/<id>/` | append-only records |

```sh
cd sim/trim-bank
export PDK_ROOT=$HOME/share/pdk
WORK=_build/work
python3 make_requests.py round1
klt sim --batch-set sweep.request.json sweep_refined.request.json \
  --wait-for-capacity 600 --max-units-per-job 96 --max-in-flight 10 -o $WORK
python3 analyze.py sweep $WORK            # writes cal_predictions.json
python3 make_requests.py cal $WORK
klt sim cal.request.json --wait-for-capacity 600 --max-units-per-job 96 -o $WORK/cal --report-out $WORK/cal.report.json
python3 analyze.py cal $WORK              # writes calibration.json, mc_codes.json
python3 make_requests.py hold $WORK
klt sim --batch-set supply_*.request.json mc_*.request.json --wait-for-capacity 600 -o $WORK/hold
python3 analyze.py final $WORK
```

A batch-set writes each member to `<outdir>/<name>/report.json`; `analyze.py`
reads that, or a flat `<name>.report.json`, untouched. Intermediates
(`cal_predictions.json`, `calibration.json`, `mc_codes.json`, the grades) stay
in `$WORK`. If `analyze.py cal` finds no measured bracket of 16 MHz it widens
that window: rerun the two `cal` steps.

The thermometer lines are driven from `code`; no decoder is simulated. The
bank has one switch per unit (511), so a unit takes 209 to 254 s at the
default step: the sweep is 768 units, about 50 core-hours, and the refined
sweep two to three times that. The deck's `.save` keeps six vectors
(`options.save_mode: netlist`), so a run is a few MB, not the 1 GB of a
`save all`.
