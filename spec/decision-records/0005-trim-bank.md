# 0005 — Trim bank: a thermometer-coded capacitor bank switched to ground

Status: proposed
Date: 2026-12-29
Issue: #5
Classification: a design record with measurements. It changes no ratified
spec row: the trim-step and trim-range rows keep the draft README wording,
and this record supplies evidence for them at schematic stage. The span it
derives is offered to issue #1 for the range row.

Written after the design and the benches, while the fleet runs were in
flight; every number below is from the runs named, or is marked estimated.

## Decision

**Capacitor trim, fully thermometer-coded, switched to ground by NMOS.**

- Unit: one `cap_cmim`, 1.35 × 1.35 µm (2.7 fF at `cap_typ`), the smallest
  MIM above the DRC minimum (1.14 µm wide, 1.3 µm²) that keeps the largest
  step under 0.5 % at the fastest corner (sizing below).
- 511 units in 46 switches: 15 fine units, one switch each, and 31 coarse
  blocks of 16 units, one switch per block. 16 units per block is the block
  size that minimises switches for 256 codes (`512/B + B − 2`).
- Each unit hangs from the timing node `vc`; its other plate is the trim
  node, and one NMOS (0.5 × 0.13 µm) ties the trim node to ground. A closed
  switch adds the unit; an open one leaves the trim node floating, so by
  arithmetic the timing node sees about the switch's drain junction either
  way and the step is the unit.
- Code `N` closes the first `N` units: fine unit `j` at `N mod 16 > j`,
  block `k` at `N div 16 > k`. More code is more capacitance and a lower
  frequency. A 9-bit word addresses codes 0 to 511; a 256-code sweep
  (codes 0 to 255) is what the runs below cover, so this record sizes for
  256 codes and names the 9-bit headroom as unused.

Netlist `design/netlist/rcosc_trim.spice` (sha256 in the record under
`sim/trim-bank/records/`), ports `vc vss tc0..tc30 tf0..tf14`.

### Why capacitor, not resistor

The siblings' resistor banks failed because the switch is in series with
the trimmed element: gf180-rcosc records 0048 and 0049 found the switch
resistance and node capacitance setting the bit weights, and record 0037
found the bank switches, not parasitic C, carrying the supply error. The
arithmetic here is worse than on gf180: a 0.4 % step of a 40 kΩ timing
resistor is 160 Ω, far below any SG13G2 switch at 1.2 V (kΩ), so a
resistor segment could not be smaller than its own switch. With a
capacitor bank the switch sits in series with 2.7 fF, a 10 ps time constant
against a 60 ns period; by arithmetic the switch changes the step by under
0.1 % and its supply dependence by far less (the supply runs below are
made to measure it).

### Why thermometer, not binary

A binary bank steps backwards at a carry when the sum of the lower bits
 outweighs the next bit by less than the switch and parasitic error (both
siblings, every measured curve). A thermometer bank adds one identical unit
per code, so every step has the same sign by construction, and random
mismatch of the units changes a step's size, not its sign. The cost is 511
unit capacitors and a decoder; the decoder is not part of this record (the
runs drive the 46 thermometer lines from the code parameter).

The 15 fine units against a 16-unit block leave 15 segment boundaries
(code 16k − 1 → 16k) where 15 fine switches open as one block closes.
That step is `16·C_block/16 − 15·C_fine/15` units and is where mismatch can
act; it is where the Monte Carlo runs are made.

## Span needed, and the bits that follow

At the calibration point (25 °C, 1.2 V) the frequency must be reachable
from `f_fast` to `f_slow` with codes to spare at both ends. Period terms
are in units of the typical period `T` = 62.5 ns (16 MHz).

| Source | Period change | Basis |
|---|---|---|
| Resistor sheet (`rppd` 234 / 260 / 286 Ω/sq) | ±10 % of the RC time | `cornerRES.lib` |
| MIM area (`cap_carea` 0.9 / 1.0 / 1.1) | ±10 % of the RC time | `cornerCAP.lib` |
| Both, same direction, RC time at 92 % of `T` | `T_fast` 0.825, `T_slow` 1.193 | arithmetic |
| MOS corners: comparator delay (8 % of `T`, ±30 % over corners) and 10 mV offset | ±2.4 % of `T` | estimated from #4's record 0002, not simulated here (the bench has fixed delay and exact thresholds) |
| Resistor type: #3's `rppd` + 7 % `rhigh` at independent corners | ±1 % | arithmetic from the `cornerRES.lib` sheets |
| Layout margin: the parasitic allowance's error, 50 fF on a 1 pF node | ±5 % | stated allowance; source: #4's record 0002 (150 fF estimated, 17.4 fF extracted, 12 % re-centring) |
| **Total** | **`T_fast` 0.75, `T_slow` 1.30** | −25 % / +30 % in period, ±28 % in frequency |

So the bank must span `f(0)/f(255)` ≥ 1.73 with 16 MHz centred.

**Step against span.** Each code adds the same period ΔT = 2 ln 2 · R · C_u,
and the step is largest where the period is shortest: at code 0 of the
fastest corner. With the fixed delay `b` (5 ns here) the 0.5 % limit gives
ΔT ≤ 0.005 · (0.81 (T(0) − b) + b), so `T(255) ≤ 2.03 T(0) − 1.9 ns`. A
256-code bank therefore spans at most `f(0)/f(255)` = 2.03 with every step
under the limit. With the unit at 1.35 µm and the fixed capacitor below,
the single-point probe at code 128 (record 0001) gives 65.7 ns typical,
55.7 ns fastest and 76.7 ns slowest; with the nominal step (151 ps at the
typical corner, from the unit and the measured resistor) that puts `T(0)`
at 46 ns and `T(255)` at 85 ns (21.5 and 11.8 MHz, +34 % / −26 % around
16 MHz at the typical corner), by arithmetic. On the same arithmetic the
three corners calibrate at about 107, 184 and 50, leaving 71 codes at the
fast end and 50 at the slow end before the table's margins and about 30
and 23 after them. The 31 blocks leave room for 9 bits (511 codes) at the
same unit if the layout margin proves larger than stated.

## Sizing

| Part | Value | Source |
|---|---|---|
| Timing resistor `R_tim` | `rppd` 0.5 × 78 µm, 39.7 kΩ (measured in the probe) | estimated: #4's `R_tim` (PR #11 at `9b5c80b`), replaced when #4 merges and #3 fixes the pair |
| Driver resistance | 200 Ω | estimated: #4's push-pull, 0.5 % of `R_tim` |
| Comparator delay | 2.5 ns per crossing, RC 50 % crossing | estimated: inside #4's measured 1.3 to 4.6 ns |
| Thresholds | 2/3 and 1/3 VDD | the #4 core's divider, exact here |
| Fixed capacitance `C_fix` | `cap_cmim` 30 × 10.5 µm, 472 fF | sized here; the probe at code 128 reads 65.7 ns typical (record 0001), and a smaller value would move the fastest corner's code past 255 |
| Unit `C_u` | `cap_cmim` 1.35 × 1.35 µm, 2.7 fF | sized here from the step limit |
| Timing-node allowance | 50 fF on `vc` | the #6 decks' value "until #4 extracts it"; #4's PR extracts 17.4 fF for its node without the bank |
| Trim-node allowance | 10 % of a unit per unit: 0.27 fF on each fine trim node, 4.3 fF on each block trim node | estimate: the MIM lower-plate parasitic is not in the PDK model and nothing is extracted; replaced by extraction |

The switches' drain junctions (46 × about 1.5 fF at 0.5 µm width) are in
the device models and are not part of the allowance; they are part of the
timing node's fixed capacitance.

## Bench (schematic stage)

`sim/trim-bank/`: the bank with its real switches and the real `rppd`,
`cap_cmim` and `sg13_lv_nmos` models, driven by ideal comparators (2 mV
softness) whose 50 % crossing is exact at 2/3 and 1/3 VDD, an RC delay, a
behavioural SR latch (two NOR gates, each a 50 ps pole) and an ideal driver
behind the 200 Ω. The thermometer lines are driven from `code`. Every deck
carries the two allowances. This is not the #4 core: the runs must be
repeated on the merged core, whose delay is neither fixed nor exact.

Corners at 25 °C, 1.2 V: typical `mos_tt / res_typ / cap_typ`; fastest
`mos_ff / res_bcs / cap_bcs`; slowest `mos_ss / res_wcs / cap_wcs`. The
last two are the extremes because the bench's frequency is the RC time
plus a fixed delay: `bcs` is the lowest sheet resistance and the lowest
MIM area capacitance together, `wcs` the highest of both, and the MOS
corner enters only through the switches (ff has the lowest on-resistance).

Measurements: the 2/3 VDD rising crossings of `vc`, 20 periods from the
10th to the 30th; the 1/3 VDD crossings as a check. Maximum step 0.1 ns;
`reltol` 1e-4. The refined deck: 0.05 ns, `reltol` 1e-5.

## Results

`sim/trim-bank/records/20261229-052100-097aa6a/record.md`. At the time of
writing it holds one local single-point probe (code 128, three corners) and
the fleet jobs that had not yet been given capacity; **no step, span,
supply or mismatch verdict is claimed yet**. This record stays `proposed`
until a later record shows them.

## Stand-ins and limits

- Ideal comparators with fixed delay, an estimated resistor, an estimated
  driver resistance: the MOS-corner delay spread is estimated, not
  simulated, and the supply error measured here is the switches' alone.
- The decoder, the trim-word input pins and the #4 core's timing node are
  not simulated. The bank's 46 lines are driven ideally.
- The trim-node allowance and the layout margin are estimates.
- The MIM lower-plate parasitic is not in the PDK model.
- Not sized or simulated: the switch leakage at 125 °C (a trim node floats
  when its switch is open; its charge is set by the unit's leakage, which
  the model gives and the runs include through the device models).
