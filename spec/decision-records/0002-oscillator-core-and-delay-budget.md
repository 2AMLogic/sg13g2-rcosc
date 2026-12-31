# 0002 — Oscillator core: ratiometric two-comparator RC relaxation, sized so the comparator latency stays a minority of the period

- **Status**: proposed
- **Date**: 2026-12-28
- **Decided by**: Builder agent, issue #4
- **Process record** (no spec row or bound is changed; the supply-current
  and accuracy rows were `OPEN` at the time of the study and this record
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
issue #1's specification (PR #10) was still open at the time of the study.
See the [target specification](../target-spec.md) for current row statuses.

## Cores compared

| | A. Two comparators, resistor-divider thresholds (chosen) | B. CMOS Schmitt-trigger RC core | C. One comparator, switched reference |
|---|---|---|---|
| Thresholds | `vh = 2/3 VDD`, `vl = 1/3 VDD` from three equal `rhigh` segments: exactly ratiometric (DC-swept, ratio 2.000001 at 1.0 to 1.4 V) | Trip points set by device ratios and `Vth`; `Vth` does not scale with VDD | Ratiometric (same divider, two taps) |
| Delay per crossing | One comparator latency plus latch and drive: 1.3 to 3.0 ns (high), 2.5 to 4.6 ns (low), measured below | Gate delays only, a few 100 ps (estimated: two minimum-length inverters at 1.2 V) | One comparator latency, the same as A but the pair works at both 0.4 V and 0.8 V common mode, so one side is starved or a rail-to-rail pair is needed |
| Delay's share of the period | 7.4 to 12.0 % over the 45 grid points | under 1 % (estimated) | 7 to 11 % (estimated from A) |
| Supply error at fixed RC, from the thresholds | zero for ideal switching at the divider taps. The measured trip points move relative to those taps (see Results). | estimated −10 % / +12 % over 1.08 to 1.32 V for a ±0.1 V hysteresis window: the trip-point slope of a 6T trigger was DC-simulated at 0.47 V per V of supply (0.590 / 0.645 / 0.703 V at 1.08 / 1.20 / 1.32 V), and the two log terms of the RC time move with the window-to-supply ratio | zero for ideal switching at the divider taps |
| Supply current | 40 to 109 µA over the grid (58 µA at tt, 27 °C, 1.2 V), of which 42 µA is DC: two 10 µA tails, two 10 µA bias branches, 1.7 µA divider | estimated 15 to 25 µA: the RC path (about 8 µA) and the trigger's switching | estimated 35 to 50 µA: one tail, one bias branch, divider, RC path |
| Complexity | 4 cells, 39 device instances in the netlist (bias 4, divider 5, comparators 7 + 5, latch 8, drive 4, R and C 2, buffer 4) | 1 trigger (6 to 8 devices), 1 buffer, R, C | 1 comparator, 1 reference switch (2 transmission gates), 1 latch, drive: about 25 devices |
| Meets "delay small, constant or self-cancelling"? | small: yes; constant: no (it falls 1.4× from 1.08 V to 1.32 V) | small enough to be negligible; but the thresholds are not ratiometric, which is a larger error than the delay it avoids | same delay as A with a worse input stage |

Figures are simulated where the table says "measured" or "DC-simulated";
everything marked estimated is arithmetic from the simulated figures or
from the device counts, not a simulation of that core.

## Decision

**Core A**: a 555-type ratiometric RC relaxation core on `sg13_lv` devices
(`design/rcosc_core.spice`, sha256 `e99c15a3…`, netlisted from
`design/rcosc_core.sch` through `klt netlist --block`; the committed file is
  now `8952569f…`, the same circuit with repository-relative path comments
  and the internal bias cell renamed to `rcosc_core_bias`).

- The timing node `cap` charges toward VDD and discharges toward ground
  through `R_tim` (rppd 0.5 × 78 µm, 39.8 kOhm) from a push-pull drive
  (8n/16p, 0.13 µm) whose on-resistance is an estimated 0.2 to 0.5 % of
  `R_tim` at the 10 µA the node draws (arithmetic from the devices' drive
  current; not probed). `C_tim` is a 1.0 pF `cap_cmim`.
- `rcosc_refdiv` gives `vh` and `vl`; each tap has a 2.4 pF MIM so the
  comparator's gate-to-source feedforward (the tail node follows the input)
  moves the tap by under 5 mV.
- `rcosc_cmp_n` (NMOS inputs, common mode 0.8 V) uses `vh` as its reference.
  `rcosc_cmp_p` (PMOS inputs, common mode 0.4 V) uses `vl`. The moving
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

**Why A**: it is the only core whose reference voltages are ratiometric by
construction and whose delay is a measured minority of the period. B's
delay is smaller still, but its thresholds carry an estimated −10 %/+12 %
supply error, four times A's measured span; C saves a comparator but keeps
A's delay and adds a starved input side or a rail-to-rail pair.

## Sizing and the parasitic allowance

| Step | `R_tim` | timing-node allowance | f at tt, 27 °C, 1.2 V | record |
|---|---|---|---|---|
| sized with the allowance | 0.5 × 70 µm | 150 fF (estimate: 15 % of `C_tim`, the sibling's 18.8 to 36.9 % post-extraction slow-down halved) | 15.79 MHz | `sim/core-period-split/runs/20261228T214800Z-local`, deck `allowance-70um…` |
| extraction replaces the allowance | 0.5 × 78 µm | 17.37 fF, extracted (`layout/timing_node/`) | **15.97 MHz** at 1.2 V (local, one point) | `sim/core-period-split/runs/20261228T235315Z-local-17ff` |

The extraction gives 17.37 fF and 33.8 Ohm in series. **The simulations
include the capacitance only**; the series resistance (under 0.1 % of
`R_tim`) is not in any deck. An earlier extraction (15.31 fF) had the MIM
top plate disconnected from `cap`; the figures that used it or its
predecessor (14.44 fF) remain below and in the records as evidence, each
about 0.3 % fast against 17.37 fF at the nominal point (16.015 MHz at
14.44 fF, 15.973 MHz at 17.37 fF). At tt, 27 °C and 1.2 V with typical
R and C, holding `R_tim` at 70 µm and reducing `cpar` from 150 to 17.37 fF
raises the simulated frequency from 15.79 to 17.62 MHz (+11.5 %).
Lengthening `R_tim` to 78 µm at 17.37 fF brings it back to 15.97 MHz.
The switch and comparator-input capacitances are in the device models of
the schematic simulation and are not part of the allowance. The trim bank
(issue #5) is not in this core.

**Tolerance on "near 16 MHz"**: ±5 % at tt, 27 °C, 1.2 V, a sizing centre
for the trim, not a specification row. Simulated 15.97 MHz with 17.37 fF
(schematic core, R and C typical). No figure here is a ratified accuracy.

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

The two parts sum to the selected cycle's period. To check how well that
cycle represents the four-cycle mean, the analyzer subtracts the split
from the mean and flags an absolute residual above 100 ps. At cycle 8 the
signed residual ranges from −2.3 to +9.0 ps over the 41 measured points,
with the largest magnitude at fs/27 °C/1.32 V. The December 28 records
used the single-cycle period for their original `residual` column, giving
0.00 ps by construction. Supply current is the mean of
`i(vdd)` over cycles 8 to 11, replica excluded (it has its own source).

## Results at 17.37 fF, all 45 points (the current figures)

Schematic netlist `8952569f…` plus 17.37 fF extracted capacitance on `cap`,
PDK 0.3.0, ngspice 47, MOS corners ff/fs/tt/sf/ss, **R and C corner
`res_typ` / `cap_typ`** at every point, -40 / 27 / 125 °C, 1.08 / 1.20 /
1.32 V, no trim bank. Record:
`sim/core-period-split/records/20261229-1425-fleet-ramp-17ff.md`.

**Method change (solver aid)**: a free-running oscillator has no stable DC
operating point, and ss and fs at 1.08 V, -40 and 27 °C do not simulate from
one. All 45 points here start from a supply ramp (0 V to VDD in 100 ns,
`uic`), with crossings counted from 5 µs; trip points come from the replica
alone. No `.nodeset`, iteration limits or tolerance changes. Cycle 8 and the
100 ps residual limit are as above (residuals -7.5 to +7.5 ps).

**The four formerly missing points operate**: each starts from the supply
ramp and oscillates, so no core limitation is recorded for them.

| point (1.08 V) | f (MHz) | RC time (ns) | delay (ns) | I_VDD (µA) |
|---|---|---|---|---|
| ss, -40 °C | 14.609 | 60.23 | 8.22 | 40.3 |
| ss, 27 °C | 14.604 | 60.31 | 8.16 | 42.7 |
| fs, -40 °C | 15.215 | 58.74 | 6.98 | 45.6 |
| fs, 27 °C | 15.420 | 58.03 | 6.83 | 48.5 |

**Ramp against operating-point start** (limit 0.1 % of the period): in the
same late window they differ by 0.006 % (ff/125 °C/1.32 V) and 0.004 %
(tt/27 °C/1.20 V). Read at cycle 8, as the earlier method does, the
operating-point start is not settled and differs by +0.124 % at
ff/125 °C/1.32 V (+0.008 % at tt, -0.005 % at ss/125 °C/1.08 V). Halving the
step and tightening tolerances at the four new points moves the period by
under 0.008 %. These comparisons are local single-point runs or, for the
halved step, fleet runs; the fleet refused the full operating-point-start
grid for capacity, so the settled-window comparison covers two points.

**Each part's share of the supply span** (delay change over period change,
1.08 → 1.32 V; R and C `res_typ` / `cap_typ`; the RC time carries the rest):

| T | ff | fs | tt | sf | ss |
|---|---|---|---|---|---|
| −40 °C | 38 % | 42 % | 45 % | 44 % | 48 % |
| 27 °C | 21 % | 26 % | 37 % | 42 % | 45 % |
| 125 °C | 15 % | 18 % | 19 % | 26 % | 29 % |

Frequency range over supply relative to 1.20 V (1.08 / 1.32 V), same corner
and temperature: smallest at sf/27 °C (-3.6 / +3.2 %) and sf/-40 °C
(-3.6 / +2.9 %), largest at fs/125 °C (-8.6 / +8.6 %) and ff/125 °C
(-8.0 / +8.8 %). Delay is 7.4 to 12.0 % of the period, supply current 40 to
109 µA, and `vtrip_h - vh` lies between -127 and +5 mV.

## Results at 14.44 fF, 41 points (first campaign, superseded above)

Full table: `sim/core-period-split/records/20261228-2141-fleet-extracted.md`.
All figures in this section carry **14.44 fF** on the timing node, not the
corrected 17.37 fF, and 41 of 45 points.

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

**Each part's share of the supply span** (delay change over period change,
1.08 → 1.32 V, same corner and temperature at both ends):

| T | ff | fs | tt | sf | ss |
|---|---|---|---|---|---|
| −40 °C | 38 % | unavailable | 44 % | 44 % | unavailable |
| 27 °C | 22 % | unavailable | 37 % | 42 % | unavailable |
| 125 °C | 15 % | 18 % | 19 % | 26 % | 29 % |

The RC time carries the rest. The four unavailable spans lack their 1.08 V
point (see "Gaps"). The RC time's change is not from the values of `R_tim`
or the divider, which are linear (DC-swept, no voltage coefficient). Each RC
interval starts at a drive edge, so it includes both of these, and this
record does not separate them:

- where the comparators' **static trip points** sit relative to the taps
  (measured in DC, below);
- where the timing node starts, after the previous crossing's overshoot or
  undershoot, which the delay causes. At tt/27 °C the high overshoot past
  `vtrip_h` (`vcap_max − vtrip_h`) falls from 22.0 to 17.8 mV and the low
  undershoot from 35.7 to 34.1 mV between 1.08 and 1.32 V.

Measured
`vtrip_h − vh`: −1.0 mV at tt/27 °C/1.08 V, −8.7 mV at 1.20 V, −17.4 mV at
1.32 V, −50.2 mV at tt/125 °C/1.20 V, −126.6 mV at ff/125 °C/1.32 V (the
closest to the tap anywhere on the grid is +0.3 mV, at sf/−40 °C/1.08 V
and ss/−40 °C/1.20 V); `vtrip_l − vl` stays at +8.7 to +25.3 mV. The static window is 0.98 of the tap window at ss/−40 °C and
0.66 at ff/125 °C/1.32 V, and the two log terms shorten the RC time with
it, in the direction of the temperature span above (the share of that span
it accounts for was not measured). The low comparator's delay is
the larger half of the latency (3.6 against 2.1 ns at the nominal point).

So the chosen core makes the delay **small** (7 to 11 % of the period) and
the timing network **ratiometric**, but does not make the comparator
**constant**. The latency's direct supply share is 15 to 48 % over the 15
corner and temperature spans (17.37 fF table above); the rest is in the RC time. The
static trip points move by tens of mV over the grid and are taken to be the
largest contributor, but that is an inference: no run isolates them from the
delay's overshoot and undershoot, which also act through the RC time, so the
latency's total share is larger than the direct one by an unmeasured amount.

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

- The four points missing from the first campaign (ss and fs at 1.08 V, -40
  and 27 °C) are covered by the 45-point ramp-start record above. The earlier
  17.37 fF job `klt-sim-141e6c6013c5` ended `failed` and is not used.
- The ramp is one rate (100 ns). This shows that the core starts from it at
  these points, not that it starts for every ramp rate or from every state;
  startup is not characterized here.
- The allowance deck (150 fF) was run at tt/27 °C at the three supplies
  only (14.31 MHz at 1.2 V with the 78 µm resistor, 72.76 / 69.88 / 67.17 ns);
  the 45-point campaign used the extracted capacitance read from the first
  (69 µm-body) extraction, 14.44 fF; the committed 78 µm layout re-extracts
  at 15.31 fF with the plate disconnected (the local pair at
  15.31 fF reads 15.35 / 16.00 / 16.66 MHz against the fleet's 15.36 /
  16.01 / 16.68 MHz at tt/27 °C). The allowance deck's own grid was submitted twice (fleet jobs `klt-sim-01d7805c1f1f`,
  `klt-sim-d4ce22494eca`, `klt-sim-ca8e2fb96ece`) and refused each time for
  capacity (`batch_no_capacity`, 1024-vCPU shared budget) over the 600 s
  wait; it was not run locally and is not recorded.
- The extraction is a hand-drawn timing-node cell, not DRC-clean and not
  the core's layout; it gives the interconnect capacitance of one routing
  of the node (17.4 fF) and the extracted devices' areas, nothing more.
- Follow-up (not in this record): a second stage whose trip point tracks
  the first stage's balance level (replica-referenced, or a latching
  comparator) to remove the static offset, preceded by a run that separates
  the offset's share from the overshoot's; until then issue #1 should read
  the spans above as the current core's, not as bounds.
- Extracted-vs-schematic: 17.4 fF of interconnect on a 1.07 pF node is
  1.6 %; the sibling's 30 % slow-down came from a timing network an order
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
