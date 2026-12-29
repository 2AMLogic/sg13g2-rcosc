# Record 20261229-095348-0a1562c: trim bank, one switch per unit

Schematic stage. **Ideal-comparator bench**, not the #4 core; the timing
resistor, driver resistance and comparator delay are estimates (record
0005). Rules: decision record 0005. **No transient step, span, supply or
mismatch verdict is claimed**: the fleet runs were queued at the fleet's
capacity limits when this was written. This record supersedes the bank of
records `20261229-052100-097aa6a` and `20261229-081902-69b3a34`, which stay
as written.

## Why

The bank of PR #14 had one switch per 16-unit block on a shared trim node.
The node carried one switch junction for 16 units where a fine node carried
one for one unit, so the block hid less of its units and the 15 → 16 step
was 7.91 fF against a 2.33 fF fine step (record `20261229-081902-69b3a34`),
about 0.9 % of the period by arithmetic.

Two repairs were considered. A capacitor on each block node to match the
loadings is a tuning: at the matched point one fF of error on the node moves
the block's step by 0.62 fF, a quarter of a fine step, and the trim-node
allowance it would be matched against is an estimate until extraction.
Giving every unit its own switch and trim node removes the difference: a
block is 16 cells identical to the fine cells, so its step is 16 fine steps
and the boundary step is one, whatever loads a node. That is the change
made; the decoder interface is unchanged at 46 lines (a block's 16 switches
share a gate line).

| Change | Before (PR #14) | After |
|---|---|---|
| Switches | 46: one per fine unit, one per block | 511: one per unit |
| Trim nodes | 46 (`nc0..30`, `nf0..14`) | 511 (`nc<k>_<u>`, `nf<j>`) |
| Trim-node allowance in the bench | 0.27 fF per fine node, 4.32 fF per block node | 0.27 fF per unit node (511) |
| Bank capacitance at code 0, tt / `cap_typ` | 145.4 fF | 318.4 fF |
| `C_fix` in the bench | 472 fF (30 × 10.5 µm) | about 300 fF (30 × 6.55 µm) |
| Runtime per unit, default step, dispatch worker | 44 to 85 s | 209 to 254 s |

Each open unit now loads `vc` through its own junction (about 0.62 fF per
unit) rather than sharing one junction with 15 others (about 4.3 fF per
block), so the bank shows 173 fF more at every code. Of the 318 fF at code
0, about 160 fF belongs to the 256 units above code 255, which the 256-code
runs never close. `C_fix` was re-sized so that 16 MHz stays near the middle
of the codes with that load.

## Provenance

| Item | Value |
|---|---|
| Design commit | `0a1562c` (`design/netlist/rcosc_trim.spice` from `design/rcosc_trim.sch` through `klt netlist --block`; `design/netlist.sh --check` matches all four netlists) |
| ngspice | 47 (local runs); the fleet runner's version is in each job's report when collected |
| PDK | ihp-sg13g2 fetched:0.3.0 (`$PDK_ROOT`) |
| klt | 0.10.15.dev961+ged0128f4ade4 |
| Stand-ins | ideal comparators with a fixed 2.5 ns delay and exact 2/3, 1/3 VDD thresholds; behavioural SR latch; ideal driver behind 200 Ω; estimated `rppd` 0.5 × 78 µm; thermometer lines driven from `code`; allowances of 50 fF on `vc` and 0.27 fF on each of the 511 trim nodes |

| Netlist or deck | SHA-256 |
|---|---|
| `design/rcosc_trim.sch` | `1359b28a944136e3a1ca759c4a5933595964f06d903b6f59e1b1bf06cbdc0261` |
| `design/netlist/rcosc_trim.spice` | `c550874766e6aeab943c74cbbf9090756fd5cf27bc3a630b1de87245bf6e082b` |
| `sim/trim-bank/bench.spice` | `1f9873b976d034b70c2154e28d739b6e6c44cb949bdc61c9e8d8aa97aca90769` |
| `sim/trim-bank/bench_refined.spice` | `de72b169144361aa0b9a60a894a4f976f0f14831ebaf1298e802335596d7740f` |
| `sim/trim-bank/bench_mc.spice` | `db257c98eb2bbf0aaf1f7e725d9bc15f802517f42bf8e00255efb4317ce3c7ca` |
| `sim/trim-bank/ideal_trim.spice` | `23c20da475d5d3132dc4a63400792394c24b9b9dfa4c9f7f17da91aead91f471` |
| `sim/trim-bank/sweep.request.json` | `b8e7ad236d01afff79097c1a14b15035782414952808604ca4c5dfc8a9721880` (unchanged) |
| `sim/trim-bank/sweep_refined.request.json` | `828426c18e292c907b9fa78dbe834f47a284700c89947e47ca860d33166a910c` (timeout 2400 s) |

## Segment-boundary probe: every boundary step equals the fine step

`PDK_ROOT=... python3 sim/trim-bank/ac_step.py WORKDIR` (AC, 16 MHz, 0.6 V
on `vc`, 25 °C, schematic, with the trim-node allowances; full output in
`ac_step.json`). One deck per MOS corner against capacitor corner, looping
over the 50 codes that hold every fine step next to every one of the 15
segment boundaries of codes 0 to 255, plus codes 0, 1, 2, 254 and 255.

| Corner (MOS / C) | Fine steps, fF | Boundary steps, fF | Worst boundary ÷ fine | C at code 0, fF | C at code 255, fF |
|---|---|---|---|---|---|
| tt / typ | 2.327 (2.3265 to 2.3266) | 2.326 to 2.327 | 1.00001 | 318.4 | 911.7 |
| tt / bcs | 2.066 | 2.066 | 1.00002 | 311.7 | 838.6 |
| tt / wcs | 2.589 | 2.589 | 1.00001 | 324.3 | 984.3 |
| ff / typ | 2.333 | 2.332 to 2.333 | 1.00000 | 315.4 | 910.2 |
| ff / bcs | 2.072 | 2.072 | 1.00003 | 308.8 | 837.2 |
| ff / wcs | 2.595 | 2.595 | 1.00003 | 321.1 | 982.7 |
| ss / typ | 2.320 | 2.320 | 1.00002 | 321.7 | 913.3 |
| ss / bcs | 2.060 | 2.060 | 1.00000 | 314.8 | 840.2 |
| ss / wcs | 2.582 | 2.582 | 1.00003 | 327.6 | 986.0 |

Reading: the fine step is the same within a corner to 1 part in 10⁴, and
every boundary step is the fine step to within 3 parts in 10⁵ at all nine
corners. The step is set by the unit against its node's own junction and
allowance, which no longer differ between cells. The step varies 2.06 to
2.60 fF across the capacitor corners (the MIM area) and 0.3 % across the MOS
corners (the junction). This is a small-signal estimate at one bias point,
not the transient verdict.

## Local single-point probe (code 128, 25 °C, 1.2 V)

One `klt sim --backend local` of three units on the dispatch worker
(`probe.json`). It shows the bench runs and oscillates with 511 switches;
it is not a sweep and grades nothing.

| Corner (MOS / R / C) | Sections | f (MHz) | 1/3 VDD check | Runtime | Status |
|---|---|---|---|---|---|
| tt-typ-typ | `mos_tt / res_typ / cap_typ` | 15.8418 | 15.8442 | 209 s | pass |
| ff-bcs-bcs | `mos_ff / res_bcs / cap_bcs` | 18.5581 | 18.5605 | 227 s | pass |
| ss-wcs-wcs | `mos_ss / res_wcs / cap_wcs` | 13.6603 | 13.6618 | 254 s | pass |

f is from the 2/3 VDD rising crossings, 20 periods (crossings 10 to 30),
0.1 ns maximum step, `reltol` 1e-4; the 1/3 VDD crossings agree to within
0.03 %. `vc` swings 0.37 to 0.83 V. The operating point needed dynamic gmin
stepping to converge (the latch starts metastable), recorded as
`dc_homotopy_recovery`; no other diagnostic.

Reading, by arithmetic with the AC steps: the typical corner's period is
63.1 ns at code 128 and each code adds 0.129 ns there, so it calibrates near
code 123; the fastest corner (18.56 MHz, 0.103 ns per code) near 211; the
slowest (13.66 MHz, 0.157 ns per code) near 60. That is inside codes 1 to
254 with 44 or more to spare. The step is 0.20 % of the period at code 128
typical, about 0.25 % at code 0 of the fastest corner and 0.17 % at code 255
of the slowest. The sweep is what shows it.

## Fleet runs submitted, not completed

Submitted through `klt sim --batch-set sweep.request.json sweep_refined.request.json
--wait-for-capacity 600 --max-units-per-job 96 --max-in-flight 10` on the
dispatch worker. All 16 shards were accepted by the bucket; none had been
given an instance when this was written (the fleet refused first on
`batch_concurrency_cap` / `instance_cap`, then on `batch_no_capacity` /
`shared_vcpu_budget`; the submit kept waiting with its retry passes).

| Request | Units | Jobs | State when written |
|---|---|---|---|
| `sweep` (every code 0 to 255, three corners, 0.1 ns, `reltol` 1e-4) | 768 | `klt-sim-33fbe28bd100 klt-sim-33f70fa08e98 klt-sim-42d843a1a603 klt-sim-6478bf59f445 klt-sim-661e662f9d37 klt-sim-7c57e092556d klt-sim-8ee2f929d1eb klt-sim-ba547cbf2641` | pending, no capacity |
| `sweep_refined` (the same units, 0.05 ns, `reltol` 1e-5, timeout 2400 s) | 768 | `klt-sim-072b4d897105 klt-sim-74e1eedca1fc klt-sim-7716615471a5 klt-sim-922a8e61aeee klt-sim-9f33d079e22e klt-sim-c89d76e3eb6b klt-sim-dba04f4c376a klt-sim-f900b457fca4` | pending, no capacity |

The shard maps are in the submitting run's directory
(`sim/trim-bank/_build/work/<name>/batch-shards.json`, not committed); a
later builder re-attaches with `klt sim <request> --attach <that map>` from
that directory, or resubmits the two requests.

The fleet jobs of record `20261229-052100-097aa6a` (the one-switch-per-block
bank) did run, at 04:48 to 04:54 UTC on 2026-12-29, each in about 220 s.
They were not collected: the shard map was in the previous builder's run
directory on another host, and `klt sim --attach <job>` refuses a lone shard
without it. Their results would describe the superseded bank.

Not submitted, because they read the sweep's results first: the 45-corner
calibration windows, the supply runs with real against ideal switches, and
the Monte Carlo at the segment boundary (`make_requests.py cal`, `hold`).

## What this record does not show

- Any transient step between adjacent codes; monotonicity; the step against
  0.5 %. The AC probe estimates it; the sweep is the verdict.
- Any calibrated code, residual or spare code (the codes above are
  arithmetic from one point per corner).
- The switches' share of the supply error.
- Local mismatch at a segment boundary.
- The verdict under tighter solver settings.

The next record reads the `sweep`, `sweep_refined`, `cal`, `supply_*` and
`mc_*` reports with `sim/trim-bank/analyze.py` and supersedes nothing here.
