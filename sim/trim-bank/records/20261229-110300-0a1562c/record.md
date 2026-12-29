# Record 20261229-110300-0a1562c: trim bank, first transient shard

Schematic stage. **Ideal-comparator bench**, not the #4 core (record 0005).
Rules: decision record 0005. This is **one shard of the every-code sweep**,
96 of 768 units: a subset of codes at one corner. By the issue's rule no
verdict comes from a subset, so **this record claims no step, span, supply
or mismatch verdict**. It adds a transient measurement to record
`20261229-095348-0a1562c` and supersedes nothing in it.

## Provenance

| Item | Value |
|---|---|
| Design commit | `0a1562c`; `bench.spice` `1f9873b976d034b70c2154e28d739b6e6c44cb949bdc61c9e8d8aa97aca90769`, `rcosc_trim.spice` `c550874766e6aeab943c74cbbf9090756fd5cf27bc3a630b1de87245bf6e082b` (the worker verified the closure) |
| Job | `klt-sim-33fbe28bd100`, shard 3 of `sweep.request.json`, c6i.4xlarge Spot, 8 workers, 2668 s |
| Runner | ngspice-47 (banner build of 2026-12-07; the dispatch worker's is of 2026-11-13, and the report notes the build mismatch), klt runner 0.10.0 |
| PDK | store:0.3.0, stamp `550613537fc488f3b372af74a4001879f012c8465b816f1b85c6d3446b2cfb49` |
| Sections | `mos_ff / res_bcs / cap_bcs`, 25 °C, 1.2 V |
| Settings | 0.1 ns maximum step, `reltol` 1e-4; 213 to 239 s per unit |
| Stand-ins | as record `20261229-095348-0a1562c` |

Model and section library hashes are in `sweep_shard0.json` with every
frequency and step.

## Transient steps, ff / bcs / bcs, codes 32 to 127

95 adjacent steps (frequencies 22.886 to 18.595 MHz; `f` from the 2/3 VDD
rising crossings, 20 periods). The 1/3 VDD crossings agree to within
0.018 %.

| Measure | Value |
|---|---|
| All 95 steps positive | yes (`f` strictly decreasing) |
| Largest step | 0.2513 % (code 32 → 33, the highest frequency in the shard) |
| Smallest step | 0.1928 % |
| Steps over 0.5 % | none |
| Fine steps, mean | 0.2182 % |

The five segment boundaries in the shard, each against the mean of the
fine step before and after it:

| Boundary | Step | Fine steps either side | Boundary ÷ fine |
|---|---|---|---|
| 47 → 48 | 0.2372 % | 0.2334, 0.2371 | 1.008 |
| 63 → 64 | 0.2309 % | 0.2162, 0.2245 | 1.048 |
| 79 → 80 | 0.2190 % | 0.2185, 0.2136 | 1.014 |
| 95 → 96 | 0.2091 % | 0.2062, 0.2189 | 0.984 |
| 111 → 112 | 0.2051 % | 0.1984, 0.2073 | 1.011 |

Reading: in transient, at the fastest corner, a boundary step is the fine
step within 5 %, and the neighbouring fine steps themselves spread 4 %
(0.2162 against 0.2245), which is the solver's scatter on a 0.2 % step at
these settings; the boundary is inside it. The one-switch-per-block bank
stepped 3.4 fine steps here by its AC probe. The `ac_step.py` estimate for
this corner is a 2.072 fF step everywhere; the transient step falls from
0.251 % to 0.193 % across the shard as the node grows, as expected. By the
local step, 16 MHz is about 72 codes above 127 at this corner (code 199 by
arithmetic; record `20261229-095348-0a1562c` put it at 211 from one point).

## What this record does not show

- The other 672 units of the sweep (two corners and the rest of this one),
  the refined sweep, or any verdict over every code.
- Any calibrated code, residual or spare code; the supply error; mismatch;
  the verdict under tighter solver settings.

When this was written the other seven sweep shards and all eight refined
shards were submitted and waiting for the fleet's capacity (one refined
shard, `klt-sim-072b4d897105`, running since 10:00 UTC, a second
launching); `klt sim` was still attached with its retry passes. Copies of
both shard maps as they stood at 11:02 UTC are in `shards/` here (the
submitting run's directory, `sim/trim-bank/_build/work/`, is not
committed). To collect what the fleet has finished from any host:

```sh
cd sim/trim-bank
for n in sweep sweep_refined; do
  klt sim $n.request.json --attach records/20261229-110300-0a1562c/shards/$n/batch-shards.json \
    --collect-partial -o _build/work --max-units-per-job 96
done
```

or resubmit the two requests (`make_requests.py round1` writes the same
decks and requests).
