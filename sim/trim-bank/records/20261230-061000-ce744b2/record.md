# Trim-bank sweeps: tt complete at both settings, ff default complete, ss to code 159

2026-12-30. Part of #5. Schematic stage, **ideal-comparator bench**; not the #4
core (record 0005). This record does **not** close #5. It extends record
`20261230-023500-ce744b2` with the same decks: its units are included in the
tables here, plus those collected since.

## Provenance

| Item | Value |
|---|---|
| Design commit | `ce744b2`; decks and requests as committed (no design or deck change) |
| Deck hashes (sha256) | `bench.spice` `e4fde18038cb…`, `bench_refined.spice` `b7517846645b…`, `design/netlist/rcosc_trim.spice` `c550874766e6…` |
| Model libraries | `cornerMOSlv.lib` `03d505847c88…`, `cornerRES.lib` `2c1850210414…`, `cornerCAP.lib` `4fc4a0f17ca2…` (client hashes) |
| Runs | fleet jobs of 2026-12-30; ids, instance types, runtimes in `provenance.json` and `shards/` |
| Runner | ngspice-47. Jobs whose collection carried the fleet entry: klt 0.10.9, PDK `ihp-sg13g2` 0.3.0 (`store:0.3.0`, install sha256 `db6e037261ae…`, no upstream commit reported). Default shards without that entry: see record `20261230-023500-ce744b2`; for `klt-sim-4ab9d553f4e3` the runner klt version and PDK stamp are **unverified** |
| Collecting client | klt 0.10.16.dev541+ge96ed5910d8b |
| Conditions | 25 °C, 1.2 V, joint MOS / R / C corners `tt/typ/typ`, `ff/bcs/bcs`, `ss/wcs/wcs` (`mos_*`, `res_*`, `cap_*` sections); basis for the extremes in record 0005 |
| Settings | default 0.1 ns, `reltol` 1e-4; refined 0.05 ns, `reltol` 1e-5 |
| Parasitics and stand-ins | 50 fF on `vc`, 0.27 fF on each of 511 trim nodes (estimates, not extracted); ideal comparators with a 2.5 ns delay, behavioural latch, 200 Ω driver, estimated `rppd` 0.5 × 78 µm, thermometer lines driven from `code` |

## Results

Step `n` is `(f[n] - f[n+1]) / f[n]`. Every measured step is positive (frequency
falls with code). Graded with `analyze.py`'s `load_sweep` and `grade_sweep`;
full tables in `sweep_tables.json`.

| Setting | Corner | Codes measured | f at first / last, MHz | Largest step (lower code) | Smallest step (lower code) | Zero, reversed or > 0.5 % |
|---|---|---|---|---|---|---|
| default | tt typ typ | 0–255 (complete) | 21.6189 / 12.5346 | 0.2914 % (11) | 0.1607 % (254) | none |
| default | ff bcs bcs | 0–255 (complete) | 24.8210 / 14.8564 | 0.2701 % (1) | 0.1518 % (254) | none |
| default | ss wcs wcs | 0–159 | 18.9643 / 12.7967 | 0.3067 % (0) | 0.2037 % (157) | none in 159 steps |
| refined | tt typ typ | 0–255 (complete) | 21.6208 / 12.5347 | 0.2852 % (0) | 0.1639 % (254) | none |
| refined | ff bcs bcs | 0–31, 64–95 | 24.8217 / 19.8474 | 0.2634 % (0) | 0.2108 % (94) | none in 62 steps |
| refined | ss wcs wcs | none | — | — | — | — |

The 1/3 VDD crossings agree with the 2/3 VDD ones within 0.027 %. Refined
against default on the 320 shared units: frequency within 0.0204 %, step within
5.8 % of the step.

### Calibrated codes, three of the 45 combinations

Read from the measured default table; both neighbours bracket 16 MHz. The
refined tt table selects the same code (123: 16.0082 MHz).

| Corner | Code | f, MHz (code - 1, code, code + 1) | Residual | Spare codes below / above |
|---|---|---|---|---|
| tt typ typ | 123 | 16.0414, 16.0082, 15.9740 | +0.051 % | 123 / 132 |
| ff bcs bcs | 209 | 16.0391, 16.0114, 15.9844 | +0.072 % | 209 / 46 |
| ss wcs wcs | 61 | 16.0411, 15.9995, 15.9590 | -0.003 % | 61 / 194 |

`analyze.py cal` was not run: it needs the three default sweeps complete.

## Fleet state at 06:10 UTC

- Default shard 7 (ss 160–255), `klt-sim-0983d3e38cbd`: **launch unconfirmed**,
  status `pending` since about 04:50. `--resume` keeps this job and launches
  nothing for it. It may still start; if it never does, those 96 units need a
  new submission.
- Refined `klt-sim-3e0c33f36455` (ff 32–63) and `klt-sim-7a78c83bed67`
  (ff 96–127): launched, not collected.
- The other refined shards (ff 128–255, ss 0–255) were not launched. The
  refined client was stopped.
- Launches were held back by `batch_no_capacity` (`shared_vcpu_budget`) and
  `batch_concurrency_cap` (`instance_cap`).

## Host problem during this run

The dispatch worker's root volume reached 0 bytes free, from use outside this
run. Some client receipt and report writes failed (`ENOSPC`). The client state
was moved to `/dev/shm`, and the shard maps in `shards/` are copied from there.

## What this record does not show

- A complete default table at the slowest corner, or a complete refined table
  at the fastest or slowest; so no monotonicity verdict for #5.
- The other 42 calibration combinations, the supply comparison or the mismatch
  runs.
- Anything about the #4 core or an extracted layout.
