# Settling and calibration checks on the merged-bank schematic

**Full C5 verdict pending.** Neither core has a settled 45-corner calibration
or a complete settled held-code grid in this record. The earlier
[1,080-point screens](../20261231-160500-d96dd31/record.md) used rising crossings
10–30. Their extrema and failure counts cannot serve as settled measurements.
Issue #48 stays open.

The schematic bank, solver, loads and initial release match the merged-bank
screen. The nominal point is 1.20 V and 25 °C. The campaign covers 1.08 to
1.32 V and −40 to 125 °C at 45 joint MOS × R × C corners. This record samples
the points below using the archived codes, plus code 61 at sf/wcs/typ.
It makes no global nearest-code selection.

## Fixed-duration cross-check

Each entry is MHz across the named rising crossings of the same transient.
These independent runs use a 0.1 ns maximum step on the revised core. They
show the sensitivity to the observation interval.

| MOS/R/C | Code | V | °C | Stop (µs) | 10–30 | 200–220 | 240–260 | 480–500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sf/wcs/typ | 61 | 1.20 | 25 | 17.2 | 16.024797 | 16.023121 | 16.022812 | — |
| sf/wcs/typ | 62 | 1.20 | 25 | 17.2 | 15.977485 | 15.975942 | 15.975633 | — |
| ff/wcs/typ | 70 | 1.08 | 125 | 17.2 | 15.604147 | 15.526744 | 15.526740 | — |
| sf/typ/typ | 93 | 1.32 | 125 | 17.2 | 16.516098 | 16.383030 | 16.361573 | — |
| sf/wcs/typ | 61 | 1.20 | 25 | 33 | 16.024797 | 16.023121 | 16.022812 | 16.020993 |
| sf/wcs/typ | 62 | 1.20 | 25 | 33 | 15.977485 | 15.975942 | 15.975633 | 15.973725 |
| sf/typ/typ | 93 | 1.32 | 125 | 33 | 16.516098 | 16.383030 | 16.361573 | 16.343608 |

At sf/wcs/typ, code 61 is closer to 16 MHz than code 62 at crossings 200–220
and 480–500. From crossings 240–260 to 480–500 the two frequencies still
move by 1.82 and 1.91 kHz, respectively, both greater than 20 ppm at 16 MHz.
At ff/wcs/typ, code 70 crosses the −2.5% bound during the 125 °C, 1.08 V
transient. At sf/typ/typ, code 93 enters the ±2.5% band at 125 °C and 1.32 V
as the observation moves later. Full calibration and grading use the separate
settling test described in the [runbook](../../README.md).

## Adaptive-window evidence

The checked-in CSVs contain the individual crossing times and extrema of all
20 cycles for every qualifying row. The window starts at the first rising
crossing after 2D µs. Errors include the residual against 16 MHz at the code shown.

| Core | MOS/R/C | Code | V | °C | D (µs) | Window status | MHz | Error (%) |
|---|---|---:|---:|---:|---:|---|---:|---:|
| baseline | ff/wcs/bcs | 116 | 1.32 | 125 | 4 | settled | 21.213813 | +32.5863 |
| baseline | ss/wcs/wcs | 30 | 1.08 | -40 | 4 | settled | 15.268814 | -4.5699 |
| baseline | ff/wcs/typ | 90 | 1.08 | 125 | 4 | settled | 17.836863 | +11.4804 |
| revised | ff/wcs/typ | 70 | 1.08 | 125 | 4 | settled | 15.526743 | -2.9579 |
| revised | sf/typ/typ | 93 | 1.32 | 125 | 32 | settled | 16.343639 | +2.1477 |
| revised | ss/wcs/wcs | 35 | 1.08 | -40 | 4 | settled | 15.502075 | -3.1120 |
| revised | sf/wcs/typ | 61 | 1.08 | -40 | 4 | settled | 15.594978 | -2.5314 |
| revised | sf/wcs/typ | 61 | 1.08 | -15 | 4 | settled | 15.620958 | -2.3690 |
| revised | sf/wcs/typ | 61 | 1.08 | 0 | 4 | settled | 15.635502 | -2.2781 |
| revised | sf/wcs/typ | 61 | 1.08 | 125 | 32 | settled | 15.707253 | -1.8297 |
| revised | sf/wcs/typ | 61 | 1.20 | -40 | 4 | settled | 16.003596 | +0.0225 |
| revised | sf/wcs/typ | 61 | 1.20 | -15 | 4 | settled | 16.010026 | +0.0627 |
| revised | sf/wcs/typ | 61 | 1.20 | 0 | 4 | settled | 16.014067 | +0.0879 |

## Coverage and provenance

The exhaustive requests generated 11,520 unique calibration decks per core
(45 × 256). The batch client stopped at its missing provisioner, and AWS
credential discovery found no credentials. Local ngspice completed the units
listed here within the session budget. A missing unit contributes no frequency
or verdict. The `sf61` request holds candidate 61 at the 23 off-calibration
points. Its nominal point is in the revised-core request.

| Local request | Completed worker units | Submitted |
|---|---:|---:|
| baseline | 1 | 2 |
| baseline-corners | 2 | 3 |
| revised | 3 | 6 |
| sf61 | 7 | 23 |
| reference | 4 | 4 |
| reference-long | 3 | 3 |

The baseline core comes from `dcbc37c`, the revised core and bank from
`7b4f751`, and the adaptive generator from `afcd598`. Both used IHP
v0.3.0 and ngspice 47. The model cards match the merged-bank record.
The OSDI binaries were built locally from the tagged Verilog-A sources.
[Provenance](provenance.json) records tool versions, model and netlist
hashes, request hashes, and the evidence archive SHA-256.

The archive contains each local request and its submitted decks. Each
captured result includes the worker deck, `unit.json`, stdout and stderr.
Complete requests also retain the KLT report. The replay checks regenerated
decks, worker status, diagnostics and measurements before writing the CSVs.

```sh
set -eu
R=sim/held-code/records/20261231-162700-7b4f751
D=$(mktemp -d)
tar -xJf "$R/evidence.tar.xz" -C "$D"
python3 "$R/replay.py" "$D"
for f in baseline.csv revised.csv reference.csv; do cmp "$D/$f" "$R/$f"; done
```
