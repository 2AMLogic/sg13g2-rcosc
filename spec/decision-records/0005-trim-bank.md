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

- Unit: one `cap_cmim`, 1.35 × 1.35 µm: 2.95 fF at `cap_typ` (2.73 fF area
  plus 0.22 fF perimeter, PDK v0.3.0), just above the DRC minimum (1.14 µm
  wide, 1.3 µm²).
- 511 units in 46 switches: 15 fine units, one switch each, and 31 coarse
  blocks of 16 units, one switch per block. 16 units per block is the block
  size that minimises switches for 256 codes (`512/B + B − 2`).
- Each unit hangs from the timing node `vc`; its other plate is the trim
  node, and one NMOS (0.5 × 0.13 µm) ties the trim node to ground. A closed
  switch adds the whole unit. An open one leaves the unit in series with the
  trim node's capacitance (switch junction and allowance), which `vc` still
  sees, so a step is smaller than the unit and differs between fine and
  coarse nodes (see "Known failure at the segment boundary").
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
capacitor bank the switch sits in series with a few fF, a time constant of
tens of ps against a 60 ns period. Its effect on the step and on the supply
error is not yet measured (the supply runs below are made for that).

### Why thermometer, not binary

A binary bank steps backwards at a carry when the sum of the lower bits
outweighs the next bit by less than the switch and parasitic error (both
siblings, every measured curve). Within a segment a thermometer bank adds one
identical switched unit per code, so the step keeps its sign. The cost is 511
unit capacitors and a decoder; the decoder is not part of this record (the
runs drive the 46 thermometer lines from the code parameter).

**Monotonicity is not guaranteed by construction at the segment boundaries**
(code 16k − 1 → 16k). There 15 fine switches open as one 16-unit block
closes, so the step is the difference between the block's effective
capacitance and the 15 fine units'. Under independent unit mismatch it
carries the spread of 31 units against a nominal step of about one, and the
systematic difference in node loading adds to it. The Monte Carlo runs are
made there.

### Known failure at the segment boundary

A small-signal probe of the bank alone (`sim/trim-bank/ac_step.py`; tt,
`cap_typ`, 25 °C, 0.6 V on `vc`, with the trim-node allowances) gives:

| Step | Capacitance | Period, by arithmetic (39.7 kΩ) |
|---|---|---|
| fine (0 → 1, 16 → 17) | 2.33 fF | 128 ps |
| boundary (15 → 16) | 7.91 fF | 435 ps |

The boundary step is 3.4 fine steps, about **0.9 % at the typical corner,
above the 0.5 % limit**. This is an estimate from one AC bias point, not the
transient verdict, but the bank as drawn is not expected to meet the step row.
A block's trim node carries one junction and 16 units, so it hides less of its
units than a fine node does. Evening out the two node loadings is a design
change to be made under #5 before this record can be ratified.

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

**Step against span.** The average code adds 2.68 fF (15 fine steps and one
boundary step per 16 codes), 147 ps at the typical corner. With the
single-point probe at code 128 (record 0001: 65.7 ns typical, 55.7 ns
fastest, 76.7 ns slowest) arithmetic puts the typical `T(0)` at 47 ns and
`T(255)` at 84 ns (21.3 and 11.8 MHz, a ratio of 1.80 against the 1.73
needed). The three corners calibrate at about 106, 185 and 48. The fine step
alone is about 0.33 % of the shortest fastest-corner period, but the boundary
step is over the limit (above), so **no step margin is claimed**. The 31
blocks leave room for 9 bits (511 codes) at the same unit if the layout
margin proves larger than stated.

## Sizing

| Part | Value | Source |
|---|---|---|
| Timing resistor `R_tim` | `rppd` 0.5 × 78 µm, 39.7 kΩ (measured in the probe) | estimated: #4's `R_tim` (PR #11 at `9b5c80b`), replaced when #4 merges and #3 fixes the pair |
| Driver resistance | 200 Ω | estimated: #4's push-pull, 0.5 % of `R_tim` |
| Comparator delay | 2.5 ns per crossing, RC 50 % crossing | estimated: inside #4's measured 1.3 to 4.6 ns |
| Thresholds | 2/3 and 1/3 VDD | the #4 core's divider, exact here |
| Fixed capacitance `C_fix` | `cap_cmim` 30 × 10.5 µm, 472 fF | sized here; the probe at code 128 reads 65.7 ns typical (record 0001), and a smaller value would move the fastest corner's code past 255 |
| Unit `C_u` | `cap_cmim` 1.35 × 1.35 µm, 2.95 fF at `cap_typ` | just above the DRC minimum; the step limit is not met at segment boundaries |
| Timing-node allowance | 50 fF on `vc` | the #6 decks' value "until #4 extracts it"; #4's PR extracts 17.4 fF for its node without the bank |
| Trim-node allowance | 10 % of a unit per unit: 0.27 fF on each fine trim node, 4.3 fF on each block trim node | estimate: the MIM lower-plate parasitic is not in the PDK model and nothing is extracted; replaced by extraction |

The switches' drain junctions (46 × about 1.5 fF at 0.5 µm width) are in
the device models and are not part of the allowance; they are part of the
timing node's fixed capacitance.

## Bench (schematic stage)

`sim/trim-bank/`: the bank with its real switches and the real `rppd`,
`cap_cmim` and `sg13_lv_nmos` models, driven by ideal comparators (20 mV
softness) whose 50 % crossing is exact at 2/3 and 1/3 VDD, an RC delay, a
behavioural SR latch (two NOR gates, each a 200 ps pole) and an ideal driver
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
`reltol` 1e-4. The refined deck: 0.05 ns, `reltol` 1e-5, over the same
units (every code), so the solver verdict covers every adjacent pair.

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
