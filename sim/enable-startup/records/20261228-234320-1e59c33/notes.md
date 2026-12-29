# Reading this record

Schematic stage, stand-in core, `res_typ` / `cap_typ`. Written after the
grading; `record.md` and `points.json` hold what was graded.

## What the graded table does not pass

| Point (MOS, °C, V) | Run | What failed |
|---|---|---|
| ff, 27, 1.2 | start, s0 | runt pulse in one short-disable segment; startup 628 ns there |
| ff, 27, 1.32 | start, s0 | runt and double-width pulses; non-start after the long disable |
| sf, −40, 1.32 | start, s0 | runt pulses; non-start in a short-disable segment |
| sf, −40, 1.32 | ramp, s0 | last 10 cycles not all good |

Totals: startup 44 of 45 (long) and 177 of 180 (short); short-pulse 220 of 225.
The duty minimum of 22.74 % comes from these points.

## Why we think the three start failures are solver artefacts

In the `ff`, 27 °C, 1.32 V trace, the latch node `qb` rises while `q` is still
high, which its NOR gate cannot do, and the nodes ring from sample to sample at
the 0.25 ns step. All three `start` points, rerun with a finer step under
trapezoidal and Gear integration, pass all five segments with duty 50.0 % (last
table of `record.md`). The graded rows are left as they were run.

This is a diagnosis of three points, not a proof for the grid: the other
points were run at 0.25 ns only, and a solver fault that did not produce a
visible runt would not have been noticed. The repeat on the #4 core should use
a maximum step of 0.1 ns or less from the start.

The `ramp` failure at `sf`, −40 °C, 1.32 V was **not** resolved: local reruns at
0.05 ns (trapezoidal) and 0.1 ns (Gear) both hit their time limits. The bias
nodes there had come up
(`nbias` 0.45 V), so the failure is in the oscillation rule, not in bias
startup.

## The negative control is uninformative

With the startup injector removed, the bias still comes up after the supply
ramp. The one `noinj` point graded not oscillating (`ff`, 27 °C, 1.32 V,
setting s0) has `pbias` and `nbias` at the same levels as with the injector.
So these runs show the bias leaving zero current without an imposed initial
condition, but do **not** show that the injector is what makes it do so.
A slower ramp, or a leakage-only start, would be needed to test that.

## Other limits

- Disabling while the output is high cuts that pulse, down to 1.2 ns here.
  Record 0006 leaves it outside the short-pulse check.
- Standby at `ff`, 125 °C, 1.32 V is 1.80 µA and at `tt`, 27 °C, 1.2 V is
  11.5 nA, for the whole block including the stand-in core.
