# 0007 — Timing resistor: a series pair of rppd and rhigh

Status: proposed
Date: 2026-12-29
Issue: #3
Classification: a design record. It fixes the timing-resistor devices and their
geometry and sets no spec row or bound.

## Decision

The timing resistor is, in series, from the driven end:

| Device | Count | w (um) | drawn l each (um) | Bends |
|---|---|---|---|---|
| `rppd` | 6 | 1.0 | 23.72 | 0 |
| `rhigh` | 1 | 2.0 | 3.85 | 0 |

39.8 kohm at 25 C typical, about 7 % of it `rhigh`. The netlist is
`sim/res-tc/rtc_pair.spice`; substrate terminals go to ground.

## Why

- **Types.** `rppd` has a small positive tc1 with negative-tc ends; `rhigh` has
  a large negative tc1. A little `rhigh` cancels the `rppd` linear term. `rsil`
  is positive like `rppd` but about twenty times larger and 7 ohm/sq, so it
  would need far more `rhigh` and area.
- **Ratio.** Searched at the typical corner to minimise
  max |R(T)/R(25 C) - 1| over -40 to 125 C (`sim/res-tc/size.py`).
- **Total.** The value the #4 draft (PR #11) uses, so it can replace that
  single `rppd`. A different total rescales all lengths and needs `size.py`
  again: the end resistances do not scale with length.
- **Straight segments.** The models add a per-bend term to the effective
  length, and a sibling canary found folded resistors counted differently in
  layout and schematic (`sg13cmos5l-bandgap#286`). With `b=0` in six equal
  series pieces that term does not enter. Layout must draw seven separate
  resistors, not a serpentine, and LVS must see seven.
- **Widths.** 1 um `rppd` gives about 142 um2 of body against 39 um2 for the
  draft's 0.5 x 78 um, for less mismatch. `rhigh` is 2 um wide because its
  sheet-resistance mismatch is the larger one and its share is short.

## What was measured (schematic stage)

Record `sim/res-tc/records/`. R drift from the 25 C value, -40 to 125 C, 0.6 V
across, substrate at 0 V:

- typical: -0.016 % / +0.336 %;
- worst of the nine independent `rppd` / `rhigh` sheet-resistance combinations:
  -0.280 % / +0.824 %, dimensions held.

RC with `cap_cmim`, after an ideal continuous trim at 25 C with the code held,
over the same resistor combinations and the three capacitor sections: -0.87 % to
+0.24 %, against -2.04 % to +0.93 % for a single 0.5 x 78 um `rppd`. Untrimmed
spread is about -18 % to +24 % for either: compensation does not reduce it.
These are passive RC figures, not oscillator frequency accuracy.

## What this rests on, and what it does not

- The cancellation uses model temperature coefficients. **No PDK corner varies
  them**, so no run here says how good it is on silicon.
- The two sheet resistances are independent layers in silicon; the PDK's joint
  `res_*` sections move them together. The independent combinations are the
  harder case and are in the record.
- Contacts and metal between the seven segments are not modelled. At 39.8 kohm
  a few ohms of metal is small, but it has not been extracted.
- Results: `sim/res-tc/records/`. Schematic stage.

## Consequences

- The absolute value moves with `rppd` sheet resistance (and a little with
  `rhigh`); the trim in #5 has to cover it together with the MIM capacitor.
- `design/` is not changed here; adopting the pair in the oscillator core is
  for #4 / #5.
- After extraction the ratio should be checked again.
