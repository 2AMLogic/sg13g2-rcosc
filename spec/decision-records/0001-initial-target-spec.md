# 0001 — Initial target specification

Status: RATIFIED (partial: the target values of rows 1 to 4; all else OPEN)
Date: 2026-12-28
Issue: #1
Classification: sets spec rows and bounds, so it needs an EE review and a market
review.

## Decision

Adopt [`spec/target-spec.md`](../target-spec.md): 1.2 V ± 10 % with `sg13_lv`
devices over −40 to 125 °C, 16.0 MHz after trim, a ≤ 0.5 % monotone trim step
and a no-end-code trim rule. Every performance bound that depends on circuit
evidence is `OPEN`, including the held-code frequency error that the draft put
at ± 2.5 %.

## Summary by row

| # | Row | Outcome | Basis |
|---|---|---|---|
| 1 | Supply, temperature | 1.2 V ± 10 %, −40 to 125 °C | process spec, DC headroom check below |
| 2 | Frequency | 16.0 MHz; stretch `OPEN` (draft: 32.0 MHz) | program choice |
| 3 | Trim step | ≤ 0.5 %, monotone; stretch `OPEN` (draft: ≤ 0.25 %) | proposed design limit, arithmetic below |
| 4 | Trim range | rule; span `OPEN` | definitional |
| 5 | Held-code error | `OPEN` (draft: ± 2.5 %, stretch ± 1.2 %) | budget below has unevidenced terms |
| 6 | Startup | `OPEN` (draft: ≤ 2.0 µs / 0.8 µs) | no evidence, #6 |
| 7 | Duty cycle | `OPEN` (draft: 48–52 % / 49–51 %) | no evidence, #6 |
| 8 | Jitter | `OPEN` (draft: ≤ 0.1 % / 0.04 %) | sibling's engineering choice, no evidence, #9 |
| 9 | Active current | `OPEN` | #4 |
| 10 | Standby current | `OPEN` | #6 |
| 11 | Area | `OPEN` | #3, #5 |

The draft numbers for rows 5 to 8 came from a proposed 1.8 V Sky130 design. They
are not carried as targets here; this table keeps them visible as design aims
that have no standing.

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
coefficients were extracted (PS p. 6 and attachment A.af).

**Gate voltage.** PS limits `sg13_lv` VGS to 1.65 V at 125 °C; 1.32 V is inside.

### Comparator headroom at 1.08 V, −40 °C

Modelled characterization probe (one operating point per deck, schematic
devices, not graded evidence): PDK 0.3.0, ngspice-47, `psp103.osdi`, `.temp -40`,
`mos_ss` and `mos_tt`. Diode-connected devices at 5 µA: NMOS W/L = 5/0.5 µm,
source 0.1 V above bulk (input device on a tail source); PMOS W/L = 10/0.5 µm.

| Quantity (V) | `mos_ss` | `mos_tt` |
|---|---|---|
| NMOS VGS, source lifted | 0.390 | 0.343 |
| NMOS Vth, source lifted | 0.369 | 0.322 |
| NMOS VGS, source grounded | 0.379 | 0.332 |
| NMOS VDS,sat | 0.096 | 0.098 |
| PMOS VSG | 0.491 | 0.446 |
| PMOS \|Vth\| | 0.439 | 0.395 |
| PMOS VSD,sat | 0.105 | 0.106 |

Input common-mode range of a single-stage comparator with a mirror load, with a
0.1 V allowance for the tail device:

- NMOS inputs: from `0.1 + VGSn` to `VDD − VSGp + Vthn`. At `mos_ss`:
  0.49 to 0.96 V (0.45 to 0.89 of VDD). With typical NMOS and slow PMOS
  (combined from the two columns, not a separate run): 0.44 to 0.91 V.
- PMOS inputs: from `max(0, VGSn − |Vthp|)` to `VDD − VSDsat − VSGp`. At
  `mos_ss`: 0 to 0.48 V.

So a DC input window exists at this point for either polarity. **Established:**
DC common-mode headroom of a simple input stage with L = 0.5 µm. **Not
established:** comparator delay, output-stage swing, gain, offset, the chosen
topology (it may need a stacked or rail-to-rail stage), or devices near minimum
length, whose threshold PS shows to be much higher. #4 carries these checks.
Row 5 and row 9 depend on them and are `OPEN`. If #4 finds that 1.2 V does not
work, a later record revises row 1.

Deck for `mos_ss` (`$P` = the PDK's `libs.tech/ngspice`; for typical replace
`mos_ss` with `mos_tt`):

```
* headroom probe
.lib $P/models/cornerMOSlv.lib mos_ss
.temp -40
Vs s 0 0.1
In1 0 gn 5u
XMN gn gn s 0 sg13_lv_nmos w=5u l=0.5u
In0 0 gn0 5u
XMN0 gn0 gn0 0 0 sg13_lv_nmos w=5u l=0.5u
Vdd vdd 0 1.08
XMP gp gp vdd vdd sg13_lv_pmos w=10u l=0.5u
Ip gp 0 5u
.control
pre_osdi $P/osdi/psp103.osdi $P/osdi/psp103_nqs.osdi
op
print v(gn)-v(s) v(gn0) v(vdd)-v(gp)
print @n.xmn.nsg13_lv_nmos[vth] @n.xmn.nsg13_lv_nmos[vdss]
print @n.xmp.nsg13_lv_pmos[vth] @n.xmp.nsg13_lv_pmos[vdss]
.endc
.end
```

## Frequency

16.0 MHz is a program choice: it is the aim the Sky130 sibling proposes, and no evidence
here says it is the best or an easy value. It defines what calibration aims at;
it does not claim the circuit reaches it (#4, #5). The 32.0 MHz stretch is
`OPEN` because nothing shows that the comparator delay allows it.

## Trim step and range

Calibration picks the nearest code, so a step of 0.5 % leaves a residual of at
most 0.25 % (plus measurement resolution). That is half the first-order resistor
drift of the compensated pair below (0.49 % at typical), so a finer step would
not be the largest gain. Cost in codes: with resistance and capacitance each
± 10 % (PS, models), `f ∝ 1/RC` spans a ratio of `(1.1·1.1)/(0.9·0.9) = 1.49`,
which needs `ln 1.49 / ln 1.005 = 81` codes at 0.5 % and about 161 at 0.25 %,
before MOS, delay, mismatch and layout margin. This is a proposed design limit;
monotonicity with a real switch bank is not shown (#5), and the sibling designs
had trouble with it. The 0.25 % stretch is `OPEN`.

The no-end-code rule is definitional: it keeps a code on each side of every
corner. The span in MHz follows from #5.

## Held-code error budget

Why the row is `OPEN`: three terms have no evidence here.

Sign convention: contribution to `e = (f − f_ref)/f_ref`. Terms are combined by
adding the worst negative values together and the worst positive values
together. No root-sum-square and no cancellation between terms is credited.

| Term | Negative | Positive | Evidence | Follow-up |
|---|---|---|---|---|
| Trim residual | −0.25 % | +0.25 % | half of the row 3 step | #5 |
| Resistor drift, compensated pair, resistors at independent corners | −0.97 % | +0.17 % | model arithmetic, bodies only | #3 |
| Capacitor drift (MIM TC1 = 3.6 ppm/K) | −0.04 % | +0.02 % | PS §2.12, first order | #3 |
| Comparator and logic delay, change from the trim point | unevidenced | unevidenced | — | #4 |
| Comparator offset, drift from the trim point | unevidenced | unevidenced | — | #4 |
| Supply (thresholds, switches, charge path) | unevidenced | unevidenced | — | #4, #5 |
| **Sum of evidenced terms** | **−1.26 %** | **+0.44 %** | | |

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

What this says about the draft bounds, without ratifying either:

- ± 2.5 % would leave at most −1.24 / +2.06 % for delay, offset and supply
  together. On the negative side, 1.24 % of a 62.5 ns period is 0.78 ns of
  delay change.
- ± 1.2 % is already exceeded on the negative side by the evidenced terms at the
  worst resistor corner (−1.26 %). It would need a tighter resistor result, a
  finer trim or a narrower range.

## Market comparison

ST DS9826 Rev 6 Table 43 (48 MHz HSI48, factory calibrated), as reported in the
[GF180 sibling's source record](https://github.com/2AMLogic/gf180-rcosc/blob/939dd0846008c5246337dc2fcae8cc08fb5105ce/spec/decision-records/0003-pdk-sourced-process-spread-tcr-and-iq.md):
−2.8 / +2.9 % at 25 °C, and −4.9 / +4.7 % over −40 to 105 °C. That is a different
frequency, process and calibration flow, and the figures were not re-read from
the datasheet for this record. The
[GF180 sibling](https://github.com/2AMLogic/gf180-rcosc/blob/939dd0846008c5246337dc2fcae8cc08fb5105ce/README.md#L98-L109)
ratified −10.8 / +8.8 % free-running, code held, over −40 to 85 °C and
VDD ± 10 %, trimmed at 27 °C, with uncompensated resistor drift. Neither
supports ± 2.5 % for this block; they show that it would be an ambitious bound.

The market consequence of this record: it offers **no frequency accuracy figure**
until #3 and #4 supply evidence.

## Verification conditions

Defined per row in the spec (CT, C1–C11). The held-code protocol and the startup
definition follow the
[Sky130 proposed spec](https://github.com/2AMLogic/sky130-rcosc/blob/2355566caa2efd03cf72d71a5097e23c0b468fbd/spec/target-spec.md)
as prior art. Grading on the extracted netlist is required because
`gf180-rcosc` ran far slow after extraction. No statistical criterion applies:
there is no mismatch evidence from which to set a population limit.

## Follow-up

- #3 resistor drift and pair; #4 headroom, delay, supply, active current;
  #5 trim step, span, monotonicity; #6 startup, duty, standby; #9 jitter.
- #4 to #6 already assume 1.2 V and 16 MHz, so their conditions do not change.
  Their mentions of draft stretch or startup and duty numbers are design aims
  only.
