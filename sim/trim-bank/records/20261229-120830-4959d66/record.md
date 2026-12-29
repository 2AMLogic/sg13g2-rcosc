# Record 20261229-120830-4959d66: trim bank, corrections to the AC probe and the collect commands

Schematic stage, **ideal-comparator bench** (record 0005). This record
corrects statements in records `20261229-095348-0a1562c` and
`20261229-110300-0a1562c`; both stay as written. No transient step, span,
supply or mismatch verdict is claimed.

## The nine-corner AC table was taken at 27 °C, not 25 °C

The deck of record `20261229-095348-0a1562c` set no temperature, so ngspice
used its 27 °C default. Its `ac_step.json` and table are 27 °C results.
`ac_step.py` now sets `.temp 25`.

## Measured at 25 °C: tt / cap_typ only

One local ngspice-47 run (a single corner), 1.2 V, 0.6 V on `vc`, 16 MHz,
with the trim-node allowances. It samples `b-2`, `b-1`, `b`, `b+1` at all 15
segment boundaries, plus codes 0, 1, 2, 254 and 255 (65 codes),
printed to 12 digits. Data in `ac_step.json` here.

| Measure | Value |
|---|---|
| Fine step (mean of 33) | 2.326687 fF |
| Worst `abs(boundary / fine - 1)` | 3.1e-11 (at code 112) |
| C at code 0 / 16 / 255 | 318.3738 / 355.6008 / 911.6791 fF |

| File | SHA-256 |
|---|---|
| `design/netlist/rcosc_trim.spice` | `c550874766e6aeab943c74cbbf9090756fd5cf27bc3a630b1de87245bf6e082b` |
| `sim/trim-bank/ac_step.py` at `4959d66` | `88480a2cdcbfb5608fd75022e52485b1f7f896c8dfb791f3dc809fe9b8c63e41` |

**The 15-corner probe did not run.** It was submitted as one deck-list job
(`klt-sim-750e27f43d2f`, MOS tt, ff, ss, fs, sf against three capacitor
corners, 25 °C) and the fleet refused it for the whole 600 s wait
(`batch_no_capacity`, `shared_vcpu_budget`). There is no 25 °C result at the
other eight corners of the earlier table, and no result at all for fs or sf.

## The 27 °C table, regraded two-sided

The old grade took the largest ratio, which hides a short step. As
`abs(boundary / fine - 1)` over the archived nine-corner data, the worst is
4.29e-5 (ff / typ, 79 → 80, ratio 0.999957), not "within 3e-5". That data was
printed to 7 digits (1e-4 fF, about 4e-5 of a step), so deviations of this
size are at its resolution. It sampled `b-1`, `b`, `b+1` only: the fine step
below a boundary (`b-2` to `b-1`) was not sampled.

## The junction-loading increase is not the same at every code

Record `20261229-095348-0a1562c` says the bank shows 173 fF more than the
one-switch-per-block bank at every code. That is the code 0 figure
(318.4 - 145.4 fF). At code 16 it is 355.669 - 188.238 = 167.431 fF (that
record against `20261229-081902-69b3a34`, both 27 °C); it changes as coarse
blocks turn on.

## Collecting the fleet sweeps

The `--attach` commands in the two earlier records send both reports to one
`-o` (the second overwrites the first) or attach inside the append-only
record. Use the per-request directories in `sim/trim-bank/README.md`
("Collecting the sweeps from recorded shard maps"). Tried at about 11:51 UTC
on 2026-12-29: each request wrote its own `report.json` that
`analyze.load` reads; `sweep` had 96 of 768 units passing, `sweep_refined`
none, and both exited 4.
