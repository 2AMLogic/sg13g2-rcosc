# Complete integrated grids (2026-12-30)

Schematic stage. **45 of 45 startup points, 45 of 45 ramp points and both
standby points pass.** No figure here is a ratified bound, and none is a
frequency accuracy figure.

## What this record supersedes

[20261230-065500-0e121bc](../20261230-065500-0e121bc/record.md) had 40 of 45
startup points, and its points had not been through all of the shipped grader's
checks. This record reuses none of its simulation data. All 92 points were
simulated again from the bench and netlist at `9b1a96c` and graded by
`integrated/record.py` from the same commit, which exited 0.

## How it was run

From `integrated/`, after `make_benches.py` (which changed no committed file),
with `PDK_ROOT` at the PDK 0.3.0 install and `WORK` an empty directory:

```sh
for run in standby_hot standby_typ; do
  klt sim $run.request.json -o $WORK/$run --report-out $WORK/$run.report.json
done
for run in start ramp; do
  klt sim $run.request.json --wait-for-capacity 600 \
      -o $WORK/$run --report-out $WORK/$run.report.json
done
python3 record.py $WORK
```

The `start` and `ramp` grids ran on the batch fleet (9 jobs each, IDs in
`points.json`), the standby points locally. Submission used the
`batch-runner-submit` AWS profile.

## Summary of the graded points

Conditions: `res_typ` / `cap_typ`, no trim, 17.37 fF on the timing pin and
20 fF on OUT, over MOS `tt ff ss fs sf` x -40 / 27 / 125 °C x
1.08 / 1.2 / 1.32 V.

- Longest startup over all five enable segments: 156.72 ns (rule 2.0 µs).
- No partial swings. Smallest pulse 0.431 of the final period.
- Duty 43.59 to 49.86 %, at least 13 cycles per point.
- Output at tt, 27 °C, 1.2 V: 16.215 MHz (sizing check 15.2 to 16.8 MHz).
  Across the grid, untrimmed, 14.50 to 25.67 MHz.
- Settled standby current: 9.220 nA at tt, 27 °C, 1.2 V and 1.257 µA at
  ff, 125 °C, 1.32 V.

Waveforms are not committed.

## Executed model provenance

Every fleet job and both local runs loaded the pinned `cornerMOSlv.lib`,
`cornerRES.lib` and `cornerCAP.lib` (digests in `integrated/record.py`; the
grader fails otherwise). All reported the same three OSDI digests, listed per
job in `points.json` under `runs.<run>.osdi_builds`.
