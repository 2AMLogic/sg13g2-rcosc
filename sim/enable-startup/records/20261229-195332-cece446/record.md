# Integrated oscillator measurements

Schematic stage, 17.37 fF on the timing pin, 20 fF on the output, typical resistors and capacitors, no trim bank. Record 0006 defines the tests. The 16 MHz nominal sizing centre is a design target.

Integrated netlist SHA-256 `1769b33a03d9df7bea484ae0c48779b37c3b8bef22d79fc4c95c23bea1a98e42`.

| Run | Graded / requested | Passing | Backend | ngspice | PDK |
|---|---:|---:|---|---|---|
| start | 1 / 45 | 1 | local | 47 | fetched:0.3.0 |
| ramp | 1 / 45 | 1 | local | 47 | fetched:0.3.0 |
| standby_hot | 1 / 1 | 1 | local | 47 | fetched:0.3.0 |
| standby_typ | 1 / 1 | 1 | local | 47 | fetched:0.3.0 |

## Outstanding verification

- start: 44 of 45 corners missing
- ramp: 44 of 45 corners missing

## Startup and steady duty

| MOS | °C | VDD | MHz | Long startup (ns) | Worst short (ns) | Min pulse / period | Partial swings | Min duty (%) | Max duty (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| tt | 27 | 1.2 | 16.2149 | 138.98 | 139.04 | 0.4861 | 0 | 48.752 | 48.754 |

## Ramp

| MOS | °C | VDD | Final pbias (V) | Final nbias (V) | MHz | Good cycles |
|---|---:|---:|---:|---:|---:|---|
| sf | -40 | 1.32 | 0.7900 | 0.4586 | 15.5154 | True |

## Standby

| MOS | °C | VDD | Last-window current (nA) | Maximum OUT (µV) | Settled |
|---|---:|---:|---:|---:|---|
| ff | 125 | 1.32 | 1257.339 | 17.249 | True |
| tt | 27 | 1.2 | 9.220 | 0.055613 | True |

`points.json` holds each segment, every steady-window duty, disabled-node samples (OP, then four short disables), the ramp results, all nine standby windows and run provenance.
