# Record 20261229-192200-8cdba93: trim bank, a decoder defect at codes 3, 6 and 7; the refined shard's ceiling; one more shard

Schematic stage. **Ideal-comparator bench**, not the #4 core (record 0005).
Rules: decision record 0005. This record claims **no every-code verdict**.
It reports three things: the bench's thermometer decoder closed one unit too
many at codes 3, 6 and 7 (an ngspice `alterparam` ulp against a whole-integer
threshold), found in the second transient shard and fixed, with the 256-code
enumeration that bounds which collected units it touched; the refined sweep's
96-unit shard killed at the fleet's whole-job ceiling, so that sweep runs as
24 shards of 32; and the second default-sweep shard, ff / bcs / bcs codes 0
to 31 and tt / typ / typ codes 192 to 255. It supersedes nothing in records
`20261229-110300-0a1562c` or `20261229-120830-4959d66`: their units are at
codes other than 3, 6 and 7, which the defect does not reach.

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

## The second shard: `klt-sim-ba547cbf2641`, 19:31 to 20:15 UTC

Admitted at 19:31:25 after 65 minutes of refusals (below), m6i.4xlarge Spot,
8 workers, 2597 s, 200 to 236 s per unit (median 206), runner ngspice-47
(`engine_build_comparison: mismatch` against the client, as before), the
`dc_homotopy_recovery` diagnostic on every unit as in the earlier shards.
96 units: **ff / bcs / bcs codes 0 to 31** and **tt / typ / typ codes 192 to
255**, 0.1 ns, `reltol` 1e-4, 25 °C, 1.2 V. With record `20261229-110300-0a1562c`'s
shard the fastest corner now has codes 0 to 127 contiguous. Data in
`sweep_shard2.json`; the job's status in `sweep_shard2_done.json`.

### Graded, it is not monotone: four steps at codes 2 to 8 are double or zero

At ff / bcs / bcs, the 127 recorded steps from code 0 to 127 run from 0 %
(3 → 4, 7 → 8) to 0.5233 % (5 → 6). Two are zero and two are about double;
the other 123 are between 0.1928 % and 0.2701 %. The four that stand out:

| Pair | Step | f at the pair, MHz | Fine units closed, from the deck's DC solution |
|---|---|---|---|
| 2 → 3 | 0.5208 % | 24.6896 → 24.5610 | code 3 closes tf0 to tf3: four, not three |
| 3 → 4 | 0.0000 % | 24.5610 → 24.5610 | code 4 closes tf0 to tf3: four |
| 5 → 6 | 0.5233 % | 24.4983 → 24.3701 | code 6 closes tf0 to tf6: seven, not six |
| 7 → 8 | 0.0000 % | 24.3072 → 24.3072 | code 7 and code 8 both close tf0 to tf7 |

Codes 3 and 4 give the same frequency to every printed digit, and the same
`th_a`, `th_b`, `vc_min`, `vc_max`; so do codes 7 and 8. Each ran as its own
ngspice process with its own deck (`alterparam code=3`, `alterparam code=4`),
and the DC solution printed at the top of each log shows the lines: the
decoder, not the bank, closed an extra unit. The spec's step rule fails at
this corner over codes 0 to 8 as measured, and the grader says so
(`monotone: false`, `zero_steps: [3, 7]`, `over_limit: [2, 3, 5, 7]`).

### The cause: `alterparam code=3` is 3 + 4.4e-16, and the threshold was 3

The lines are B-sources: `Btf3 tf3 0 V = {code - 16*floor(code/16) > 3 ?
v(vdd) : 0}`. Reproduced on the dispatch worker (ngspice-47, local build) with
a deck of the 46 lines alone, one `alterparam` per process as `klt sim`
writes them: at `alterparam code=3` the parameter reads `3 + 4.44e-16` (one
double at 3), so `code - 16*floor(code/16) > 3` is true and unit 3 closes at
code 3. The same at codes 6 and 7 for units 6 and 7. **Enumerated over all
256 codes against the 46 lines: exactly codes 3, 6 and 7 are wrong, each
closing one extra fine unit; every other code, and every coarse line, is as
intended.** (Code 4 and code 8 are decoded correctly; their zero steps are
the consequence of 3 and 7 having stolen their unit.) At tt / typ / typ,
codes 192 to 255 show no anomaly, as the enumeration predicts.

The AC probe (`ac_step.py`) drives the code as a node voltage through
`alter Vcode`, not `alterparam`, and samples none of codes 3, 6, 7, so it
neither showed nor carried the defect. It now shares the half-integer
thresholds with the transient bench. The ngspice regression exercises all
65 AC probe codes with small voltage offsets above and below each integer.

### The fix

`make_requests.py`'s `thermometer()` now compares at half-integers:
`floor((code+0.5)/16) > k` for the coarse lines and
`code - 16*floor((code+0.5)/16) > j+0.5` for the fine ones, which an ulp
cannot cross. Enumerated the same way over all 256 codes: every line as
intended. `sim/tests/test_trim_bank.py` runs the lines through ngspice at
codes 2 to 8, 15 to 17, 31, 32, 127, 128 and 255 and fails on the old
thresholds. The three decks are regenerated (`bench.spice`
`e4fde18038cbbd77653abe0700a9dc6c0eeadfe9c1d6dcbfb58e151d347b2dc2`,
`bench_refined.spice`
`b7517846645be369158235e61f04fc53cf293a18b1fd7811e3d6de9ff093754e`,
`bench_mc.spice`
`babbfe41e8a35530f7757f74354a121dde7597c1d6b6cab37b3d1d65d1c472ed`;
`ideal_trim.spice` and both request files are unchanged; the recorded maps
are bound to the old decks). Only the 46 B-source lines differ in those decks. Of
the 192 collected default-sweep units, 189 stand as measurements of their
labelled codes. The units at codes 3, 6 and 7 at the fastest corner must
be re-run on the new decks before any verdict is graded.

### The shard's steps away from the defect

These are the pairs with both codes decoded correctly. At ff / bcs / bcs that
leaves out lower codes 2, 3, 5, 6 and 7: the 6 → 7 step looks ordinary
(0.2580 %), but both its codes were misdecoded.

| Corner, codes | Steps | All positive | Largest | Smallest | 1/3 VDD check | `vc` swing |
|---|---|---|---|---|---|---|
| ff / bcs / bcs, 0 to 127 (the five pairs above left out) | 122 | yes | 0.2701 % (1 → 2) | 0.1928 % (122 → 123) | 0.018 % | 0.354 to 0.845 V |
| tt / typ / typ, 192 to 255 | 63 | yes | 0.1859 % (202 → 203) | 0.1607 % (254 → 255) | 0.015 % | 0.374 to 0.825 V |

In `sweep_shard2.json`, `max_step_pct` and `min_step_pct` are over all recorded
steps; `correctly_decoded` holds the filtered figures and the excluded codes.

The segment boundaries against the mean of the fine step on each side:

| Corner | Boundary | Step | Fine steps either side | Ratio |
|---|---|---|---|---|
| ff | 15 → 16 | 0.2580 % | 0.2486, 0.2509 | 1.033 |
| ff | 31 → 32 | 0.2428 % | 0.2488, 0.2513 | 0.971 |
| ff | 63 → 64 | 0.2309 % | 0.2162, 0.2245 | 1.048 |
| ff | 95 → 96 | 0.2091 % | 0.2062, 0.2189 | 0.984 |
| tt | 207 → 208 | 0.1748 % | 0.1801, 0.1750 | 0.985 |
| tt | 223 → 224 | 0.1719 % | 0.1701, 0.1734 | 1.001 |
| tt | 239 → 240 | 0.1633 % | 0.1661, 0.1741 | 0.960 |

(The ff boundaries 47 → 48, 79 → 80 and 111 → 112 are in record
`20261229-110300-0a1562c`.) Every boundary is the fine step within 5 % at
both corners, as the one-switch-per-unit design intends; the largest clean
step grows to 0.27 % at the fastest corner's lowest codes, still under
0.5 %.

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

## The fleet admitted one shard in 64 minutes (18:26 to 19:31 UTC)

`klt sim sweep.request.json --resume -o _build/work/sweep --max-units-per-job 96
--wait-for-capacity 600` ran from 18:26 with the 7 unlaunched shards (672
units) and the refined request as 24 × 32 from 18:25. Until 19:31 every
launch was refused, alternately `batch_no_capacity` (`shared_vcpu_budget`)
and `batch_concurrency_cap` (`instance_cap`); each shard spent its 600 s
budget and the client's first retry pass began at 18:54. One of 31 shards
launched (shard 2, 19:31:25); the other six default shards were refused
through the third and last retry pass, and the refined client was stopped at
18:36 so that its 20 concurrent launches would not count against the sweep's;
its 24 jobs are `pending`, never started.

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

The provisioner's `status` at 19:22Z (`fleet_1922Z.txt`, instance ids and the
job bucket name removed; the bucket is `<bucket>` in the three `--job-status`
files too): 24 instances, 384 vCPU, among them `klt-sim-01d66548e6f1`
(profile `sim`, admitted 19:17:15; one of the 33 waiting at 19:02Z) and two
`simlong` jobs. Other `sim` launches were admitted in
the window; this request's first slot came at 19:31, 65 minutes in.

## Maps kept for the next attempt

`shards/sweep/batch-shards.json` is the default sweep's map as it stood at
20:41 UTC: shards 2 and 7 collected (`ba547cbf2641`, `33fbe28bd100`), shard
1 **launched at 20:19:55** and running when this was written
(`klt-sim-661e662f9d37`, tt 96 to 191, on the old deck; collect it before
resuming), shard 6 `launching` when the client was stopped at 20:20
(`klt-sim-0e66630581b9`, ss 160 to 255: read it with `--job-status` and
`--list-jobs` before resuming, since a `--resume` could issue a second job
for a launch that already holds a reservation), and shards 0, 3, 4 and 5
`submitted` (`klt-sim-7c57e092556d` tt 0 to 95, `ed7f0b0274f0` ff 128 to
223, `cf5b0c364148` ff 224 to 255 and ss 0 to 63, `ca8217341e2e` ss 64 to
159), each with its 96 units;
`sweep_shard0_never_started.json` is one of them read with `--job-status`
(`never_started`, no `status.json` after 34562 s).
`shards/sweep_refined/batch-shards.json` is the 24 × 32 map with its 24 job
ids (some `submitted`, some `launching`), none seen to start.

**These maps do not resume onto the fixed decks.** `klt` fingerprints the
deck's contents (default map `3161eba162fc` for the deck at `8cdba93`; the
fixed deck gives another and `--attach` exits 1). Collect the old jobs from
revision `8cdba93`, then run codes 3, 6 and 7 at all three corners on the
fixed deck in a separate directory (`make_requests.py ulp_fix`). `analyze.py`
drops those codes from old-deck reports and takes them from that run. Only the
ff units at those codes have been collected; the tt and ss ones sit in
outstanding old-deck jobs. Elsewhere the two decks decode alike.

Four default groups changed job id from the map of record
`20261229-110300-0a1562c`, and both ids need a `--job-status` before any
resume. The refined campaigns (8 × 96 there, 24 × 32 here) are not to be
resumed; their outstanding jobs need checking, and cancelling, before a fresh
submission. The id table and commands are in `sim/trim-bank/README.md`; both
need a fleet that admits launches. A `--wait-for-capacity` longer than 600 s
only matters once a hold is released.

## Grader

`analyze.py` now names the code pair of the worst and smallest step per corner
(`max_step_code`, `min_step_code`, and the refined ones; each is the lower
code `n` of the pair `(n, n + 1)`) and writes
`sweep_tables.json`, every frequency in MHz and step in percent per corner and
solver setting, next to `sweep_grades.json`. The issue asks for the worst step
and its pair per corner; the grades had the value only.

## What this record does not show

- A verdict over every code, span, calibrated code, supply error or mismatch,
  at either solver setting: 192 of 768 default units are collected, at two
  corners, and the units at codes 3, 6 and 7 of the fastest corner were run
  on the old deck. Nothing at the slowest corner.
- A transient run on the fixed decks: the fix is verified by the 256-code
  enumeration of its 46 lines and by the test, not by a re-run of the three
  affected units.
- Whether the ulp is in `alterparam`'s parse of `3`, `6` and `7` or in
  `.param`'s storage: the enumeration says which codes carry it, not why
  ngspice does it.
- A refined-shard runtime: the ceiling kill gives only "more than 300 s per
  unit on 8 workers". The 32-unit shard is sized from the two-to-three-times
  estimate, not from a measurement.
