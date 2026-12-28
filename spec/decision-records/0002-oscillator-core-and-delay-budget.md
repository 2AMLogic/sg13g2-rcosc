# 0002 — Oscillator core: ratiometric two-comparator RC relaxation, sized so the comparator latency stays a minority of the period

- **Status**: proposed
- **Date**: 2026-12-28
- **Decided by**: Builder agent, issue #4
- **Process record** (no spec row or bound is changed; the supply-current
  and accuracy rows of the target specification are `OPEN` and this record
  supplies measurements for them, not bounds).

## Context

The period of an RC relaxation oscillator is the RC time plus the
comparator and logic delay. The delay changes with supply, temperature and
process, and one trim code cannot follow it. On the gf180 sibling the
comparator and latch delay carried 62 to 82 % of the period's supply span
(gf180-rcosc records 0016 and 0017), and its extracted oscillator ran 18.8 to
36.9 % slow at a fixed code (record 0023). This record chooses the core for
SG13G2 at 1.2 V, sizes it, and measures how much of the period and of the
supply span the delay is responsible for. Supply and frequency are the draft
README values (1.2 V ± 10 %, 16.0 MHz at the output, no divide-by-two);
issue #1's specification (PR #10) was still open and ratifies rows 1 to 4
only.

## Cores compared

| | A. Two comparators, resistor-divider thresholds (chosen) | B. CMOS Schmitt-trigger RC core | C. One comparator, switched reference |
|---|---|---|---|
| Thresholds | `vh = 2/3 VDD`, `vl = 1/3 VDD` from three equal `rhigh` segments: exactly ratiometric (DC-swept, ratio 2.000001 at 1.0 to 1.4 V) | Trip points set by device ratios and `Vth`; `Vth` does not scale with VDD | Ratiometric (same divider, two taps) |
| Delay per crossing | One comparator latency plus latch and drive: 1.3 to 3.0 ns (high), 2.5 to 4.6 ns (low), measured below | Gate delays only, a few 100 ps (estimated: two minimum-length inverters at 1.2 V) | One comparator latency, the same as A but the pair works at both 0.4 V and 0.8 V common mode, so one side is starved or a rail-to-rail pair is needed |
| Delay's share of the period | 7.3 to 11.4 % over the 41 measured grid points | under 1 % (estimated) | 7 to 11 % (estimated from A) |
| Supply error at fixed RC, from the thresholds | none by construction (the measured residue is the comparators' static offset, below) | estimated −10 % / +12 % over 1.08 to 1.32 V for a ±0.1 V hysteresis window: the trip-point slope of a 6T trigger was DC-simulated at 0.47 V per V of supply (0.590 / 0.645 / 0.703 V at 1.08 / 1.20 / 1.32 V), and the two log terms of the RC time move with the window-to-supply ratio | none by construction |
| Supply current | 44 to 109 µA over the grid (58 µA at tt, 27 °C, 1.2 V), of which 42 µA is DC: two 10 µA tails, two 10 µA bias branches, 1.7 µA divider | estimated 15 to 25 µA: the RC path (about 8 µA) and the trigger's switching | estimated 35 to 50 µA: one tail, one bias branch, divider, RC path |
| Complexity | 4 cells, 39 device instances in the netlist (bias 4, divider 5, comparators 7 + 5, latch 8, drive 4, R and C 2, buffer 4) | 1 trigger (6 to 8 devices), 1 buffer, R, C | 1 comparator, 1 reference switch (2 transmission gates), 1 latch, drive: about 25 devices |
| Meets "delay small, constant or self-cancelling"? | small: yes; constant: no (it falls 1.4× from 1.08 V to 1.32 V) | small enough to be negligible; but the thresholds are not ratiometric, which is a larger error than the delay it avoids | same delay as A with a worse input stage |

Figures are simulated where the table says "measured" or "DC-simulated";
everything marked estimated is arithmetic from the simulated figures or
from the device counts, not a simulation of that core.

## Decision

**Core A**: a 555-type ratiometric RC relaxation core on `sg13_lv` devices
(`design/rcosc_core.spice`, sha256 `e99c15a3…`, netlisted from
`design/rcosc_core.sch` through `klt netlist --block`).

- The timing node `cap` charges toward VDD and discharges toward ground
  through `R_tim` (rppd 0.5 × 78 µm, 39.8 kOhm) from a push-pull drive
  (8n/16p, 0.13 µm) whose on-resistance is an estimated 0.2 to 0.5 % of
  `R_tim` at the 10 µA the node draws (arithmetic from the devices' drive
  current; not probed). `C_tim` is a 1.0 pF `cap_cmim`.
- `rcosc_refdiv` gives `vh` and `vl`; each tap has a 2.4 pF MIM so the
  comparator's gate-to-source feedforward (the tail node follows the input)
  moves the tap by under 5 mV.
- `rcosc_cmp_n` (NMOS inputs, common mode 0.8 V) trips at `vh`;
  `rcosc_cmp_p` (PMOS inputs, common mode 0.4 V) trips at `vl`. The moving
  input is on the diode side of each mirror load, so the output responds to
  both directions of approach. This is the orientation gf180-rcosc record
  0017 found fastest and sky130-rcosc uses.
- A NAND latch holds the direction; its set input is the low comparator's
  first-stage output directly, its reset the high comparator's inverter.
- The moving input on the diode side means the output is pulled to the rail
  only when the diode-side device wins; the other direction leaves the
  first-stage output tracking the tail node. The latch therefore releases
  within 10 mV of the static trip point (measured: `oa` = 0.55 V when `cap`
  crosses `vh`, the latch releases 1.3 ns later at `cap` = `vh` + 11 mV).

**Why A**: it is the only core whose thresholds are ratiometric by
construction and whose delay is a measured minority of the period. B's
delay is smaller still, but its thresholds carry an estimated −10 %/+12 %
supply error, four times A's measured span; C saves a comparator but keeps
A's delay and adds a starved input side or a rail-to-rail pair.

## Sizing and the parasitic allowance

| Step | `R_tim` | timing-node allowance | f at tt, 27 °C, 1.2 V | record |
|---|---|---|---|---|
| sized with the allowance | 0.5 × 70 µm | 150 fF (estimate: 15 % of `C_tim`, the sibling's 18.8 to 36.9 % post-extraction slow-down halved) | 15.79 MHz | `sim/core-period-split/runs/20261228T214800Z-local`, deck `allowance-70um…` |
| extraction replaces the allowance | 0.5 × 78 µm | 15.31 fF, extracted (`layout/timing_node/`), plus 33 Ohm series | 16.00 MHz (local, 15.31 fF); the 45-point fleet job `klt-sim-e948476c6dd6` carried 14.44 fF from the first, 69 µm-body extraction and reads 16.01 MHz at this point — under 0.1 % apart | local record `20261228-2148-local-probes`, fleet record `20261228-2141-fleet-extracted` |

The allowance was an estimate before extraction; the extracted interconnect
capacitance of the timing node is 15.3 fF (14.4 fF of it the Metal1 run),
so the first sizing ran 12 % slow once the allowance was removed, and
`R_tim` was re-centred from 70 to 78 µm. The switch and comparator-input
capacitances are in the device models of the schematic simulation and are
not part of the allowance; the extracted junction areas of the input
devices (2 µm² each) are within 1.5× of the model defaults. The trim bank
(issue #5) is not in this core; its node capacitance will be added to the
extraction when it exists.

**Tolerance on "near 16 MHz"**: ±5 % at tt, 27 °C, 1.2 V, a sizing centre
for the trim, not a specification row. Measured 16.00 MHz with the
extracted capacitance (15.35 / 16.00 / 16.66 MHz at 1.08 / 1.20 / 1.32 V).
No figure here is a ratified accuracy.

## Period split — method

Measured by `sim/core-period-split/` on the batch fleet (41 of 45 points;
see "Gaps"). For each point the deck:

1. sweeps a replica core's timing node in DC and reads the static trip
   points `vtrip_h` and `vtrip_l`: the timing-node voltage at which the
   replica's latch releases, so the comparators' offset is in the RC time,
   not in the delay;
2. runs 1.2 µs of transient from the operating point, with the allowance
   or the extracted capacitance on `cap`, a 20 fF load on `out`, 0.05 ns
   maximum timestep and ngspice's default tolerances;
3. takes cycle 8: RC time = (`cap` rising through `vtrip_h` − drive rise) +
   (`cap` falling through `vtrip_l` − drive fall); delay = (drive fall −
   `vtrip_h` crossing) + (next drive rise − `vtrip_l` crossing). The
   period is the mean of cycles 8 to 11.

The two parts telescope to the single-cycle period exactly, so the
`residual` column of the records (single-cycle period − RC time − delay) is
0.00 ps by construction and checks nothing. The numerical scatter is the
four-cycle mean period minus the single-cycle split (`period` − RC time −
delay in the records' tables): −2.3 to +9.0 ps over the 41 points, worst at
fs/27 °C/1.32 V, against a declared limit of 100 ps. Supply current is the mean of
`i(vdd)` over cycles 8 to 11, replica excluded (it has its own source).

## Results (schematic netlist, PDK 0.3.0, ngspice 47, R and C typical)

Full table: `sim/core-period-split/records/20261228-2141-fleet-extracted.md`.

| | 1.08 V | 1.20 V | 1.32 V |
|---|---|---|---|
| tt, 27 °C: f | 15.357 MHz | 16.014 MHz | 16.678 MHz |
| period | 65.12 ns | 62.44 ns | 59.96 ns |
| RC time | 58.29 ns | 56.69 ns | 55.04 ns |
| delay (high + low) | 6.83 ns (10.5 %) | 5.75 ns (9.2 %) | 4.91 ns (8.2 %) |
| I_VDD | 47.8 µA | 58.1 µA | 70.2 µA |

**Supply span at fixed code** (frequency relative to 1.20 V, 27 °C):
tt −4.1 %/+4.1 %, sf −3.6 %/+3.2 %, ff −5.3 %/+6.4 %; at 125 °C every
corner widens (ff −8.0 %/+8.8 %, tt −6.9 %/+7.4 %). **Temperature span at
1.20 V**: tt −1.0 %/+11.2 %, ff −4.4 %/+22.2 %, ss +0.1 %/+3.7 %.
**Process spread at 27 °C, 1.20 V**: 15.30 (ss) to 17.22 (ff) MHz.
**Supply current** 44 to 109 µA over the grid, 58 µA at the nominal point,
with the conditions above (schematic, 20 fF on `out`, no trim bank).

**Each part's share of the supply span** (27 °C, 1.08 → 1.32 V): the delay
carries 37 % (tt), 22 % (ff), 42 % (sf), 18 % (fs), 29 % (ss) of the
period change directly, and the RC time the rest. The RC time's share is
not the timing network: `R_tim` and the divider are linear (DC-swept, no
voltage coefficient), and the RC time changes only because the
comparators' **static trip points move relative to the taps**. Measured
`vtrip_h − vh`: −1.0 mV at tt/27 °C/1.08 V, −8.7 mV at 1.20 V, −17.4 mV at
1.32 V, −50.2 mV at tt/125 °C/1.20 V, −126.6 mV at ff/125 °C/1.32 V (the
closest to the tap anywhere on the grid is +0.3 mV, at sf/−40 °C/1.08 V
and ss/−40 °C/1.20 V); `vtrip_l − vl` stays at +8.7 to +25.3 mV. The static window is 0.98 of the tap window at ss/−40 °C and
0.66 at ff/125 °C/1.32 V, and the two log terms shorten the RC time with
it: that is the temperature span above, and the low comparator's delay is
the larger half of the latency (3.6 against 2.1 ns at the nominal point).

So the chosen core makes the delay **small** (7 to 11 % of the period) and
the timing network **ratiometric**, but does not make the comparator
**constant**: its static offset, not its latency, is the largest term in the
grid, and the latency's own supply share is 18 to 44 %. With the delay paid
again through the overshoot and undershoot it leaves on the timing node
(first order, half each), the latency accounts for roughly 30 to 65 % of
the supply span at 27 °C (estimated from the measured delay; not measured
separately).

## Numerical check

Declared limit before the comparison: 0.1 % of the period (one fifth of
the draft's 0.5 % trim step). The comparison deck halves the maximum
timestep (0.025 ns) and tightens `reltol` to 1e-4, `abstol` to 1e-13 and
`chgtol` to 1e-15, same window (cycles 8 to 11 of 1.2 µs). Allowance deck,
tt, 27 °C, 1.08 / 1.20 / 1.32 V: 72.759 → 72.755 ns (−0.005 %), 69.881 →
69.877 ns (−0.006 %), 67.171 → 67.172 ns (+0.001 %); the delay moves by at
most 5 ps (`sim/core-period-split/records/20261228-2148-local-probes.md`;
the refined decks ran as fleet job `klt-sim-d8e3d711a04f`, 3 of 3 units,
and reproduce a local run of the nominal deck to six digits). The nominal
pair was run locally before the limit was written down; the 1.08 and
1.32 V pairs and the fleet copies after it.

## Gaps and consequences

- 4 of 45 points did not simulate: ss and fs at 1.08 V and −40 and 27 °C
  fail at the operating point ("timestep too small, node `xdut.nb`", gmin
  and source stepping exhausted) on the fleet and locally; `.nodeset` and
  `itl1`/`itl6` 500/200 let the transient run at ss/27 °C/1.08 V (68.3 ns,
  42.7 µA, local probe) but not the trip-point sweep. A start-state
  discipline (`options.nodeset`, or an initial-condition start) is needed
  before those four are recorded; no figure is quoted for them.
- The allowance deck (150 fF) was run at tt/27 °C at the three supplies
  only (14.31 MHz at 1.2 V with the 78 µm resistor, 72.76 / 69.88 / 67.17 ns);
  the 45-point campaign used the extracted capacitance read from the first
  (69 µm-body) extraction, 14.44 fF; the committed 78 µm layout re-extracts
  at 15.31 fF, 0.9 fF more, under 0.1 % on the period (the local pair at
  15.31 fF reads 15.35 / 16.00 / 16.66 MHz against the fleet's 15.36 /
  16.01 / 16.68 MHz at tt/27 °C). The allowance deck's own grid was submitted twice (fleet jobs `klt-sim-01d7805c1f1f`,
  `klt-sim-d4ce22494eca`, `klt-sim-ca8e2fb96ece`) and refused each time for
  capacity (`batch_no_capacity`, 1024-vCPU shared budget) over the 600 s
  wait; it was not run locally and is not recorded.
- The extraction is a hand-drawn timing-node cell, not DRC-clean and not
  the core's layout; it gives the interconnect capacitance of one routing
  of the node (15.3 fF) and the extracted devices' areas, nothing more.
- Follow-up (not in this record): a second stage whose trip point tracks
  the first stage's balance level (replica-referenced, or a latching
  comparator) to remove the static offset; until then the frequency error
  with a held code is dominated by that offset, and issue #1 should read
  the spans above as the current core's, not as bounds.
- Extracted-vs-schematic: 15.3 fF of interconnect on a 1.07 pF node is
  1.4 %; the sibling's 30 % slow-down came from a timing network an order
  of magnitude smaller. The allowance for later sizings is the extracted
  value until a full-core extraction replaces it.

## Alternatives considered

- **Core B (Schmitt trigger)**: rejected; its non-ratiometric thresholds
  cost an estimated −10 %/+12 % over supply, more than the delay it saves.
- **Core C (one comparator, switched reference)**: rejected; same latency
  as A, one starved input side, and a reference switch whose on-resistance
  sits in series with the comparator gate.
- **Cascode or long-channel first stage for more gain**: the tail node of
  the high comparator follows the input up to 0.55 V at 1.2 V, so a
  telescopic cascode has no headroom; not simulated.
- **A PMOS-heavy or NMOS-heavy second inverter to track the balance
  level**: measured at tt/27 °C; the latency's supply slope flattens only
  by moving the trip point further from the balance level, which lengthens
  the latency; rejected.
- **Quoting the tap-crossing split**: the taps are crossed 7 to 127 mV
  after the static trip, so a split at the tap crossing hides the offset in
  the delay; rejected in favour of the replica trip point.
