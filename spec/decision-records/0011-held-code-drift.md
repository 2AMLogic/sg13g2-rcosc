# 0011 — Core revision to reduce held-code drift

- **Status**: proposed
- **Date**: 2026-12-31
- **Issue**: #48
- **Classification**: design record. It changes circuit devices and sets or
  relaxes no spec row or bound. The ±2.5 % bound and ±1.2 % stretch stay
  proposed.

## Problem

In the early-window schematic screen the held-code error was −7.79 / +33.65 % over supply and
temperature (25 °C slice: −6.17 / +6.51 %). Measured substitutions put most of
it in the high comparator: its pair output cannot fall below the tail node,
which rises with temperature towards the threshold of the skewed 1.5n/0.5p
output inverter, so the comparator trips early (83 mV at ff/wcs/wcs, 125 °C).

## Decision

In the standalone core (`design/rcosc_core.spice`):

| Change | From | To |
|---|---|---|
| High comparator output | skewed inverter | PMOS common-source stage (2/0.5) on an NMOS sink (5/0.5), two inverters |
| Comparator pair / mirror length | 0.5 / 1 µm | 0.25 / 0.5 µm |
| Bias resistor `rppd` length | 170 µm | 110 µm |
| Ladder `rhigh` | 88 / 88 / 88 µm (⅔, ⅓ VDD) | 66 / 132 / 66 µm (¾, ¼ VDD) |
| `R_tim` `rppd` length | 78 µm | 50 µm |
| Low comparator tail width | 10 µm | 20 µm |

This record does not change the trim bank or `C_tim` (record 0010 does). `rcosc_enabled` is unchanged.

## Measured result

The full settled calibration and both C5 grids are pending. The later-window
[verification record](../../sim/held-code/records/20261231-162700-7b4f751/record.md)
shows why the earlier extrema and counts cannot grade this design.

In the early-window schematic screen, code held from 25 °C / 1.20 V, 45 joint corners, 1.08–1.32 V,
−40–125 °C, on the trim bank of record 0010: **−3.10 / +3.23 %, FAIL** at
±2.5 % (78 of 1,080 points) and at ±1.2 %. The unrevised core on the same bank
gives −7.74 / +33.79 % (760 points outside ±2.5 %). See the
[early-window record](../../sim/held-code/records/20261231-160500-d96dd31/record.md).

The per-change before/after table, the drift attribution and the settling
limitation were measured on the bank before record 0010 and are in the
[first record](../../sim/held-code/records/20261231-152500-da16911/record.md),
which graded −3.05 / +3.16 %.

A later [partial settled campaign](../../sim/held-code/records/20261231-194000-d8bbecd/record.md)
measures misses at tested bracket winners: ss/wcs/typ and ss/bcs/wcs are
below −2.5 % at 1.08 V (−2.96 % and −2.78 % at −40 °C). The settled grade is
pending: the codes were not selected across 0–255, and these windows are not
shown to be steady state. It also shows that
frequency falls by up to 1.1 % after release, so early-window numbers,
including those above, are biased.

The revision is kept because it removes the large temperature error. It is not
the schematic that meets the target.

## Steady state (2026-12-31, later than everything above)

The slow drift is the floating bottom plate of each switched-off trim unit
settling to its leakage equilibrium. Moving only that node's initial voltage
moves the frequency. Bracketing from both sides estimates the steady-state
interval (`sim/held-code/steady.py`). The 136 µs checks cover two temperatures
at one corner. The interval and its numerical allowance remain provisional
pending independent checks at limiting points, including from physical release.

The frequencies above were all read before equilibrium, about 1 % high at
nominal, so their held codes are too high and their errors must not be quoted
as steady state. A
[five-corner pilot](../../sim/held-code/records/20261231-210000-52577ec/record.md)
estimates the steady-state intervals on both cores. Its revised cold
extremum is conditional on holding code 48 at ss/wcs/typ, where code 49
is also consistent with the provisional calibration. The C5 grade is pending.

This is circuit behaviour in the model, not only a simulation artefact: after
enable, a part with these floating nodes would drift by about the same amount.
How long that takes on silicon depends on leakage that no measurement here
establishes. Holding the off-state nodes at a defined voltage is the obvious
repair candidate; it has not been designed or simulated.

## Tradeoffs

- Supply current at the nominal point rises from 58.1 to 90.6 µA.
- The wider window puts the comparators' inputs nearer the rails: the high
  reference reaches 0.99 V at 1.32 V, the low one 0.27 V at 1.08 V. A ⅘ / ⅕
  window did worse in the screen (−5.0 / +6.9 % on the subset).
- `R_tim` is shorter, so its end resistance is a larger share. Record 0007's
  resistor pair was sized for 39.8 kOhm and would need sizing again.
- The extracted-circuit allowance stays 50 fF on `cap`. Comparator internal
  nodes are now faster and unextracted, so layout parasitics matter more.
- Mismatch of the new second stage is not simulated.
- Startup was run only with the `.ic` release of the trim bench. Records from
  `sim/core-period-split/`, `sim/trim-bank/` and `sim/period-jitter/` describe
  the earlier core.

## Alternatives screened

Single-supply-and-temperature-subset screens, not graded evidence: more bias
current alone; a beta-multiplier bias; other second-stage sizes; wider input
pairs; a delay capacitor; larger drive devices. None brought the subset inside
±2.5 %.

## Open

- The low-supply failures: comparator delay still changes the overshoot
  fraction with supply. Candidates are a supply-independent bias with resized
  tails, or a delay term that rises with supply.
- Complete the settled calibration and both grids. Investigate the cause of the
  slow drift, and reach steady state at cold, where the 20 ppm test can pass
  too early. More bias current alone is not enough (about 0.25 % for 44 µA in an
  early-window screen).
- `rcosc_enabled` has the same skewed high-comparator inverter.

## Supply compensation (2027-01-01, later than everything above)

The standalone core changes again:

| Change | From | To | Purpose |
|---|---|---|---|
| Ladder end segments | `rhigh` only | plus diode-connected NMOS 0.22/1.5 (`vl`) and PMOS 0.66/1.5 (`vh`) | Their current rises steeply with supply, which widens the comparator window and offsets the delay effect |
| Bias `rppd` length | 110 µm | 80 µm | Less comparator delay |
| `R_tim` | `rppd` 50 µm | `rppd` 49 µm plus `rhigh` 2/0.96 µm | Negative tempco offsets the hot slowdown from the diodes |

Every figure, pilot and extremum earlier in this record, the "Steady state"
section included, is for the core **before** this change.

An [ideal-capacitor screen](../../sim/held-code/records/20270101-035000-supcomp/record.md)
(schematic, five joint corners, 1.08–1.32 V, −40 / 25 / 125 °C, trim held,
bank replaced by one capacitor, error relative to 1.2 V / 25 °C) gives
−2.99 / +3.25 % before and **−2.53 / +2.03 %** after. The screen is not a C5
grade, and ±2.5 % is not met even in it.

Tradeoffs: `vdd` current at 1.2 V / 25 °C rises from 75–91 to 93–112 µA. The
window now depends on two weak-inversion devices whose mismatch, and whose
leakage against the model, are not checked. The slow corners keep about −2.2 %
at low supply. Drift was not re-attributed to devices, and the floating
off-state nodes are unchanged.

A [partial check on the real bank](../../sim/held-code/records/20270101-035000-supcomp/record.md)
(seven supply/temperature points per corner, codes predicted and several steps
high at three corners) measures drift of −2.83 / +1.90 % from each corner's own
1.2 V / 25 °C point. At ss/bcs/wcs, with code 93 held from the 1.2 V / 25 °C
calibration check, the provisional error at 1.08 V / −40 °C spans −2.655 %
to −2.622 % relative to 16 MHz. **±2.5 % is not met.**
