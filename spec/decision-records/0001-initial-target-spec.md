# 0001 — Initial target specification

Status: RATIFIED for row 2 only. Rows 1 and 3 to 8 are PROPOSED,
including the stretch values in rows 5 to 8. Rows 9 to 11 are OPEN.
Date: 2026-12-28
Issue: #1
Classification: sets spec rows and bounds, so it needs an EE review and a market
review.

## Decision

Adopt 16.0 MHz as the calibration reference. The regulated 1.2 V ± 10 % rail
over −40 to 125 °C and the interior-code calibration rule remain proposed
until the extracted oscillator passes C1 and C4, respectively. The
[target specification](../target-spec.md) also keeps monotone trim step,
held-code accuracy, startup, duty cycle and period jitter as design aims. The
[operator ruling of 2026-12-31](https://github.com/2AMLogic/sg13g2-rcosc/pull/10#issuecomment-8254706456)
retains the limits and tracks measured shortfalls as repair work.

## Summary by row

| # | Row | Outcome | Basis |
|---|---|---|---|
| 1 | Supply, temperature | `PROPOSED` 1.2 V ± 10 %, −40 to 125 °C | process spec and DC headroom check below, extracted swing [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50) |
| 2 | Frequency | 16.0 MHz; stretch `OPEN` (draft: 32.0 MHz) | program choice |
| 3 | Trim step | `PROPOSED`: ≤ 0.5 %, monotone; stretch `OPEN` (draft: ≤ 0.25 %) | design aim, single carry in #5, population study [#56](https://github.com/2AMLogic/sg13g2-rcosc/issues/56) |
| 4 | Trim range | `PROPOSED` interior code in 1–254 within ± 0.5 % at calibration, span in MHz `OPEN` | schematic loads compared below, extracted trim range [#49](https://github.com/2AMLogic/sg13g2-rcosc/issues/49) |
| 5 | Held-code error | `PROPOSED`: ± 2.5 %, stretch ± 1.2 % | schematic supply sweep exceeds both, repair [#48](https://github.com/2AMLogic/sg13g2-rcosc/issues/48) |
| 6 | Startup | `PROPOSED`: ≤ 2.0 µs, stretch ≤ 0.8 µs | draft design aims and untrimmed schematic study, #6 |
| 7 | Duty cycle | `PROPOSED`: 48 % to 52 %, stretch 49 % to 51 %, 20 fF load | draft design aims and untrimmed schematic study, #6, follow-up #52 |
| 8 | Jitter | `PROPOSED`: ≤ 0.1 % of the period, stretch ≤ 0.04 % | draft design aims and untrimmed schematic study, #9, follow-up #53 |
| 9 | Active current | `OPEN` | core study #4, full block [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |
| 10 | Standby current | `OPEN` | untrimmed study #6, full block [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |
| 11 | Area | `OPEN` | component sizing #3 and #5, full layout [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |

The draft numbers for rows 5 to 8 came from the
[proposed 1.8 V Sky130 specification](https://github.com/2AMLogic/sky130-rcosc/blob/2355566caa2efd03cf72d71a5097e23c0b468fbd/spec/target-spec.md).
They are design aims for SG13G2. Compliance requires the test conditions in
the target specification.

## Sources

- **PS**: IHP,
  [SG13G2 Process Specification Rev. 1.2](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/v0.3.0/ihp-sg13g2/libs.doc/doc/SG13G2_os_process_spec.pdf)
  (git blob `1142e5e5459c0ff81324a1479985752f8d994c7e` of the copy read from the
  installed release 0.3.0).
- **Models**: ngspice libraries of PDK release 0.3.0: `cornerMOSlv.lib`,
  `cornerRES.lib`, `cornerCAP.lib`, `resistors_mod.lib`.

## Supply: 1.2 V against 3.3 V

| | 1.2 V, `sg13_lv` | 3.3 V, `sg13_hv` |
|---|---|---|
| Threshold, short channel, 27 °C (PS §2) | NMOS 0.43–0.55 V at L = 0.13 µm | NMOS 0.63–0.77 V at L = 0.45 µm |
| Headroom | tighter; checked below | more |
| Current to swing the same capacitance at the same rate, `I = C·V·f` | 1 × | 2.75 × (power 7.6 ×) |
| Minimum gate length | 0.13 µm | longer (0.45 µm device above), so more delay capacitance per unit drive |
| Clock consumer | core logic directly | needs a level shift down to 1.2 V logic |

**Recommendation: 1.2 V ± 10 %.** It is the core logic supply (PS §1), needs no
level shifter and uses the faster devices, which matters because comparator
delay is an error term. The cost is headroom. The current ratio is arithmetic on
the charging term only; no comparator current or delay has been compared between
the two options. The ± 10 % is a proposed operating limit, not a measured one.

**Temperature.** −40 to 125 °C is the range over which PS states its temperature
coefficients were extracted (PS p. 6 and attachment A.af). That is not a
lifetime qualification: PS §2.15 states maximum current densities for 11 years
at 105 °C (attachment A.v gives 20 years at 125 °C for SG13RH only). Electrical
grading up to 125 °C does not show that the block meets a current-density
lifetime there; the layout has to set its current densities with that in mind.

**Gate voltage.** PS limits `sg13_lv` VGS to 1.65 V at 125 °C; 1.32 V is inside.

**Operating-envelope evidence.** The original trim-bank supply sweep recorded
half-supply crossings at 135 held-code schematic points, all at 25 °C. The
enable study covered temperature on the untrimmed schematic with typical
resistors and capacitors. Row 1 awaits 20 consecutive cycles reaching both
10 % and 90 % of VDD at each of the 1,080 extracted held-code points.
[Trim-bank crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/supply.csv) ·
[Enable study](../../sim/enable-startup/records/20261230-133702-9b1a96c/record.md) ·
[Extracted swing and frequency verification](https://github.com/2AMLogic/sg13g2-rcosc/issues/50)

### Comparator headroom at 1.08 V, −40 °C

The balanced mirror branch carries 5 µA. The diode-connected load sets the
drain voltage and the input transistor's source follows the swept gate.
The threshold voltage alone cannot set the common-mode ceiling because the
saturation voltage changes with bias. At each 1 mV step, require at least
0.100 V across the ideal tail source and a nonnegative saturation margin
for the input device. For NMOS the margin is `VDS − VDSS`, using PSP's
operating-point `VDSS`. For PMOS use `VSD − |VDSS|`.

| Input and load | Gate sweep (V) | Passing samples (V) | Limiting samples |
|---|---|---|---|
| `mos_ss` NMOS, diode-connected `mos_ss` PMOS | 0.400–0.970 | 0.487–0.935 | Tail headroom crosses 0.100 V between 0.486 and 0.487 V. Saturation margin crosses zero between 0.935 and 0.936 V. |
| `mos_tt` NMOS, drain fixed at the slow PMOS voltage | 0.400–0.970 | 0.438–0.884 | Tail headroom crosses 0.100 V between 0.437 and 0.438 V. Saturation margin crosses zero between 0.884 and 0.885 V. |
| `mos_ss` PMOS, diode-connected `mos_ss` NMOS | 0–0.490 | 0–0.472 | Tail headroom crosses 0.100 V between 0.472 and 0.473 V. |

At 0.935 and 0.936 V the slow NMOS margins are +0.426 and −0.445 mV.
At 0.960 V, VDS is 79.89 mV and VDSS is 101.06 mV. The fixed-drain
comparison uses 0.589094 V from the slow PMOS load. Its margins at
0.884 and 0.885 V are +0.689 and −0.182 mV. The PMOS tail voltage drops
from 100.77 mV at 0.472 V to 99.91 mV at 0.473 V.

These DC results apply to the probe geometry only. The merged NMOS-input
stage uses a 2/1 µm PMOS mirror with one tenth of the probe's PMOS W/L.
Its common-mode ceiling, gain, delay, output swing and offset require
checks on the actual circuit.

Replay with ngspice-47 and IHP SG13G2 0.3.0. Substitute the PDK's
`libs.tech/ngspice` directory for `$P` and run `ngspice -b probe.cir`.
The columns of `headroom.dat` are gate, source, drain, VDS, VDSS and
saturation margin in volts. The NMOS tail voltage is `v(s)`.

```spice
* Balanced 5 uA mirror branch
.lib $P/models/cornerMOSlv.lib mos_ss
.temp -40
Vdd vdd 0 1.08
Vcm g 0 0.960
XMP d d vdd vdd sg13_lv_pmos w=10u l=0.5u
XMN d g s 0 sg13_lv_nmos w=5u l=0.5u
Ibranch s 0 5u
.control
pre_osdi $P/osdi/psp103.osdi $P/osdi/psp103_nqs.osdi
save v(d) v(s) @n.xmn.nsg13_lv_nmos[vdss]
dc Vcm 0.4 0.97 0.001
let vds = v(d)-v(s)
let vdss = @n.xmn.nsg13_lv_nmos[vdss]
let margin = vds-vdss
set wr_singlescale
wrdata headroom.dat v(s) v(d) vds vdss margin
.endc
.end
```

For the fixed-drain comparison, change `mos_ss` to `mos_tt` and replace
`XMP` with `Vdrain d 0 0.589094`. For the PMOS check, keep `mos_ss` and
replace the three branch cards with the following.

```spice
XMN d d 0 0 sg13_lv_nmos w=5u l=0.5u
XMP d g s vdd sg13_lv_pmos w=10u l=0.5u
Ibranch vdd s 5u
```

In the PMOS control block, replace `n.xmn.nsg13_lv_nmos` with
`n.xmp.nsg13_lv_pmos` in both places, sweep `dc Vcm 0 0.49 0.001`, use
`v(s)-v(d)` for the drain-source magnitude and take the absolute value
of `vdss`. The tail voltage is `1.08 − v(s)`.

## Frequency

16.0 MHz is a program choice: it is the aim the Sky130 sibling proposes, and no evidence
here says it is the best or an easy value. It defines what calibration aims at;
it does not claim the circuit reaches it (#4, #5). The 32.0 MHz stretch is
`OPEN` because nothing shows that the comparator delay allows it.

## Trim step and range

Calibration picks the nearest code, so a step of 0.5 % leaves a residual of at
most 0.25 % (plus measurement resolution). That is half the first-order resistor
drift of the compensated pair below (0.49 % at typical), so a finer step would
not be the largest gain. Cost in codes: at the model corners the compensated
pair below spans −11.0 / +11.0 % in resistance (`rhigh` alone is ± 25 %, `rppd`
± 10 %) and the capacitor ± 10 %, so `f ∝ 1/RC` spans a ratio of
`(1.110·1.1)/(0.890·0.9) = 1.525`, which needs `ln 1.525 / ln 1.005 = 85` codes
at 0.5 % and about 170 at 0.25 %,
before MOS, delay, mismatch and layout margin. The real-switch schematic
sweeps below cover three nominal joint corners. The 0.25 % stretch is `OPEN`.

**Why row 3 is not ratified.** "Strictly monotone at every code" is a matching
claim. C3 grades three deterministic joint corners, which do not include local
mismatch, and the mismatch evidence so far (reconciliation below: one carry, 30
samples) is insufficient to set a population limit.
[#56](https://github.com/2AMLogic/sg13g2-rcosc/issues/56) tracks the population
study and a new decision record defining the population, statistic and pass
rule for review.

For comparison, the ST STM32G431 HSI16 step is 0.2 / 0.3 / 0.4 % (min/typ/max)
for codes that are not a multiple of 64, and −4 / −6 / −8 % at multiples of 64
(DS12589 Rev 6 Table 42). The proposed 0.5 % is coarser than the first figure.
It is finer than the second, which is also a step backwards in frequency.

**Operating codes.** Codes 0 to 255, the range
[record 0005](0005-trim-bank.md) sizes the bank for and the trim-bank study
characterizes. The trim word addresses 0 to 511, but nothing above 255 is
characterized. Within this range, selection of code 0 or 255 fails row 4
even when its frequency is within tolerance.

**Calibration tolerance, ± 0.5 %.** A design choice, not a result. Nearest-code
selection leaves at most about half the local step when the target lies between
two codes, so ± 0.5 % holds for local steps up to about 1 %, twice the row 3
aim. Row 4 therefore does not depend on row 3, while a bank with a step or gap
much coarser than the aim can still fail it.

The interior-code rule keeps a code on either side of the calibration setting
for each corner. The [GF180 sibling](https://github.com/2AMLogic/gf180-rcosc/blob/939dd0846008c5246337dc2fcae8cc08fb5105ce/README.md#L98-L109)
sets a frequency span from its sourced process spread. Here, the span in MHz
stays open pending the switched bank's extracted endpoint measurements.

### Trim span shortfall

[Decision record 0005](0005-trim-bank.md#span-needed-and-the-bits-that-follow)
set a sizing goal of `f(0)/f(255) ≥ 1.73`, including a ± 5 % period allowance
for layout. At 25 °C, 1.20 V and 20 fF output load, the original schematic trim bank
with 50 fF on the timing node and 0.27 fF on each trim node measured
1.6825 (tt/typ/typ), 1.6489 (ff/bcs/bcs) and 1.7090 (ss/wcs/wcs) at its three
reference corners. The [endpoint crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/range.csv)
give 1.6251 to 1.7336 over all 45 joint MOS, resistor and capacitor corners.
43 of the 45 ratios fall below 1.73.

Under those loads the nearest measured codes ran from 26 to 241 across the
45 corners. Using `f = 20 / (rise30 − rise10)`, the largest absolute residual
of these interior codes was 0.1005 % against 16 MHz (tt/wcs/wcs, code 45).
The closest of all 90 endpoints was 2.1609 % away (ff/bcs/bcs, code 255).
At every corner an interior code therefore beats both endpoints. Even if an
unmeasured code is closer or ties, it must be interior and within ± 0.5 %.
This establishes both C4 inequalities for the original schematic at these
loads. [Calibration crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/cal.csv) ·
[Endpoint crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/range.csv)

Complete 256-code sweeps identify the exact C2 code at the three reference
corners. At the other 42, the five neighbouring measurements and two endpoints
leave the exact winner open. The C5 sweep needs that winner at each corner
because it holds the selected code as supply and temperature change.

At ff/bcs/bcs, code 255 gives 15.65425 MHz with the 50 fF timing allowance
and 16.03626 MHz with only the 17.37 fF core-route load. The shift crosses
16 MHz. Circuit geometry also differs between studies. The trim bench uses a
0.5 × 78 µm timing resistor and the enabled schematic uses 0.5 × 60 µm.
Their results cannot establish calibration on the intended integrated block.
[Load crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/loads.csv) ·
[Trim-bench core](../../design/rcosc_core.spice) · [Enabled core](../../design/netlist/rcosc_enabled.spice)

[Record 0010](0010-trim-span-repair.md) resized the bank and fixed MIM. Under
the same nominal wiring allowances its schematic endpoint ratios reached
1.819–1.966 at all 45 corners. With 150 fF on the timing node and 0.27 fF
per trim node, ss/wcs/wcs selected code 0. Row 4 remains proposed until the
intended integrated circuit has a DRC-clean, LVS-matched R+C extraction and
its C2-selected codes meet both C4 limits at all 45 corners.
[Extracted trim-range verification](https://github.com/2AMLogic/sg13g2-rcosc/issues/49)

## Held-code error budget

The budget below estimates how much of the proposed error allowance the
compensated timing resistor in [record 0007](0007-timing-resistor-series-pair.md)
would consume. The schematic supply sweep uses the merged core's single
0.5 × 78 µm `rppd` resistor.
Its uncompensated body drift estimate appears below. Delay, offset and combined
supply and temperature behavior still need evidence on the extracted circuit.

Sign convention: contribution to `e = (f − f_ref)/f_ref`. Terms are combined by
adding the worst negative values together and the worst positive values
together. No root-sum-square and no cancellation between terms is credited.

| Term | Negative | Positive | Evidence | Follow-up |
|---|---|---|---|---|
| Trim residual (assumed) | −0.25 % | +0.25 % | conditional: half of the proposed row 3 step, target between two codes | #5 |
| Resistor drift, compensated pair, resistors at independent corners | −0.97 % | +0.17 % | model arithmetic, bodies only | #3 |
| Capacitor drift (MIM TC1 = 3.6 ppm/K) | −0.04 % | +0.02 % | PS §2.12, first order | #3 |
| Comparator and logic delay, change from the trim point | unevidenced | unevidenced | — | #4 |
| Comparator offset, drift from the trim point | unevidenced | unevidenced | — | #4 |
| Supply (thresholds, switches, charge path) | not in the sum | not in the sum | 25 °C schematic slice only, see reconciliation below | #4, #5 |
| **Sum of the numbered terms, conditional on the trim residual** | **−1.26 %** | **+0.44 %** | | |

The ± 0.25 % trim residual assumes the proposed row 3 step. C4's proposed
± 0.5 % limit admits, for example, an interior nearest code at 16.064 MHz
(+0.4 %). Every sum and headroom figure in this
section assumes ± 0.25 %. With ± 0.5 % instead, the graded-grid sum is
−1.28 / +0.55 % (independent corners −1.51 / +0.69 %), each headroom shrinks by
0.25 % per side, and the graded-grid terms alone exceed ± 1.2 % on the negative
side.

A held code absorbs the value of delay and offset at 25 °C and 1.2 V; only their
change over V and T enters.

Resistor arithmetic. `resistors_mod.lib` and PS §2.8–2.9 give, about 27 °C,
`rppd` TC1 = 170 ppm/K, TC2 = 0.4 ppm/K²; `rhigh` TC1 = −2300, TC2 = 2.1. A
series pair with `rhigh` fraction `x = 170/2470 = 0.069` cancels TC1. Each sheet
resistance is then moved on its own over the release 0.3.0 corners
(`rppd` 234/260/286, `rhigh` 1020/1360/1700 Ω/sq). PS §2.9 gives the narrower
`rhigh` range 1160–1560; the wider model range is used. The script reproduces
the figures (uncompensated `rppd` alone gives −2.04 / +0.94 %; the pair at
typical −0.49 / 0 %):

```python
def R(T, x):
    d = T - 27
    return (1-x)*(1+170e-6*d+0.4e-6*d*d) + x*(1-2300e-6*d+2.1e-6*d*d)
x0 = 170/2470
for x in (0, x0):   # rppd alone, then the typical pair
    e = [(R(25, x)/R(T, x)-1)*100 for T in range(-40, 126)]
    print(x, min(e), max(e))
for hi in (1020, 1360, 1700):
    for pp in (234, 260, 286):
        a, b = (1-x0)*pp/260, x0*hi/1360
        x = b/(a+b)
        e = [(R(25, x)/R(T, x)-1)*100 for T in range(-40, 126)]
        print(hi, pp, min(e), max(e))
```

Not in the figures: resistor end resistance (PS gives −950 ppm/K for `rppd`
ends; its share depends on the width and length not yet chosen), voltage
coefficient, self-heating, mismatch and layout.

The −0.97 / +0.17 % row moves the two sheet resistances independently. The
graded grid (CT) does not: `res_{typ,bcs,wcs}` move them together, and on those
three the pair's drift is at worst −0.74 / +0.03 %. The conditional sum on the
graded grid is then −1.03 / +0.30 %. The independent-corner figures are a wider
margin view that no graded run reproduces.

The compensated-pair estimate leaves the following margins within the proposed limits.

- ± 2.5 % would leave, on the graded grid, at most −1.47 / +2.20 % for delay,
  offset and supply together (independent corners: −1.24 / +2.06 %). On the
  negative side, 1.47 % of a 62.5 ns period is 0.92 ns of delay change.
- ± 1.2 % would leave only −0.17 / +0.90 % on the graded grid. With independent
  resistor corners the numbered terms alone exceed it on the negative side
  (−1.26 %).

### Reconciliation with the trim-bank study, 2026-12-31

The [trim-bank study](../../sim/trim-bank/records/20261230-131945-5c49ccb/record.md)
was merged after the budget above was written. It is schematic simulation with
transistor switches and ideal static trim drives, a 20 fF output load, 50 fF
on the timing node and 0.27 fF on each trim node. These capacitances model
layout loading before extraction of the switched bank.

**Held-code supply error.** At 25 °C, each of the 45 joint MOS, resistor and
capacitor corners held its nearest measured 1.20 V code at 1.08, 1.20 and 1.32 V.
Against the 16.0 MHz reference of C5, error ranged from −6.165 % at
fs/bcs/bcs, code 213, 1.08 V to +6.513 % at ff/wcs/wcs, code 75, 1.32 V.
At tt/typ/typ, code 108 gives 15.3462 MHz at 1.08 V and 16.6770 MHz
at 1.32 V, or −4.09 % and +4.23 %. Every corner exceeded ± 2.5 % at one
or more supplies. The
[raw crossings](../../sim/trim-bank/records/20261230-131945-5c49ccb/supply.csv)
give `f = 20 / (rise30 − rise10)` for the real-switch runs. Both proposed
limits are retained. [#48](https://github.com/2AMLogic/sg13g2-rcosc/issues/48)
tracks schematic repair, and [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50)
tracks verification over the full extracted C5 grid.

**Trim step and mismatch.** Every nominal adjacent step over codes 0–255 has the
same sign and is at most 0.5 % at the three corners simulated, at 25 °C and
1.20 V. 30 paired mismatch samples of the 127 → 128 carry (tt, typical R and C,
25 °C, 1.20 V) give steps of 0.183 to 0.216 % with no reversal. This is
evidence for one carry at one process point, not for every code or for a
population. Row 3 still needs a record that defines population, statistic and
pass rule, and stays `PROPOSED`.

## Startup, duty cycle and jitter characterization

The [enable/startup study](../../sim/enable-startup/records/20261230-133702-9b1a96c/record.md)
used the untrimmed enabled oscillator schematic with 17.37 fF on the timing
node, 20 fF on the output, typical resistor and capacitor models, and all five
MOS corners at −40, 27 and 125 °C and 1.08, 1.20 and 1.32 V. The longest
observed startup was 156.72 ns. Duty ranged from 43.585 % to 49.860 %, with
18 of 45 points below the proposed 48 % minimum. C6 and C7 each require
all 1,080 points of the C5 grid on the extracted circuit at held trim codes.
C6 covers all five enabled segments per point. C7 requires at least one
complete cycle in the full final microsecond of the first segment.
[#52](https://github.com/2AMLogic/sg13g2-rcosc/issues/52) tracks the duty measurement
on that circuit and the repair of a confirmed miss.

The [jitter study](../../sim/period-jitter/records/20261230-215707-f2fa20b/record.md)
used the same untrimmed schematic and loads, with no supply noise. Its
seven-point estimate exceeded 0.1 % at five points and 0.04 % at all seven.
The largest estimate was 0.2073 % at ff/bcs/bcs, 125 °C and 1.32 V.
[Record 0009](0009-period-jitter.md) describes the method and its limitations.
C8 awaits a held-code study on the extracted circuit.
[#53](https://github.com/2AMLogic/sg13g2-rcosc/issues/53) tracks that study and the
repair of a confirmed miss.

### Grading conditions for startup and jitter

**Startup horizon, 4.0 µs.** Record 0006 ends enabled segments after 1.5 to
2 µs. A startup at the 2.0 µs limit then has no room for the ten good cycles
that must follow it (0.625 µs at 16 MHz), so a passing circuit would grade as a
non-start. The 4.0 µs horizon leaves 2.0 µs after the limit, enough for eleven
periods at any frequency above 5.5 MHz.

**Jitter points.** The mandatory set takes every joint corner at the three
supplies and at −40, 25 and 125 °C. The schematic estimates vary with all of
these, and a chosen subset could decide the grade: two extreme points at −40 °C
are under 0.1 % while ff/bcs/bcs at 125 °C gives 0.2073 %. The set does not
cover the intermediate temperatures of C5, and a result says so. The interval
and band are those of the record 0009 study.

## Market comparison

16 MHz on-die RC oscillators, from their datasheets (read 2026-12-29):

- ST STM32G431 HSI16
  ([DS12589](https://www.st.com/resource/en/datasheet/stm32g431kb.pdf) Rev 6,
  Table 42): 15.88 to 16.08 MHz at 3.0 V, 30 °C; drift −2 / +1.5 % over
  −40 to 125 °C and −0.1 / +0.05 % over VDD 1.62 to 3.6 V.
- TI MSP430FR5994 DCO
  ([SLASE54D](https://www.ti.com/lit/ds/symlink/msp430fr5994.pdf), DCO frequency
  table): 16 MHz ± 3.5 %, trimmed, over the recommended supply and temperature
  ranges (1.8 to 3.6 V, −40 to 85 °C).

Those supply figures are input ranges; row 1 is a ± 10 % regulated core rail,
so the two are not comparable. The process and calibration flow differ too. The
[GF180 sibling](https://github.com/2AMLogic/gf180-rcosc/blob/939dd0846008c5246337dc2fcae8cc08fb5105ce/README.md#L98-L109)
ratified −10.8 / +8.8 % free-running, code held, over −40 to 85 °C and
VDD ± 10 %, trimmed at 27 °C, with uncompensated resistor drift. None of these
shows that this block can meet ± 2.5 %. The vendor parts hold a few percent in
other processes; the sibling's ratified bound is far wider.

The catalog can list the 16 MHz calibration aim and the proposed row 5 limits
with the disclosed schematic miss. A verified held-code accuracy claim
requires schematic repair and an extracted C5 grade.
[Schematic repair](https://github.com/2AMLogic/sg13g2-rcosc/issues/48) ·
[Extracted verification](https://github.com/2AMLogic/sg13g2-rcosc/issues/50)

## Verification conditions

Defined per row in the spec (CT, C1–C11). The held-code protocol and the startup
definition follow the
[Sky130 proposed spec](https://github.com/2AMLogic/sky130-rcosc/blob/2355566caa2efd03cf72d71a5097e23c0b468fbd/spec/target-spec.md)
as prior art. Grading on the extracted netlist is required because
`gf180-rcosc` ran far slow after extraction. No statistical criterion is set:
the mismatch evidence covers one carry only, not enough to set a population
limit. Row 3, which
needs one, is therefore `PROPOSED`.

## Follow-up

- [#48](https://github.com/2AMLogic/sg13g2-rcosc/issues/48) tracks held-code
  accuracy repair. #3 and #4 provide resistor and comparator evidence.
- [#49](https://github.com/2AMLogic/sg13g2-rcosc/issues/49) tracks trim span and
  layout margin. #5 supplies the schematic bank and initial mismatch evidence.
- #6 and #9 supply startup, duty cycle, standby and jitter characterization.
- [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50) tracks the extracted
  held-code frequency grade, [#52](https://github.com/2AMLogic/sg13g2-rcosc/issues/52)
  duty cycle and [#53](https://github.com/2AMLogic/sg13g2-rcosc/issues/53) jitter.
- [#56](https://github.com/2AMLogic/sg13g2-rcosc/issues/56) tracks population
  mismatch and a statistical rule for row 3.
- [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) tracks active and
  standby current on the extracted oscillator and the full layout bounding box
  for rows 9–11. The input studies cover the core (#4), untrimmed standby (#6)
  and component sizing (#3 and #5).
