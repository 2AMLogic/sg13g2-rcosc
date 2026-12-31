# 0005 — Trim bank: a thermometer-coded capacitor bank switched to ground

Status: proposed
Date: 2026-12-29
Issue: #5
Classification: a design record with measurements. It changes no ratified
spec row: the trim-step and trim-range rows keep the draft README wording,
and this record supplies evidence for them at schematic stage. The span it
derives is offered to issue #1 for the range row.

Revised on 2026-12-29 under #5 after the segment-boundary probe (one
switch per unit, `C_fix` re-sized). Written while the fleet runs were
queued; every number below is from the runs named, or is marked estimated.

The unit size and the fixed MIM length below are revised by
[record 0010](0010-trim-span-repair.md). The measurements in this record are
of the 1.35 µm unit.

## Decision

**Capacitor trim, fully thermometer-coded, switched to ground by NMOS.**

- Unit: one `cap_cmim`, 1.35 × 1.35 µm: 2.95 fF at `cap_typ` (2.73 fF area
  plus 0.22 fF perimeter, PDK v0.3.0), just above the DRC minimum (1.14 µm
  wide, 1.3 µm²).
- 511 identical unit cells on 46 thermometer lines: 15 fine units and 31
  coarse blocks of 16 units. 16 units per block is the block size that
  minimises lines for 256 codes (`512/B + B − 2`).
- A unit cell is one MIM from `vc` to its own trim node and one NMOS
  (0.5 × 0.13 µm) from that node to ground: **one switch per unit**. A
  block's 16 switches share one gate line. A closed switch adds the whole
  unit; an open one leaves the unit in series with its trim node's
  capacitance (switch junction and allowance), which `vc` still sees. The
  step is smaller than the unit, and because every trim node is loaded the
  same way it is the same at every code (see "The segment boundary").
- Code `N` closes the first `N` units: fine unit `j` at `N mod 16 > j`,
  block `k` at `N div 16 > k`. More code is more capacitance and a lower
  frequency. A 9-bit word addresses codes 0 to 511; a 256-code sweep
  (codes 0 to 255) is what the runs below cover, so this record sizes for
  256 codes and names the 9-bit headroom as unused. The 256 units above
  code 255 are always open in those runs and load `vc` with their series
  capacitance (about 160 fF of the 318 fF the bank shows at code 0).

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

**Monotonicity at the segment boundary** (code 16k − 1 → 16k) is by
construction as drawn since the change below: 15 fine switches open as one
16-unit block closes, and because a block is 16 unit cells identical to the
fine cells, its step is 16 fine steps and the boundary step is one. Under
independent unit mismatch the boundary carries the spread of 31 cells
against a nominal step of one; the Monte Carlo runs are made there.

### The segment boundary: one switch per block failed, one per unit does not

The first drawing (PR #14) gave each block one switch on a shared trim
node. A block's node carried one junction for 16 units, a fine node one
junction for one unit, so the block hid less of its units: `ac_step.py`
(record `20261229-081902-69b3a34`, tt, `cap_typ`, 27 °C) measured a fine
step of 2.33 fF and a 15 → 16 step of 7.91 fF, 3.4 fine steps, about 0.9 %
of the period. Equalising the two loadings with a capacitor on each block
node would be a tuning: one fF of error on that node moves the boundary
step by a quarter of a fine step, and the allowance it would be tuned
against is an estimate until extraction. Giving every unit its own switch
and node removes the difference instead.

With one switch per unit, `ac_step.py` measures at 25 °C, tt / `cap_typ`
(record `20261229-120830-4959d66`), over every segment boundary of the
256-code range with the fine step on each side: a fine step of 2.327 fF and
every boundary step equal to it (worst deviation 3 × 10⁻¹¹).

An earlier nine-corner run (MOS tt, ff, ss against the three capacitor
corners; record `20261229-095348-0a1562c`) was taken at **27 °C**, ngspice's
default, and did not sample the fine step below each boundary:

| Corner (MOS / C), 27 °C | Fine step, fF | Boundary steps, fF | Worst \|boundary ÷ fine − 1\| |
|---|---|---|---|
| tt / typ | 2.327 | 2.326 to 2.327 | 2.9 × 10⁻⁵ |
| ff / bcs | 2.072 | 2.072 | 3.2 × 10⁻⁵ |
| ss / wcs | 2.582 | 2.582 | 3.0 × 10⁻⁵ |
| all nine | 2.060 to 2.595 | 2.060 to 2.595 | 4.3 × 10⁻⁵ |

Those deviations are at the 7-digit print resolution of that run. The fs and
sf MOS corners have not been probed, and no corner other than tt / typ has
been probed at 25 °C: the 15-corner job was refused for fleet capacity. All
of this is a small-signal estimate at one bias point, not the transient
verdict; the transient sweeps are (see Results).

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

**Step against span.** Every code now adds one fine step, 2.33 fF at the
typical corner: 128 ps on the 39.7 kΩ resistor, 0.20 % of the 63.1 ns the
probe measures at code 128. The step is a fixed capacitance on a growing
node, so it is largest at code 0 and the fast corners (about 0.26 %) and
smallest at code 255 and the slow ones (about 0.17 %), by arithmetic from the
`ac_step.py` capacitances. The bank adds 593 fF from code 0 to 255 at
`cap_typ` (527 at `cap_bcs`, 660 at `cap_wcs`) and shows 318 fF at code 0,
where the earlier drawing with one switch per block showed 145 fF. The fixed
capacitance was re-sized for that (`C_fix` 300 fF in the table below) so that
16 MHz stays near the middle of the codes. The single-point probe at code
128 (record `20261229-095348-0a1562c`) reads 15.84 MHz typical, 18.56 fastest and 13.66
slowest; with the AC steps that puts the three corners at about codes 123,
211 and 60 by arithmetic, inside codes 1 to 254 with 44 or more to spare.
**No step or span verdict is claimed until the sweeps run.** The 31 blocks
leave room for 9 bits (511 codes) at the same unit if the layout margin
proves larger than stated.

## Sizing

| Part | Value | Source |
|---|---|---|
| Timing resistor `R_tim` | `rppd` 0.5 × 78 µm, 39.7 kΩ (measured in the probe) | estimated: #4's `R_tim` (PR #11 at `9b5c80b`), replaced when #4 merges and #3 fixes the pair |
| Driver resistance | 200 Ω | estimated: #4's push-pull, 0.5 % of `R_tim` |
| Comparator delay | 2.5 ns per crossing, RC 50 % crossing | estimated: inside #4's measured 1.3 to 4.6 ns |
| Thresholds | 2/3 and 1/3 VDD | the #4 core's divider, exact here |
| Fixed capacitance `C_fix` | `cap_cmim` 30 × 6.55 µm, about 300 fF | sized here for the one-switch-per-unit bank: the probe at code 128 reads 15.84 MHz typical (record `20261229-095348-0a1562c`), and 16 MHz falls near code 123 typical; the earlier 472 fF put the slow corner at code 0 once the bank showed 318 fF at code 0 |
| Unit `C_u` | `cap_cmim` 1.35 × 1.35 µm, 2.95 fF at `cap_typ` | just above the DRC minimum; every step is 2.06 to 2.60 fF over the nine corners probed at 27 °C, the same at a boundary as within a segment |
| Timing-node allowance | 50 fF on `vc` | the #6 decks' value "until #4 extracts it"; #4's PR extracts 17.4 fF for its node without the bank |
| Trim-node allowance | 10 % of a unit per unit: 0.27 fF on each of the 511 trim nodes | estimate: the MIM lower-plate parasitic is not in the PDK model and nothing is extracted; replaced by extraction. The same on every node, so it scales every step together |

The switches' drain junctions (511 × about 0.5 fF at 0.5 µm width, one per
trim node) are in the device models and are not part of the allowance. In
series with its unit, each loads `vc` with about 0.62 fF when open, which is
the 318 fF the bank shows at code 0.

## Bench (schematic stage)

`sim/trim-bank/`: the bank with its real switches and the real `rppd`,
`cap_cmim` and `sg13_lv_nmos` models, driven by ideal comparators (20 mV
softness) whose 50 % crossing is exact at 2/3 and 1/3 VDD, an RC delay, a
behavioural SR latch (two NOR gates, each a 200 ps pole) and an ideal driver
behind the 200 Ω. The thermometer lines are driven from `code` at half-integer
thresholds (an ngspice `alterparam` ulp at codes 3, 6 and 7 closed one unit
too many against whole integers; record `20261229-192200-8cdba93`). Every
deck carries the two allowances. This is not the #4 core: the runs must be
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
units (every code), so the solver verdict covers every adjacent pair. One
unit takes 209 to 254 s at the default step on the dispatch worker with
511 switches, three to five times the one-switch-per-block bank; the
refined request's timeout is 2400 s. The fleet kills a job at 3600 s, so
the refined sweep runs as shards of 32 units, not 96 (record
`20261229-192200-8cdba93`).

## Results

Records under `sim/trim-bank/records/` (`20261229-120830-4959d66` corrects
the AC probe's temperature and grade): `20261229-052100-097aa6a` (the
first drawing, one switch per block), `20261229-095348-0a1562c` (this
drawing: the boundary probe at nine corners, the code-128 probe and the
fleet submissions), `20261229-110300-0a1562c` (the first transient
shard, 96 units at the fastest corner: every step positive, largest
0.2513 %, the five boundaries in it within 5 % of their neighbouring fine
steps). The second transient shard (record `20261229-192200-8cdba93`) brings
coverage to ff / bcs / bcs codes 0 to 127 and tt / typ / typ 192 to 255.
At the fastest corner the bench's decoder closed one extra fine unit at
codes 3, 6 and 7. The fix was verified against the ngspice `alterparam`
rounding error, which affected only those three codes. Jobs submitted
before the fix are collected from their own revision; the grader drops
their units at those codes and takes them from a run on the fixed deck, so
each unit is graded from one measurement. The same record
documents the 3600 s fleet timeout on a 96-unit refined shard. The refined
sweep now runs as 24 shards of 32. The fleet admitted one of 31 resubmitted
shards in 64 minutes while finished jobs still held reservations.
These early shards left full-code monotonicity, trim span, held-code supply
sensitivity and mismatch open. The integrated measurements below report the
completed schematic campaign.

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

## Integrated measurements on 2026-12-30

On the merged transistor-level core, the 511 top plates connect to `cap`
and the existing fixed MIM is 25.8 × 10.5 µm (409.254 fF typical at the
model reference temperature). All 45 joint corners bracket 16 MHz at
25 °C and 1.20 V. The nearest measured codes range from 26 to 241 in
the operating range 0–255. The measured endpoint frequency ratios are
1.6825 typical, 1.6489 fastest and 1.7090 slowest. These ratios fall
below the original 1.73 layout-margin estimate. With only the core's
17.37 fF routed capacitance on the timing pin, the fast code-255
endpoint rises to 16.036 MHz. Post-layout headroom depends on the bank
interconnect. Both solver grids contain all 256 operating codes at all
three reference corners.
[Integrated measurement record](../../sim/trim-bank/records/20261230-131945-5c49ccb/record.md)
