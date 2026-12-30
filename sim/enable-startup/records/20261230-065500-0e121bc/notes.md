# Re-grade with the current grader (2026-12-30)

Schematic stage. **The startup grid is still incomplete: 40 of 45 points.** Issue
#6 stays open. No figure here is a ratified bound.

## Why this record exists

It supersedes [20261230-041410-d8b03a6](../20261230-041410-d8b03a6/record.md),
which was graded at `d8b03a6`. Commits `162a680` and `0e121bc` then added pass
rules (late stall, executed corner deck, standby settings and OUT low, PDK pin)
that had not been applied to it. This record is graded at `0e121bc`. The older
record is kept unchanged.

## Where the data came from

- `start` and `ramp`: **no new simulation.** The same 17 fleet jobs (8 and 9)
  were collected again from storage with `klt sim --attach`. `merge.py` in this
  directory joined the per-job reports into the one report per grid that
  `record.py` reads. It checks that each staged bench equals the committed bench
  apart from the include path, then records the committed bench's hash.
- Standby: the two single-point runs, simulated again locally.

## Result

- 87 of 87 available points pass. Compared with the older record, no verdict
  changed and no startup frequency changed.
- Longest startup 156.72 ns. In every enabled segment the last rising edge is
  within 1.00 final periods of the segment end (rule: 1.05).
- Corner deck hashes differ from the older record. Each deck embeds the absolute
  path of the netlist it includes.
- The five missing points (`ff` -40 °C at 1.2 and 1.32 V; `ff` 27 °C at 1.08,
  1.2 and 1.32 V) are one shard that never launched. It has no report to merge,
  so `record.md` counts them as missing rather than as "simulator error". The
  [older notes](../20261230-041410-d8b03a6/notes.md) give the command to run them.

## Repeating the collection

With `ROOT` a fresh directory holding `start.jobs` and `ramp.jobs` (the job IDs
under `runs` in `points.json`, one per line), for each job:

```sh
mkdir -p "$ROOT/$JOB" && cd "$ROOT/$JOB"
aws s3 cp "s3://$BATCH_JOB_BUCKET/jobs/$JOB/inputs/" . --recursive
klt sim request.json --backend batch --attach "$JOB" -o "$PWD/out" \
    --report-out "$PWD/rep.json"
```

Put the two standby reports in `$ROOT/work`, then from
`sim/enable-startup/integrated`:

```sh
python3 <this directory>/merge.py "$PWD" "$ROOT"
python3 record.py "$ROOT/work"
```

This depends on the fleet still holding the job artifacts.
