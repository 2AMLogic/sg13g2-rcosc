# Two-stage low comparator and a supply-flat bias: screen and real-bank check (#48)

**Not a grade.** The ideal-capacitor screen over all 45 joint corners moves from
−2.53 % (ss/bcs/wcs, 1.08 V, −40 °C) / +2.11 % (ff/bcs/bcs, 1.32 V, 125 °C) to **−1.24 % (ss/wcs/wcs, 1.08 V, 125 °C) / +2.23 % (fs/bcs/bcs, 1.08 V, 125 °C)**. The low side is repaired.
The high side is not: the three fs corners with a fast (bcs) resistor reach
+2.2 % at 1.08 V / 125 °C, a term the seven corners used to choose the values
did not contain. A real-bank check has a held-code result at two of its eight corners:
−1.17 % to +0.54 % at ss/bcs/wcs, where the previous core measured −2.66 % at
1.08 V / −40 °C, and
−1.29 % to +0.37 % at sf/typ/typ (trim code nearest 16 MHz at 1.20 V / 25 °C
within a window of codes, held over 1.08 and 1.32 V at −40 / 25 / 125 °C,
error against 16 MHz). At fs/bcs/bcs it has only drift at unselected codes
160–162, −0.98 % to +1.66 %. 132 of its 252 points were not run for lack of fleet
capacity. Neither is the C5
campaign, so the ±2.5 % bound is **not shown to be met** and #48 stays open.

## Change

Against the core at `1eb8a28` (sha256 `c9b49860c29ef39cecd3c79c987d5c40d996a9268d790e4eb91b12bdae4f1454`), now
`design/rcosc_core.spice`, sha256 `d6f2a5c9850a79bd7b43b2865a2260bb22df6442381f5ae0803aadb30fade023`:

| Element | From | To |
|---|---|---|
| Low comparator (`rcosc_cmp_p`) | first stage drives the latch; tail `sg13_lv_pmos` 20/1 | adds an NMOS common-source stage 2/0.5 on a PMOS source 5/0.5 (gate `nbp`) and one inverter 1n/2p; tail 10/1 |
| Bias (`rcosc_core_bias`) | `rppd` 0.5 × 80 µm into a diode-connected `sg13_lv_nmos` 10/0.5 | the same `rppd` into an NMOS 5/0.5 whose gate is at the top and whose drain (`nb`) is at the bottom of a second `rppd` 0.5 × 7 µm (a peaking source) |
| Ladder (`rcosc_refdiv`) | diode-connected NMOS 0.22/1.5 on `vl` and PMOS 0.66/1.5 on `vh` | both removed |
| `R_tim` | `rppd` 0.5 × 49 µm plus `rhigh` 2 × 0.96 µm | `rppd` 0.5 × 46.5 µm plus `rsil` 0.5 × 37 µm |

The trim bank, `C_tim` and `rcosc_enabled` are unchanged.

## What was wrong

At ss/wcs/typ, [`delay_probe.py`](delay_probe.py) times the loop from the
timing node crossing the mean voltage of a ladder tap to the drive node
switching. This schematic probe uses one ideal capacitor in place of the
bank, 20 fF on `out`, `reltol=1e-4`, a 0.05 ns maximum step and one local
ngspice 47 process per core with IHP-Open-PDK 0.3.0. It diagnoses the delay
at one corner. The held-code bound requires a separate test.

| At ss/wcs/typ | Core at `1eb8a28` | This core |
|---|---|---|
| Delay after the high tap, 1.08 / 1.20 / 1.32 V at 25 °C (ns) | 3.38 / 2.96 / 2.70 | 3.57 / 3.38 / 3.31 |
| Delay after the low tap, 1.08 / 1.20 / 1.32 V at 25 °C (ns) | 2.14 / 1.35 / 0.77 | 3.98 / 3.80 / 3.71 |
| Low tap as a fraction of the supply, 1.08 / 1.20 / 1.32 V at 25 °C | 0.2468 / 0.2439 / 0.2400 | 0.2504 / 0.2505 / 0.2505 |
| High tap as a fraction of the supply, 1.08 / 1.20 / 1.32 V at 25 °C | 0.7492 / 0.7485 / 0.7478 | 0.7502 / 0.7503 / 0.7503 |
| Frequency at 1.08 / 1.32 V against 1.20 V, 25 °C, capacitor held (%) | −2.08 / +1.14 | −0.90 / +0.43 |
| Delay after the high tap, −40 / 25 / 125 °C at 1.08 V (ns) | 3.56 / 3.38 / 2.89 | 4.01 / 3.57 / 2.88 |
| Delay after the low tap, −40 / 25 / 125 °C at 1.08 V (ns) | 2.49 / 2.14 / 1.33 | 4.19 / 3.98 / 3.72 |

**Probe correction (2027-01-01).** The original decks and logs remain in
[`probe.tar.xz`](probe.tar.xz). At ss/wcs/typ, 1.32 V and 25 °C on the previous
core, the search in `probe/prior.log` started at the mean low-tap crossing
(500.196 ns). It missed the falling `ol` edge at 500.148 ns and used the next
cycle's edge at 561.945 ns, reporting `dl_cmp=61.7486` ns. The
[corrected runs](probe-corrected.tar.xz) measure **−0.049 ns** for that
comparator delay and **+0.7695 ns** to the drive node. The table uses the
drive delay.

Each comparator and drive measurement now requires one edge of the expected
polarity within a quarter period on either side of the tap crossing. The
period is the mean over ten output cycles. At 1.32 V and 125 °C on that
same core, `ol` falls twice (509.548 and 510.297 ns) around the crossing
at 510.028 ns. The probe flags `dl_cmp=ambiguous` and measures the drive
edge independently. The original `q` measurements had reversed polarities
and are omitted from the corrected probe.

- The low comparator's first stage drove the latch directly. Its output rests
  at the tail node, a fixed drop above the low tap, while the latch threshold
  scales with the supply. The resulting delay from the low tap to the drive
  changed by 1.4 ns across the supply range, twice the change on the high side.
  The second stage trips where the first-stage output equals the mirror diode's
  voltage, as the high comparator's already did.
- The bias current was `(VDD − Vgs) / R`, about ±17 % over the supply range. In
  the peaking source the mirrored current passes through a maximum as the
  resistor current rises; at that maximum it does not move with supply.
- The ladder diodes conduct a current that grows about fivefold from 1.08 to
  1.32 V and steeply with temperature and with the MOS corner. At the ff corners,
  which the earlier screen did not include, they over-compensated (`p2a`, `p2b`
  in the first table below).

## Screen with an ideal capacitor, 45 corners

**Conditions.** Schematic. The trim bank is **replaced by one ideal capacitor**,
trimmed per corner to 16 MHz at 1.2 V / 25 °C and held. All 45 joint
MOS tt/ff/ss/fs/sf × resistor typ/bcs/wcs × capacitor typ/bcs/wcs corners.
Points: 1.08 / 1.20 / 1.32 V at −40, 25 and 125 °C (no −15, 0, 55, 85, 105 °C).
20 fF on `out`, no bank or timing-bus parasitics beyond the capacitor,
`reltol=1e-4`, 0.2 ns maximum step, 16 cycles. IHP-Open-PDK 0.3.0, ngspice 47,
batch fleet. Error is relative to the same corner's 1.2 V / 25 °C frequency, so
it has no calibration residual. The deck is the one of the
[supply-compensation record](../20270101-035000-supcomp/record.md).

| | Core at `1eb8a28` | This core |
|---|---|---|
| All 405 points, lowest | −2.53 % (ss/bcs/wcs, 1.08 V, −40 °C) | **−1.24 % (ss/wcs/wcs, 1.08 V, 125 °C)** |
| All 405 points, highest | +2.11 % (ff/bcs/bcs, 1.32 V, 125 °C) | **+2.23 % (fs/bcs/bcs, 1.08 V, 125 °C)** |
| Supply slice, 1.08 / 1.32 V at 25 °C, lowest / highest over corners (%) | −2.23 / +1.32 | −0.97 / +0.49 |
| Temperature slice, −40 / 125 °C at 1.20 V, lowest / highest over corners (%) | −1.26 / +1.55 | −0.65 / +0.90 |
| Corners with a point beyond ±2.5 % | 3 of 45 | 0 of 45 |
| Corners with a point beyond ±2.0 % | 12 of 45 | 3 of 45 |
| Corners with a point beyond ±1.2 % | 45 of 45 | 6 of 45 |
| `vdd` current at 1.2 V / 25 °C over corners (µA) | 93–136 | 86–116 |

Lowest / highest error (%) over the nine capacitor and resistor corners of each
MOS corner:

| MOS corner | Core at `1eb8a28` | This core |
|---|---|---|
| tt (9 corners) | −1.74 / +1.69 | −0.68 / +0.26 |
| ss (9 corners) | −2.53 / +2.03 | −1.24 / +0.55 |
| ff (9 corners) | −0.42 / +2.11 | −0.61 / +0.61 |
| sf (9 corners) | −1.49 / +1.69 | −0.94 / +0.34 |
| fs (9 corners) | −1.38 / +1.68 | −0.92 / +2.23 |

Every point is in [`screen.csv`](screen.csv) and every corner's extremes are in
[`screen-summary.json`](screen-summary.json).

**The high extreme is one point at three corners.** At fs/bcs/typ, fs/bcs/bcs
and fs/bcs/wcs the 1.08 V / 125 °C point is at +2.20 to +2.23 %; the other eight
points of those corners lie within −0.92 / +0.90 %. The other 42 corners lie
within −1.24 / +0.96 %, and their highest point is the same one at fs/typ. The
previous core is at +1.2 % at that point of fs/bcs/bcs, so the excursion was
there before and this change made it larger.

A third run of the local probe at fs/bcs/bcs on this core places the
excursion in the **high comparator**. The same bench produced
`probe-corrected/final-fs-bcs-bcs.log` in `probe-corrected.tar.xz`.

| At fs/bcs/bcs, this core, 1.08 V | −40 °C | 25 °C | 125 °C |
|---|---|---|---|
| Delay from the high tap to the comparator output (ns) | 2.89 | 2.62 | **0.22** |
| Delay from the high tap to the drive node (ns) | 3.29 | 3.03 | **0.66** |
| Delay from the low tap to the drive node (ns) | 3.69 | 3.54 | 3.30 |
| Upper turning point of the timing node, fraction of the supply | 0.781 | 0.778 | **0.756** |
| Frequency against 1.20 V / 25 °C (%) | −0.64 | −0.92 | **+2.23** |

The high comparator switches 2.4 ns sooner at 125 °C than at 25 °C, against
0.7 ns sooner at ss/wcs/typ, so the timing node turns almost at the tap. At
1.32 V / 125 °C the delay to the drive node is 1.81 ns, against 2.73 ns at
25 °C: the effect is there at the high supply too, and smaller. What moves
inside `rcosc_cmp_n` was not probed. Its
input pair leaving saturation under the PMOS mirror, with the common mode at
three quarters of a low supply, is the suspected cause.

**Wider mirror experiment.** One more run at fs/bcs/bcs
(`probe-corrected/lead-mirror6-fs-bcs-bcs.log`) widens the high comparator's
PMOS mirror pair and second-stage PMOS from 2/0.5 to 6/0.5. These three
devices set the headroom. The capacitor is not trimmed
again, so its frequencies are relative to its own 1.20 V / 25 °C point
(15.55 MHz).

| At fs/bcs/bcs, wider mirror, 1.08 V | −40 °C | 25 °C | 125 °C |
|---|---|---|---|
| Delay from the high tap to the comparator output (ns) | 4.25 | 3.82 | 3.23 |
| Frequency against its own 1.20 V / 25 °C (%) | −0.50 | −0.45 | −1.05 |

The early switching is gone, which supports the headroom explanation. The
comparator is 1.2 ns slower at 25 °C and the core is now slow when hot
(−1.05 % at 1.08 V and −0.65 % at 1.32 V, 125 °C), so the `rsil` piece of
`R_tim` would have to be chosen again. This is one corner with no screen
behind it. It is **not** in the committed core.

The screen is not the real circuit: the bank's floating off-state nodes and
the calibration residual are absent. On the previous core the real bank
drifted up to 0.4 points more than the screen at the same corner.
On this core the real bank reads lower than the screen at the hot, low-supply
point of all three corners with complete grids. The limiting drifts are
−1.16 % against −0.84 % at ss/bcs/wcs,
−1.33 % against −0.88 % at sf/typ/typ and +1.66 % against +2.23 % at
fs/bcs/bcs, each relative to the same code's 1.20 V / 25 °C point (see the
real-bank check below). The ss/wcs corners, at −1.24 % in the screen, were not
measured on the real bank; a like shift would put them near −1.6 %.

## How the values were chosen

Three rounds on seven corners (tt/typ/typ, ss/wcs/typ, ss/bcs/wcs, fs/wcs/wcs,
sf/typ/typ, ff/bcs/bcs, ff/wcs/typ), same conditions as the screen above.
**The seven had no fs corner with a bcs resistor**, which is where the 45-corner
screen then found the high extreme. Over the seven, this core reads
−1.23 / +0.61 % (`c7-s37`, round 3); over all 45 it reads +2.23 %. The values
were not chosen again after the 45-corner screen: a further round and its
checks did not fit this step.
Variants are edits of the core at `1eb8a28`; each deck in `explore.tar.xz`
holds its full netlist. The tables list the variants that decided something;
[`explore-r1.csv`](explore-r1.csv), [`explore-r2.csv`](explore-r2.csv) and
[`explore-r3.csv`](explore-r3.csv) hold all 36.

Round 1, which change matters:

| Variant | Change | Corners | Lowest | Highest | `vdd` current at 1.2 V / 25 °C (µA) |
|---|---|---:|---|---|---|
| `final` | core at `1eb8a28`, unchanged | 7 | -2.53 (ss/bcs/wcs, 1.08 V, -40 °C) | +2.11 (ff/bcs/bcs, 1.32 V, 125 °C) | 93–136 |
| `rp6w5` | peaking bias only (6 µm `rppd`, diode 5 µm wide) | 7 | -2.50 (ss/bcs/wcs, 1.08 V, -40 °C) | +2.40 (ff/bcs/bcs, 1.32 V, 125 °C) | 87–122 |
| `p2a` | two-stage low comparator, tail 20/1, ladder diodes kept | 7 | -5.03 (ff/wcs/typ, 1.32 V, 125 °C) | +3.28 (ff/wcs/typ, 1.08 V, -40 °C) | 105–150 |
| `p2b` | same, tail 10/1 | 7 | -4.78 (ff/wcs/typ, 1.32 V, 125 °C) | +3.13 (ff/wcs/typ, 1.08 V, -40 °C) | 101–142 |
| `p2c` | tail 10/1, inputs swapped, two inverters | 7 | -5.36 (ff/wcs/typ, 1.32 V, 125 °C) | +3.53 (ff/wcs/typ, 1.08 V, -40 °C) | 95–131 |
| `p2d` | tail 20/1, second-stage source 10/0.5 | 7 | -4.54 (ff/wcs/typ, 1.32 V, 125 °C) | +3.07 (ff/wcs/typ, 1.08 V, -40 °C) | 116–166 |
| `p2b-nd0` | two-stage, tail 10/1, NMOS ladder diode removed | 7 | -2.06 (ss/wcs/typ, 1.08 V, 125 °C) | +1.64 (ss/wcs/typ, 1.32 V, -40 °C) | 101–142 |
| `p2a-d0` | two-stage, tail 20/1, both ladder diodes removed | 7 | -1.90 (ss/wcs/typ, 1.08 V, 125 °C) | +1.55 (ss/wcs/typ, 1.32 V, -40 °C) | 105–150 |
| `p2b-d0` | two-stage, tail 10/1, both ladder diodes removed | 7 | -1.81 (ss/wcs/typ, 1.08 V, 125 °C) | +1.60 (ss/wcs/typ, 1.32 V, -40 °C) | 101–142 |
| `p2b-rp6w5` | two-stage, tail 10/1, peaking bias, diodes kept | 7 | -4.24 (ff/wcs/typ, 1.32 V, 125 °C) | +2.93 (ff/wcs/typ, 1.08 V, -40 °C) | 94–127 |
| `p2b-rp6w5-d0` | two-stage, tail 10/1, peaking bias, no diodes | 7 | -1.63 (ss/wcs/typ, 1.08 V, -40 °C) | +2.12 (ff/bcs/bcs, 1.08 V, 125 °C) | 94–128 |

Round 2, two-stage low comparator (tail 10/1) without ladder diodes: the
peaking resistor, the bias diode's width and the tempco piece of `R_tim`:

| Variant | Change | Corners | Lowest | Highest | `vdd` current at 1.2 V / 25 °C (µA) |
|---|---|---:|---|---|---|
| `b0-t0` | no peaking resistor; `R_tim` `rppd` 49 µm alone | 7 | -2.45 (ss/wcs/typ, 1.08 V, 125 °C) | +2.11 (ss/wcs/typ, 1.32 V, -40 °C) | 101–143 |
| `b6w5-t0` | peaking 6 µm; `R_tim` `rppd` 49 µm alone | 7 | -1.16 (ss/wcs/typ, 1.08 V, -40 °C) | +1.59 (ff/bcs/bcs, 1.08 V, 125 °C) | 94–128 |
| `b6w5-s22` | peaking 6 µm; `R_tim` plus `rsil` 22 µm | 7 | -1.17 (ss/wcs/typ, 1.08 V, 125 °C) | +1.28 (ff/bcs/bcs, 1.08 V, 125 °C) | 94–128 |
| `b6w5-s40` | peaking 6 µm; `R_tim` plus `rsil` 40 µm | 7 | -1.41 (ss/wcs/typ, 1.08 V, 125 °C) | +1.05 (ff/bcs/bcs, 1.08 V, 125 °C) | 94–128 |
| `b5w5-s22` | peaking 5 µm; `rsil` 22 µm | 7 | -1.19 (ss/bcs/wcs, 1.08 V, 25 °C) | +2.23 (fs/wcs/wcs, 1.08 V, 125 °C) | 104–141 |
| `b7w5-s22` | peaking 7 µm; `rsil` 22 µm | 7 | -1.21 (ss/wcs/typ, 1.08 V, -40 °C) | +0.83 (ff/bcs/bcs, 1.08 V, 125 °C) | 86–116 |
| `b4w5-t0` | peaking 4 µm; no `rsil` | 7 | -1.29 (ss/bcs/wcs, 1.08 V, 25 °C) | +4.30 (fs/wcs/wcs, 1.08 V, 125 °C) | 115–156 |
| `b6w4-s22` | peaking 6 µm, diode 4 µm wide; `rsil` 22 µm | 7 | -1.15 (ss/bcs/wcs, 1.08 V, 25 °C) | +5.32 (fs/wcs/wcs, 1.08 V, 125 °C) | 115–155 |
| `b6w6.5-s22` | peaking 6 µm, diode 6.5 µm wide; `rsil` 22 µm | 7 | -1.92 (ss/wcs/typ, 1.08 V, -40 °C) | +0.57 (ss/bcs/wcs, 1.32 V, 25 °C) | 75–103 |
| `bs220w5` | peaking resistor of `rsil` 220 µm; `R_tim` with its `rhigh` piece | 6 | -2.00 (ss/wcs/typ, 1.08 V, 125 °C) | +1.77 (ss/wcs/typ, 1.32 V, -40 °C) | 96–138 |

Round 3, the same with `R_tim`'s `rppd` shortened from 49 to 46.5 µm:

| Variant | Change | Corners | Lowest | Highest | `vdd` current at 1.2 V / 25 °C (µA) |
|---|---|---:|---|---|---|
| `c6-s22` | peaking 6 µm; `rsil` 22 µm | 7 | -1.19 (ss/wcs/typ, 1.08 V, 125 °C) | +1.26 (ff/bcs/bcs, 1.08 V, 125 °C) | 95–128 |
| `c6-s32` | peaking 6 µm; `rsil` 32 µm | 7 | -1.33 (ss/wcs/typ, 1.08 V, 125 °C) | +1.13 (ff/bcs/bcs, 1.08 V, 125 °C) | 95–128 |
| `c6-s42` | peaking 6 µm; `rsil` 42 µm | 7 | -1.47 (ss/wcs/typ, 1.08 V, 125 °C) | +1.07 (ss/bcs/wcs, 1.32 V, -40 °C) | 95–128 |
| `c5-s27` | peaking 5 µm; `rsil` 27 µm | 7 | -1.20 (ss/bcs/wcs, 1.08 V, 25 °C) | +2.14 (fs/wcs/wcs, 1.08 V, 125 °C) | 104–142 |
| `c7-s37` | **peaking 7 µm; `rsil` 37 µm (the committed core)** | 7 | -1.23 (ss/wcs/typ, 1.08 V, 125 °C) | +0.61 (ff/bcs/bcs, 1.08 V, 125 °C) | 86–116 |

- The second stage alone makes the screen worse while the diodes stay, and
  better than any earlier core once they go (`p2b-d0`).
- The peaking resistor then removes about a third of the remaining supply
  slope but makes the core faster when hot, which the positive tempco of a
  series `rsil` piece in `R_tim` offsets.
- **The result is sensitive to the bias operating point.** A bias diode 4 µm
  wide instead of 5 µm (`b6w4-s22`) reaches +5.3 % at fs/wcs/wcs, 1.08 V,
  125 °C, and a 5 µm peaking resistor instead of 7 µm reaches +2.1 to +2.2 %
  there. The excursion appears at fast-NMOS corners, hot, at low supply, and
  grows with bias current. The probe at fs/bcs/bcs above places it in the
  high comparator.
- Two units failed with `Timestep too small` at the bias gate node, both with
  an `rsil` peaking resistor (`bs220w5` at ss/bcs/wcs, `bs150w5` at
  ss/wcs/typ). They are named in [`explore-failed.json`](explore-failed.json)
  and have no rows. No unit of an `rppd` peaking resistor failed.

## Real-bank check

**Conditions.** Schematic. Bank of record 0010
(`design/netlist/rcosc_trim.spice`), 20 fF on `out`, 50 fF on `cap`, 0.27 fF per
bottom plate, ideal static trim drives, no mismatch. Provisional steady-state
intervals of [`steady.py`](../../steady.py), 20 cycles between rising crossings
at half the supply, `reltol=1e-4`, 0.1 ns maximum step. IHP-Open-PDK 0.3.0,
ngspice 47, batch fleet. Eight joint corners. Per corner the trim code is the
one **nearest 16 MHz at 1.20 V / 25 °C within the window of codes tried** (not
among all 256), then **held** over 1.08 and 1.32 V at −40, 25 and 125 °C: seven
points with the calibration point, not the 24 of C5. Error is `f / 16 MHz − 1`
and includes the calibration residual; both interval edges are used.

Each request scheduled a calibration window and six limiting points at each
of three codes around its centre. A held result requires a complete calibration
window that brackets 16 MHz, a unique nearest code in the interior of that
window and at least one bounded limiting point at that code. Only a complete
seven-point sweep can be reported inside a bound.

The first request (`first`, 215 points) holds seven corners
chosen before the 45-corner screen had run. The second (`limiting`, 37 points)
holds fs/bcs/bcs, the corner that screen found highest, and was submitted once
it had. The third (`repeat`, 29 points) asks again for ss/bcs/wcs, after the
fleet had run only 54 points of `first`. A retry fills only an unrun point.
Its submitted deck must match the original SHA-256 for that point ID, even
when the first request has no worker output. Each point counts once.

| Corner | Window tried | Nearest in window | Held code | Calibration error of held code (%) | Lowest over the seven points (%) | Highest over the seven points (%) | Points bounded | Outside / straddling ±2.5 % | Outside / straddling ±1.2 % |
|---|---|---|---:|---|---|---|---:|---|---|
| tt/typ/typ | 78–88 (0 of 11 bounded) | not run | — | — | no result: the fleet did not run this corner | | | | |
| ss/wcs/typ | 41–51 (0 of 11 bounded) | not run | — | — | no result: the fleet did not run this corner | | | | |
| ss/bcs/wcs | 91–101 (11 of 11 bounded) | 96 | 96 | −0.044 to −0.013 | −1.17 (1.08 V, 125 °C) | +0.54 (1.32 V, 25 °C) | 7 of 7 | 0 / 0 | 0 / 0 |
| fs/wcs/wcs | 27–37 (0 of 11 bounded) | calibration not run | — | — | Eight limiting points ran, two at 32 and six at 33. None ran at 31. | | | | |
| sf/typ/typ | 78–88 (11 of 11 bounded) | 83 | 83 | +0.017 to +0.043 | −1.29 (1.08 V, 125 °C) | +0.37 (1.32 V, 25 °C) | 7 of 7 | 0 / 0 | 1 / 0 |
| ff/wcs/typ | 43–57 (15 of 15 bounded) | 52, 53 | — | — | Codes 52 and 53 cannot be told apart. Two limiting points ran at 49 and none at 50 or 51. | | | | |
| ff/bcs/bcs | 155–173 (0 of 19 bounded) | not run | — | — | no result: the fleet did not run this corner | | | | |
| fs/bcs/bcs | 152–170 (19 of 19 bounded) | 155, 156 | — | — | no result: codes 155 and 156 cannot be told apart, and the limiting points ran at 160–162 | | | | |

[`summary.json`](summary.json) accounts for all 252 attempted points.
The fleet measured 56 of 108 calibration points and 64 of 144 limiting
points. All 120 measurements have intervals, zero were invalid and 132
points did not run. Each corner lists the planned codes and the codes
where at least one limiting unit ran. `limiting_points_by_code` gives
the counts and missing IDs for each scheduled code, excluding calibration.
Of 132 limiting points at unselected codes, 52 ran. None contributes to a
held result.

Over the two corners with a result the held-code error spans
**−1.29 % (sf/typ/typ, 1.08 V, 125 °C) to +0.54 % (ss/bcs/wcs, 1.32 V, 25 °C)**,
and all seven points of both are inside ±2.5 %. At ss/bcs/wcs the previous
core, with code 93 held, measured −2.655 to −2.622 % at 1.08 V / −40 °C
([supply-compensation record](../20270101-035000-supcomp/record.md)); this
core, with code 96 held, measures −1.036 to −1.007 % at that point and
−1.175 to −1.147 % at its lowest, 1.08 V / 125 °C.

Of the 120 measured points 104 have status `converged` and 16 `too_wide`
(bounded, but wider than 100 ppm; the widest is 0.033 points). Both edges of
every interval are used.

**Drift at codes with complete grids.** Three corners have all seven
measurements at each of the three scheduled codes. For those codes,
`drift_at_limiting_codes` in `summary.json` gives the six limiting points
relative to the same code's own 1.20 V / 25 °C point, using both interval
edges. This comparison includes unselected codes and excludes the
calibration error against 16 MHz.

| Corner | Code | Nearest code in its window | That code at 1.20 V / 25 °C against 16 MHz (%) | Lowest drift (%) | Highest drift (%) |
|---|---:|---|---|---|---|
| ss/bcs/wcs | 95 | 96 | +0.22 to +0.25 | −1.16 (1.08 V, 125 °C) | +0.58 (1.32 V, 25 °C) |
| ss/bcs/wcs | 96 | 96 | −0.04 to −0.01 | −1.16 (1.08 V, 125 °C) | +0.58 (1.32 V, 25 °C) |
| ss/bcs/wcs | 97 | 96 | −0.31 to −0.28 | −1.16 (1.08 V, 125 °C) | +0.58 (1.32 V, 25 °C) |
| sf/typ/typ | 82 | 83 | +0.28 to +0.31 | −1.33 (1.08 V, 125 °C) | +0.36 (1.32 V, 25 °C) |
| sf/typ/typ | 83 | 83 | +0.02 to +0.04 | −1.33 (1.08 V, 125 °C) | +0.35 (1.32 V, 25 °C) |
| sf/typ/typ | 84 | 83 | −0.25 to −0.22 | −1.33 (1.08 V, 125 °C) | +0.35 (1.32 V, 25 °C) |
| fs/bcs/bcs | 160 | 155, 156 | −0.95 to −0.93 | −0.98 (1.08 V, 25 °C) | +1.65 (1.08 V, 125 °C) |
| fs/bcs/bcs | 161 | 155, 156 | −1.16 to −1.14 | −0.98 (1.08 V, 25 °C) | +1.65 (1.08 V, 125 °C) |
| fs/bcs/bcs | 162 | 155, 156 | −1.37 to −1.34 | −0.97 (1.08 V, 25 °C) | +1.66 (1.08 V, 125 °C) |

At fs/bcs/bcs, the corner that limits the screen, the drift at codes 160 to 162
is **−0.98 % to +1.66 %**. Those codes are four to seven steps above the
nearest ones (155 and 156, which the window cannot tell apart), so their own
1.20 V / 25 °C point is 0.9 to 1.4 % below 16 MHz. At each of the three corners
the drift extrema change by less than 0.01 points across the three adjacent codes. The
drift at code 155 or 156 itself was not measured.

## Limits and gaps

- **Not the C5 campaign.** Two of 45 corners have a held-code result and six more were attempted without one. Seven of 24 points per corner, and a
  calibration window instead of all 256 codes. The `dcbc37c` baseline core was
  not re-run on this bench.
- **The screen leaves 0.27 points to ±2.5 % at fs/bcs.** The values need
  another round that includes the fs/bcs corners.
- **The code prediction was five to six steps high at fs/bcs/bcs and two to
  three steps low at ff/wcs/typ**, so the limiting points of both ran at codes
  a calibration would not choose. The next check needs the calibration first,
  or limiting points at more codes.
- **The measurement is unchanged and still provisional.** No long transient
  from the physical release was run on this core. The 100 ppm allowance and
  the single-slow-state assumption of `steady.py` are not further validated.
- The floating off-state bottom plates of the bank are unchanged.
- Mismatch is not simulated. The bias operating point matters (see above), so
  the spread of the bias diode against the mirrors it feeds needs a Monte
  Carlo run before this sizing is frozen.
- The hot, low-supply excursion at fast-NMOS corners is not removed at its
  cause. It is the largest remaining term. The wider mirror above is a lead
  for it.
- The ss corners keep about −0.9 to −1.2 % at 1.08 V in the screen.
- Startup was run only from the `.ic v(vc)=0` release. The second stage adds a
  node to the low comparator; enable and supply-ramp startup were not run.
- `rcosc_enabled` still has the earlier single-stage comparators and bias.
- Fleet capacity. A first submission of this check as six jobs was refused for
  ten minutes (`batch_no_capacity`, limit `shared_vcpu_budget`) and was
  withdrawn. The two-stage plan (calibrate, then run all 24 points at the held
  code) was replaced by the requests above. The other 17 points per
  corner were not attempted. The first request then ran as four jobs. One launched nine minutes after
  submission and delivered 54 points in 31 minutes. The other three were
  refused for that whole time and were stopped before launch, so 161 of the
  215 points of `first` were not run. `repeat` then ran 29 of them: the corner
  where the previous core missed the bound on the real bank. 132 points stay
  not run.


## Replay

None of these needs a simulator or Git history.

```sh
R=sim/held-code/records/20270101-090000-lowcmp2
D=$(mktemp -d)
tar -xJf $R/screen.tar.xz -C "$D"
python3 $R/screen.py table "$D/screen" | cmp - $R/screen.csv
python3 $R/screen.py summary $R/screen.csv | cmp - $R/screen-summary.json

tar -xJf $R/explore.tar.xz -C "$D"
python3 $R/screen.py table "$D/r1" | cmp - $R/explore-r1.csv
python3 $R/screen.py table "$D/r2" bs220w5--ss-bcs-wcs bs150w5--ss-wcs-typ | cmp - $R/explore-r2.csv
python3 $R/screen.py table "$D/r3" | cmp - $R/explore-r3.csv

tar -xJf $R/evidence.tar.xz -C "$D"
python3 $R/confirm.py report "$D/bank" "$D/o"
cmp "$D/o/points.csv" $R/points.csv && cmp "$D/o/summary.json" $R/summary.json
```

Each archive holds the request, the submitted decks, the KLT report and every
unit's deck copy, `unit.json`, `stdout.bin` and `stderr.bin`. The collectors
check the worker status, the executed deck's hash and both streams for ngspice
diagnostics before a unit contributes a row.

To run new simulations, with `PDK_ROOT` holding IHP-Open-PDK 0.3.0:

```sh
R=sim/held-code/records/20270101-090000-lowcmp2
python3 $R/screen.py requests /tmp/screen     # needs commit 1eb8a28 for the earlier core
python3 $R/confirm.py decks /tmp/bank
# /tmp/bank/repeat repeats points of /tmp/bank/first; run it only if `first` is cut short
for d in /tmp/screen /tmp/bank/first /tmp/bank/limiting; do
    (cd $d && klt sim request.json --backend batch --wait-for-capacity 600 \
        --max-units-per-job 54 -o out --report-out report.json)
done
```

To regenerate the corrected probe decks and rerun the four local probes
with ngspice 47 and the same PDK, use the following commands from the
repository root. The wider mirror changes only `XXMh4`, `XXMh5` and `XXMh6`.

```sh
R=sim/held-code/records/20270101-090000-lowcmp2
D=$(mktemp -d)
tar -xJf "$R/probe-corrected.tar.xz" -C "$D"
git show 1eb8a28:design/rcosc_core.spice > "$D/prior-core.spice"
python3 "$R/delay_probe.py" "$D/prior-core.spice" ss-wcs-typ 5.1181e-13 > "$D/prior.spice"
python3 "$R/delay_probe.py" design/rcosc_core.spice ss-wcs-typ 5.165e-13 > "$D/final.spice"
python3 "$R/delay_probe.py" design/rcosc_core.spice fs-bcs-bcs 7.80358e-13 > "$D/final-fs-bcs-bcs.spice"
sed '/^XXMh[456] /s/w=2u l=0.5u/w=6u l=0.5u/' "$D/final-fs-bcs-bcs.spice" > "$D/lead-mirror6-fs-bcs-bcs.spice"
for name in prior final final-fs-bcs-bcs lead-mirror6-fs-bcs-bcs; do
    cmp "$D/$name.spice" "$D/probe-corrected/$name.spice" || exit 1
    ngspice -b "$D/$name.spice" > "$D/$name.log" 2>&1 || exit 1
    grep '^DLY ' "$D/$name.log"
done
```
