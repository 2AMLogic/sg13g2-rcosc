# Record 20261230-023500-ce744b2: trim bank on the fixed decks, two default corners complete

Schematic stage. **Ideal-comparator bench**, not the #4 core (record 0005).
This record does **not** close #5: the slowest corner and most of the refined
sweep are still missing. It supersedes, as evidence for the codes it covers,
the old-deck shards of records `20261229-110300-0a1562c` and
`20261229-192200-8cdba93`; those stay as recorded.

## Provenance

| Item | Value |
|---|---|
| Design commit | `ce744b2`; decks and requests as committed there (no design or deck change) |
| Hashes | per request in `provenance.json`: deck and bank netlist closure, request file, model libraries |
| Runs | fleet jobs of 2026-12-30 00:14 to 02:33 UTC; job ids, instance types, runtimes and klt versions in `provenance.json` |
| Runner | ngspice-47, klt 0.10.9 (client 0.10.16.dev640+g35755b02c3cb, reported `match`); PDK in the next row |
| PDK revision | `ihp-sg13g2` **0.3.0** (`stamp_text` `store:0.3.0`, scheme `store-version-sha256`, worker install sha256 `db6e037261ae…`, at `/opt/pdk`), read from each job's `worker_environment.json`; full stamp per job in `provenance.json` (`worker_pdk`). Covers all 8 jobs behind the results: `klt-sim-a2e22ef90318`, `-c74c62850388`, `-7ade8bedcc63`, `-2312b92941b4`, `-eac7c655afe6`, `-10d3d576bf1f` (default), `-18fdec4b395d`, `-ef068ae80f48` (refined). This is the installed bundle's version, not an upstream IHP commit: each capture also notes `pdk stamp unreadable: FileNotFoundError` and none reports a commit. The local code-3 probe recorded no PDK revision (**unverified**) |
| Conditions | 25 °C, 1.2 V, joint MOS / R / C corners `tt/typ/typ`, `ff/bcs/bcs`, `ss/wcs/wcs` (`mos_*`, `res_*`, `cap_*` sections of the same names); basis for the extremes in record 0005 |
| Settings | default 0.1 ns, `reltol` 1e-4; refined 0.05 ns, `reltol` 1e-5 |
| Parasitics and stand-ins | 50 fF on `vc`, 0.27 fF on each of 511 trim nodes (estimates, not extracted, record 0005); ideal comparators with a 2.5 ns delay, behavioural latch, 200 Ω driver, estimated `rppd` 0.5 × 78 µm, thermometer lines driven from `code` |

## Results

Step `n` is `(f[n] - f[n+1]) / f[n]`; every step listed is positive (frequency
falls with code). Full tables are in `sweep_tables.json`.

| Setting | Corner | Codes measured | f at first / last, MHz | Largest step (pair) | Smallest step (pair) | Zero, reversed or > 0.5 % |
|---|---|---|---|---|---|---|
| default | tt typ typ | 0 to 255 (complete) | 21.6189 / 12.5346 | 0.2914 % (11, 12) | 0.1607 % (254, 255) | none |
| default | ff bcs bcs | 0 to 255 (complete) | 24.8210 / 14.8564 | 0.2701 % (1, 2) | 0.1518 % (254, 255) | none |
| default | ss wcs wcs | 0 to 63 | 18.9643 / 15.9179 | 0.3067 % (0, 1) | 0.2511 % (54, 55) | none so far |
| refined | tt typ typ | 0 to 31, 64 to 95 | 21.6208 / 17.0111 | 0.2852 % (0, 1) | 0.2242 % (94, 95) | none in 62 steps |

The 1/3 VDD crossings agree with the 2/3 VDD ones within 0.027 %. Refined
against default on the 64 shared units: frequency within 0.0204 %, step within
5.4 % of the step.

### Calibrated codes, three of the 45 combinations

Default setting; read from the measured table, both neighbours bracket 16 MHz.

| Corner | Code | f, MHz (code - 1, code, code + 1) | Residual | Spare codes below / above |
|---|---|---|---|---|
| tt typ typ | 123 | 16.0414, 16.0082, 15.9740 | +0.051 % | 123 / 132 |
| ff bcs bcs | 209 | 16.0391, 16.0114, 15.9844 | +0.072 % | 209 / 46 |
| ss wcs wcs | 61 | 16.0411, 15.9995, 15.9590 | -0.003 % | 61 / 194 |

`analyze.py cal` was not run: its windows need all three sweeps complete.

### The decoder fix in transient

Code 3 at `ff/bcs/bcs` on the fixed deck gives 24.6253 MHz in the fleet table,
between codes 2 (24.6896) and 4 (24.5610); the steps at codes 2 to 8 are no
longer zero or double. A single local unit run before the fleet result
(`probe_ff_code3_local.json`, ngspice-47, `--backend local`) gave the same
24.6253 MHz.

## Fleet state at 02:34 UTC

The fleet was over budget at 00:00 UTC (272 vCPU in use plus 1408 reserved of
1024). Eleven shards of this campaign were still admitted between 00:22 and 02:27.

- Cancelled: 40 never-started jobs of the two earlier old-deck maps
  (`cancelled_jobs.txt`). Those maps must not be attached or resumed for them.
- Running when written: default shard 6 `klt-sim-4ab9d553f4e3` (ss 64 to 159),
  refined shards 3 `klt-sim-a24a6063eefd` and 4 `klt-sim-743f3fe80020`
  (tt 96 to 159). Collect them before resubmitting anything.
- Never started: default shard 7 (ss 160 to 255) and the other refined shards.
- Both clients are stopped. The default one reached the builder session's 2 h
  background limit.
- Maps: `shards/sweep/batch-shards.json` (8 × 96) and
  `shards/sweep_refined/batch-shards.json` (24 × 32), both bound to the
  committed decks.

## What this record does not show

- A complete table at the slowest corner, or at the tighter setting at any
  corner; so no monotonicity verdict for #5.
- The other 42 calibration combinations, the supply comparison or the mismatch
  runs.
- Anything about the #4 core or an extracted layout.
