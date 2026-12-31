# Coverage and reproduction (2026-12-30)

Schematic stage. **The startup grid is incomplete: 40 of 45 points.** Issue #6
stays open. No figure here is a ratified bound.

## Not simulated

| MOS | °C | VDD (V) |
|---|---:|---|
| ff | -40 | 1.2, 1.32 |
| ff | 27 | 1.08, 1.2, 1.32 |

These five have no result, pass or fail. They are one fleet shard that was never
launched (`batch_no_capacity`, shared vCPU budget) after two resubmissions; its
job `klt-sim-2b1752b2dc95` was cancelled. `record.md` calls them
"simulator error" because that is the status `--collect-partial` gives them.

The "PDK unverified" line for `start` comes from the same shard: its entry in
the fleet list is null. All eight shards that ran report executed PDK 0.3.0.

## What the graded points show

- Start: 40 of 40 pass. Longest startup over all five enable segments 156.73 ns
  (rule 2.0 µs). No partial swings; smallest pulse 0.431 of the final period.
  Duty 43.59 to 49.86 %, at least 13 cycles per point.
- Ramp: 45 of 45 pass.
- Output at tt, 27 °C, 1.2 V: 16.215 MHz. Across the graded points, untrimmed,
  14.50 to 25.67 MHz. This is not an accuracy figure.
- Standby: the two single-point runs, rerun locally on this date.

## Finishing the five points

From `sim/enable-startup/integrated`, with `PDK_ROOT` set and `WORK` an absolute
results directory, this requests the six `ff` points at -40 and 27 °C (the five
above and one already graded):

```sh
jq --arg deck "$PWD/start.spice" \
   '.netlist = $deck | .corners.process |= map(select(.name == "ff-typ-typ")) |
    .corners.temperature_c = [-40, 27]' start.request.json > "$WORK/ff.request.json"
klt sim "$WORK/ff.request.json" --wait-for-capacity 600 -o "$WORK/ff" \
    --report-out "$WORK/ff.report.json"
```

`record.py` grades one complete `start.report.json`, so a single 45-point record
needs the whole `start` grid run again (see the bench instructions).
