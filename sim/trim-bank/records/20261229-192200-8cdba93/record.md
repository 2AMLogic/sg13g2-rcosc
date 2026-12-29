# Record 20261229-192200-8cdba93: trim bank, the refined shard's ceiling and a fleet that admitted nothing

Schematic stage. **Ideal-comparator bench**, not the #4 core (record 0005).
Rules: decision record 0005. This record claims **no new transient verdict**:
the fleet admitted none of the 7 default-sweep shards in 64 minutes, and the
one refined shard it had started was killed at the fleet's whole-job ceiling.
It adds two measured facts that change how the sweeps are resubmitted, keeps
the maps a later builder resumes from, and supersedes nothing in records
`20261229-110300-0a1562c` or `20261229-120830-4959d66`.

## Provenance

| Item | Value |
|---|---|
| Design commit | `8cdba93` (main after PR #18). The decks, requests and bank netlist are byte-identical to `6639f21`: `bench.spice` `1f9873b976d034b70c2154e28d739b6e6c44cb949bdc61c9e8d8aa97aca90769`, `bench_refined.spice` `de72b169144361aa0b9a60a894a4f976f0f14831ebaf1298e802335596d7740f`, `sweep.request.json` `b8e7ad236d01afff79097c1a14b15035782414952808604ca4c5dfc8a9721880`, `sweep_refined.request.json` `828426c18e292c907b9fa78dbe834f47a284700c89947e47ca860d33166a910c`, `rcosc_trim.spice` `c550874766e6aeab943c74cbbf9090756fd5cf27bc3a630b1de87245bf6e082b` |
| Client | klt 0.10.16.dev285+gf591fef18ab6 on the dispatch worker; PDK ihp-sg13g2 fetched 0.3.0 |
| Runner (the collected shard) | ngspice-47, klt runner 0.10.0, PDK store 0.3.0, stamp `550613537fc488f3b372af74a4001879f012c8465b816f1b85c6d3446b2cfb49` (`engine_build_comparison: mismatch` against the client's build) |
| Fleet | `BATCH_MAX_JOB_SECONDS` 3600, `BATCH_MAX_CONCURRENT_INSTANCES` 64, `BATCH_MAX_VCPU` 1024; each launch reserves 32 vCPU whatever its instance |
| Stand-ins | as record `20261229-095348-0a1562c`: ideal comparators with a fixed 2.5 ns delay, behavioural latch, 200 Ω driver, estimated `rppd` 0.5 × 78 µm, 50 fF on `vc`, 0.27 fF on each of the 511 trim nodes, thermometer lines driven from `code` |

## What was collected (18:23 to 18:25 UTC)

The README's per-directory collection, from the maps of record
`20261229-110300-0a1562c`, exit 4 on both:

| Request | Report | Units passing | Shards |
|---|---|---|---|
| `sweep` (0.1 ns, `reltol` 1e-4) | `_build/work/sweep/report.json`, 768 units | 96 of 768 | one shard, `klt-sim-33fbe28bd100`, collected (ff / bcs / bcs, codes 32 to 127, 213 to 239 s per unit); the other 7 `unlaunched` |
| `sweep_refined` (0.05 ns, `reltol` 1e-5) | `_build/work/sweep_refined/report.json`, 768 units | 0 of 768 | shard 5 `klt-sim-072b4d897105` **timed out**; the other 7 `unlaunched` |

The 96 collected units are the shard that record already grades; their
frequencies match it. Nothing new is measured by the collection.

## The refined sweep cannot run in 96-unit shards

`klt sim --job-status klt-sim-072b4d897105` (`refined_shard5_timeout.json`):
state `timeout`, `job exceeded 3600s`, exit code 124, started 10:00:37Z,
elapsed 3607 s, c7i.4xlarge Spot. A refined unit runs two to three times the
213 to 239 s of a default one, so 96 units on 8 workers is 12 rounds of about
550 to 700 s, 6600 to 8400 s: past the ceiling. The harness keeps only units
with a verified completion record at a kill, and the report kept none.

So the refined sweep is resubmitted as 24 shards of 32 units (4 rounds, 2200
to 2800 s), into an empty directory, and the 8 × 96 map of record
`20261229-110300-0a1562c` is evidence only: `--resume` on it relaunches every
shard into the same kill. `sim/trim-bank/README.md` says so now.

## The fleet admitted nothing from 18:26 to 19:30 UTC

`klt sim sweep.request.json --resume -o _build/work/sweep --max-units-per-job 96
--wait-for-capacity 600` ran from 18:26 with the 7 unlaunched shards (672
units) and the refined request as 24 × 32 from 18:25. Every launch was
refused, alternately `batch_no_capacity` (`shared_vcpu_budget`) and
`batch_concurrency_cap` (`instance_cap`); each shard spent its 600 s budget
and the client's first retry pass began at 18:54. Zero of 31 shards launched.
The refined client was stopped at 18:36 so that its 20 concurrent launches
would not count against the sweep's; its 24 jobs are `pending`, never started.

`klt sim --list-jobs` at 19:02:59Z (`fleet_1902Z.txt`):

| Figure | Value |
|---|---|
| Instances | 23 of 64; 368 vCPU in use of 1024 |
| Reservations | 52 holding 1664 vCPU: 33 waiting launches (1056 vCPU) and 19 others (608 vCPU), 15 of them listed |
| Oldest | `klt-sim-0a246afd7dba`, 17 h 42 min, job state `interrupted` |
| Others marked `[job finished]` | `klt-sim-1c9df0dbbb6b` (1 h 52 min), `klt-sim-aa2e5871d947` (6 h 14 min) |
| Listed as `unknown`, 29 min to 6 h old | 5 `klt-sim-*`, `<job-15>`, `<job-16>`, `<job-17>` (6 h), `<job-18>` (3 h 15 min) |

368 in use plus the 19 non-waiting holds (608) leaves 48 vCPU of the 1024,
one launch, and 33 waiting launches compete for it. The holds that outlived
their job (`[job finished]`, `interrupted`, hours-old `unknown`) were still
in the ledger at 19:02Z, 36 minutes after this request's first refusal, so
the budget stays over-reserved and a launch is admitted by winning a race
for one slot, not by waiting its turn. This is the fleet's admission ledger,
not this request: the same refusals met the records
`20261229-095348-0a1562c` (10:00 UTC) and `20261229-120830-4959d66`
(11:51 UTC). Recorded as friction under `batch-fleet`.

Neither listing is verbatim: job names of other clients (every name that is
not `klt-sim-*`) are replaced by `<job-N>`, the same job carrying the same
number in both files and in the table above.

The provisioner's `status` at 19:22Z (`fleet_1922Z.txt`, instance ids
removed; the job bucket name is replaced by `<bucket>` there and in the two
`--job-status` files): 24 instances, 384 vCPU, among them `klt-sim-01d66548e6f1`
(profile `sim`, admitted 19:17:15; one of the 33 waiting at 19:02Z) and two
`simlong` jobs. A `sim` launch was admitted in the window; none of this
request's 7 won a slot in 56 minutes of asking.

## Maps kept for the next attempt

`shards/sweep/batch-shards.json` is the default sweep's map as it stood at
19:22 UTC: shard 7 collected; shards 0, 2, 3, 5 and 6 `submitted` and shards
1 and 4 `launching`, each with 96 units and a job id (`klt-sim-7c57e092556d` tt 0 to 95, `661e662f9d37` tt 96 to
191, `ba547cbf2641` tt 192 to 255 and ff 0 to 31, `ed7f0b0274f0` ff 128 to
223, `cf5b0c364148` ff 224 to 255 and ss 0 to 63, `ca8217341e2e` ss 64 to 159,
`0e66630581b9` ss 160 to 255); `sweep_shard0_never_started.json` is one of
them read with `--job-status` (`never_started`, no `status.json` after
34562 s). `shards/sweep_refined/batch-shards.json` is the new 24 × 32 map
with its 24 job ids (some `submitted`, some `launching`), none seen to start.

**Check shard 4 before resuming.** `klt-sim-cf5b0c364148` also carries
`launch_outcome_unknown: true`: the map does not say whether that launch was
accepted. A `--resume` could issue a second job for a launch that already
holds a reservation and so add to the over-reserved ledger above. Read it
with `--job-status` and `--list-jobs` first.

Resume the default sweep from a copy of its map in its own directory, or
launch the refined fresh (README: the run block and "Collecting the sweeps
from recorded shard maps"); both need a fleet that admits launches. A
`--wait-for-capacity` longer than 600 s only matters once a hold is released.

## Grader

`analyze.py` now names the code pair of the worst and smallest step per corner
(`max_step_code`, `min_step_code`, and the refined ones; each is the lower
code `n` of the pair `(n, n + 1)`) and writes
`sweep_tables.json`, every frequency in MHz and step in percent per corner and
solver setting, next to `sweep_grades.json`. The issue asks for the worst step
and its pair per corner; the grades had the value only.

## What this record does not show

- Any unit beyond the 96 of record `20261229-110300-0a1562c`: no verdict over
  every code, span, calibrated code, supply error or mismatch, at either
  solver setting.
- A refined-shard runtime: the ceiling kill gives only "more than 300 s per
  unit on 8 workers". The 32-unit shard is sized from the two-to-three-times
  estimate, not from a measurement.
