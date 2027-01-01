# Supply-compensated core: screen and partial real-bank check (#48)

**Not a grade.** The ±2.5 % bound is not shown to be met, and #48 stays open.

## Change

Against the core at `9fb587c` (`design/rcosc_core.spice`, sha256 `86e036d6…`),
now sha256 `c9b49860…`:

| Element | From | To |
|---|---|---|
| Ladder end segments | `rhigh` only | plus a diode-connected `sg13_lv_nmos` 0.22/1.5 on `vl`, `sg13_lv_pmos` 0.66/1.5 on `vh` |
| Bias resistor `rppd` length | 110 µm | 80 µm |
| `R_tim` | `rppd` 50 µm | `rppd` 49 µm plus `rhigh` 2 µm wide, 0.96 µm long |

## Screen with an ideal capacitor

**Conditions.** Schematic. The trim bank is **replaced by one ideal capacitor**,
trimmed per corner to 16 MHz at 1.2 V / 25 °C and held. Five joint
MOS / resistor / capacitor corners. Points: 25 °C at 1.08 / 1.20 / 1.32 V,
−40 °C at 1.08 / 1.20 / 1.32 V, 125 °C at 1.08 / 1.20 / 1.32 V (no −15, 0, 55,
85, 105 °C). 20 fF on `out`, no bank or timing-bus parasitics beyond the
capacitor, `reltol=1e-4`, 0.2 ns maximum step, 16 cycles. IHP-Open-PDK 0.3.0,
ngspice 47. Error is relative to the same corner's 1.2 V / 25 °C frequency, so
it has no calibration residual.

| Corner | Supply 1.08 / 1.32 V at 25 °C, before → after (%) | All points, before → after (%) | `vdd` current at 1.2 V / 25 °C, before → after (µA) |
|---|---|---|---|
| tt/typ/typ | −1.99 / +1.53 → −1.06 / +0.37 | −2.32 / +2.00 → −1.30 / +1.59 | 91 → 112 |
| ss/wcs/typ | −2.61 / +1.90 → −2.08 / +1.14 | −2.99 / +2.18 → −2.44 / +2.03 | 75 → 93 |
| ss/bcs/wcs | −2.56 / +1.85 → −2.23 / +1.32 | −2.85 / +2.16 → −2.53 / +1.94 | 89 → 109 |
| fs/wcs/wcs | −2.15 / +1.52 → −1.06 / +0.24 | −2.22 / +1.77 → −1.12 / +1.68 | 85 → 105 |
| sf/typ/typ | −2.10 / +1.69 → −1.22 / +0.53 | −2.56 / +3.25 → −1.22 / +1.61 | 90 → 110 |
| **All** | | **−2.99 / +3.25 → −2.53 / +2.03** | |

The screen reproduces the real-bank pilot's supply slice at tt/typ/typ before
the change (−1.99 / +1.53 against −2.03 / +1.59 %).

## How the change was chosen

About 35 variants were screened the same way (`/tmp` working decks, not
retained; the numbers here are orientation, not evidence):

- Diodes alone remove most of the supply slope at 25 °C, but larger ones make
  the core much slower when hot (up to −13 % at 125 °C with 2/0.13 devices).
- Wider comparator tails made the hot, low-supply points far worse (−12 to
  −35 %). The cause was not diagnosed.
- The series `rhigh` section and the larger bias current trade the cold ss
  error against the hot ss error.

## Partial check on the real trim bank

**Conditions.** Schematic. Bank of record 0010, 20 fF on `out`, 50 fF on `cap`,
0.27 fF per bottom plate, steady-state intervals of
[`steady.py`](../../steady.py), `reltol=1e-4`, 0.1 ns maximum step. Five joint
corners. Seven grid points each: 1.08 and 1.32 V at −40, 25, 125 °C, plus
1.20 V / 25 °C. Trim code **predicted from the screen**, held over the seven
points, and checked against codes from −4 to +3 around it at 1.2 V / 25 °C.

The predictions were poor, so the errors are **not** a held-code grade:

| Corner | Code run | Nearest among codes tried | Calibration error of code run | Drift from own 1.2 V / 25 °C point | Points outside ±2.5 % including calibration error |
|---|---:|---|---:|---|---:|
| ss/bcs/wcs | 93 | 93 | +0.09 % | −2.73 / +1.84 % | 1 of 7 |
| ss/wcs/typ | 47 | 44 or 45 | −0.75 % | −2.83 / +1.90 % | 3 of 7 |
| sf/typ/typ | 86 | 83 | −0.89 % | −1.69 / +1.58 % | not meaningful |
| tt/typ/typ | 86 | 82, target not bracketed | −1.74 % | −2.00 / +1.65 % | not meaningful |
| fs/wcs/wcs | 34 | 30, target not bracketed | −3.04 % | −2.50 / +1.82 % | not meaningful |

Calibration error compares the 1.20 V / 25 °C interval midpoint with 16 MHz.
Drift compares each grid point's midpoint with that calibration midpoint at
the same held code. The last column counts a miss only if both interval edges
are below 15.6 MHz or both are above 16.4 MHz (±2.5 % of 16 MHz).

`summary.json` accounts for all 155 attempted points: per corner, 8 calibration
candidates and 24 grid points, each counted as bounded, invalid (with its id and
reason) or never submitted. No point here was invalid; 85 grid points were never
submitted. A corner whose nearest code rests on a candidate that did not measure
is marked `nearest_resolved: false`, as is a corner with more than one candidate.

- **±2.5 % is not met.** At ss/bcs/wcs, with code 93 held from the
  1.20 V / 25 °C calibration check, the 1.08 V / −40 °C result is a provisional
  `too_wide` interval spanning **−2.655 % to −2.622 %** relative to 16 MHz.
  Both edges fall below −2.5 %. At ss/wcs/typ the drift alone reaches −2.83 %.
- For orientation, the [pilot](../20261231-210000-52577ec/record.md) on the
  previous core had, at these corners and over 24 points each, worst points of
  −3.08 % (calibration error +0.13 %) and +2.97 % (+0.07 %). The seven points
  here do not establish the new extrema.
- The real bank drifts more than the ideal capacitor at some points
  (ss/wcs/typ, 125 °C). The screen is optimistic and does not bound the real
  circuit.
- Some intervals are `too_wide` (up to 480 ppm). The 85 remaining grid decks
  (`rest/` in the archive) were generated and never submitted.

## Limiting terms and gaps

- The slow (`ss`) corners keep about −2.1 to −2.2 % at 1.08 V, 25 °C. This is
  the largest remaining term.
- The drift was not re-attributed to individual devices.
- The measurement is not further validated; no long transient was run on this
  core.
- The floating off-state bottom plates of the bank are unchanged.
- Mismatch of the two diodes is not simulated. They run in weak inversion, so
  their spread and leakage could matter.
- Startup was run only from the `.ic v(vc)=0` release.

## Replay

The original ideal-capacitor run logs were not archived. The table round-trip
test builds synthetic logs from `screen.csv`, so it checks the parser and
cannot independently confirm the measured values.

**Independent rerun (2027-01-01).** [`screen-rerun.tar.xz`](screen-rerun.tar.xz)
contains the request, decks, KLT report, raw units, model hashes and
`rerun.csv` for a second run under the [same screen conditions](#screen-with-an-ideal-capacitor).
It used `klt sim --backend local-parallel --max-workers 4`, ngspice 47 and
IHP-Open-PDK 0.3.0 with models compiled using OpenVAF-Reloaded
`osdi_0.4-153-g2e066436`.

All ten units completed. Compared with `screen.csv`, 75 of 90 frequencies
matched and 15 differed by 100 Hz. The largest difference in reported error
was 0.001 percentage point. The baseline minimum moved from −2.994 % to
−2.995 %. The compensated extrema stayed at −2.531 % and +2.026 %. No point
changed sides of the proposed ±2.5 % bound. The cause of the small differences
is unresolved. Nine screen units and six archived real-bank units logged
resistor-model `vmax` warnings. Their effect has not been established.

Replay the independent rerun without a simulator or Git history.

```sh
R=sim/held-code/records/20270101-035000-supcomp
D=$(mktemp -d)
tar -xJf "$R/screen-rerun.tar.xz" -C "$D"
python3 "$R/screen.py" table "$D/screen" > "$D/replay.csv"
cmp "$D/replay.csv" "$D/screen/rerun.csv"
```

To run new simulations and compare them with the original table, use a
checkout with commit `9fb587c` available.

```sh
R=sim/held-code/records/20270101-035000-supcomp
python3 $R/screen.py requests /tmp/screen
(cd /tmp/screen && klt sim request.json --backend batch --wait-for-capacity 600 \
    -o out --report-out report.json)
python3 $R/screen.py table /tmp/screen | diff - $R/screen.csv
```

The real-bank check replays from the archived logs:

```sh
R=sim/held-code/records/20270101-035000-supcomp
D=$(mktemp -d)
tar -xJf $R/evidence.tar.xz -C "$D"
mkdir "$D/o"
python3 $R/confirm.py report "$D" "$D/o"
cmp "$D/o/points.csv" $R/points.csv && cmp "$D/o/summary.json" $R/summary.json
```

`confirm.py decks WORK` regenerates the requests from the committed core.
Both collectors read the expected units from the generated `request.json` and
check both streams with `collect_core.checked_streams`. A failed unit, stale
deck or recognized ngspice error stops `screen.py table` and appears as an
invalid point in `confirm.py report`. The collector retains `vmax` warnings
in the logs and treats them as nonfatal. The screen requires one frequency
and one signed supply current per expected supply/temperature point. All
measurements must be finite. Frequency and capacitance must be positive, and
each unit must hold its 1.20 V / 25 °C capacitance throughout the sweep.
`PDK_ROOT` on the executing host must hold IHP-Open-PDK 0.3.0.
