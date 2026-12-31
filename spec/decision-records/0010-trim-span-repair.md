# 0010 — Trim span repair: 1.50 µm units and a 9.5 µm fixed MIM

Status: proposed
Date: 2026-12-31
Issue: #49
Classification: a design record with measurements. It changes no spec row
or bound.

## Decision

| Value | Record 0005 | Now |
|---|---|---|
| Trim unit `cap_cmim` side | 1.35 µm (2.95 fF typ) | 1.50 µm (3.6 fF typ, by area and perimeter) |
| Fixed MIM on the timing pin, `ctim_l` (width 25.8 µm) | 10.5 µm (409 fF typ) | 9.5 µm (370 fF typ, by area and perimeter) |

Topology, unit count, switches and code mapping are unchanged.

## Why

On the transistor-level core 43 of 45 corners had f(0)/f(255) below the
1.73 that record 0005 asks for. That figure holds a ±5 % period allowance
for layout. A larger unit widens the capacitance the bank adds; a shorter
fixed MIM keeps 16 MHz inside the codes.

## Measured, schematic stage, 25 °C, 1.20 V, 45 corners

With 50 fF on the timing pin and 0.27 fF on each bottom plate: ratio 1.819
to 1.966 (was 1.625 to 1.734), selected codes 30 to 198 (was 26 to 241),
largest residual 0.124 %. At three reference corners all 256 codes are
strictly decreasing with a largest step of 0.37 % (was 0.28 %).
[Record](../../sim/trim-bank/records/20261231-143026-ce60f8e/record.md)

## Cost and limits

- The step, and with it the calibration quantum, grows by a quarter to a third.
- The bank's MIM area grows by 23 % (unit area ratio).
- At 150 fF on the timing pin one corner returns below 1.73 (1.7273) and one
  selects code 0. The ratio is more sensitive to bottom-plate capacitance.
  No bank wiring has been extracted.
- Supply sensitivity, mismatch, a refined-solver sweep, startup and jitter
  have not been repeated on the revised values. #48 revises the schematic
  for held-code drift and grades it; the layout freezes after that.
- Layout, DRC, LVS and extraction are still open under #49. These values are
  revisited against that extraction.
