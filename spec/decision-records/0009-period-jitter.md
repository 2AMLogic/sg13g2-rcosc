# 0009 — Period jitter on the untrimmed schematic

Status: proposed
Date: 2026-12-30
Issue: #9
Classification: the recommendation concerns a spec row and takes both an EE
and a market review.

## Superseded recommendation (2026-12-30)

This study recommended leaving row 8 `OPEN` because the untrimmed schematic
exceeded 0.1 % at five of seven points and 0.04 % at all seven. Decision
record 0001 superseded that recommendation. [Current row status](#spec-status)

## Evidence

Integrated oscillator, **schematic**, no trim bank (so no trim code), 20 fF
on the output, 17.37 fF on the timing pin, no supply noise. RMS of one period
about its mean, observation about 1 s. Record under
[`sim/period-jitter/records/`](../../sim/period-jitter/records/); method in
[`sim/period-jitter/README.md`](../../sim/period-jitter/README.md).

| MOS / R / C | °C | VDD | jitter, % of period | RMS (ps) |
|---|---:|---:|---:|---:|
| tt/typ/typ | 27 | 1.20 | 0.111 | 68.5 |
| ss/wcs/wcs | 125 | 1.08 | 0.153 | 114 |
| ss/wcs/wcs | −40 | 1.08 | 0.090 | 74 |
| ff/bcs/bcs | 125 | 1.32 | 0.207 | 69 |
| ff/bcs/bcs | −40 | 1.32 | 0.099 | 47 |
| sf/typ/typ | 125 | 1.08 | 0.157 | 93 |
| fs/typ/typ | 125 | 1.08 | 0.196 | 101 |

The comparators' input pairs and loads and the reference-ladder resistors are
the largest contributors at the nominal corner.

The method's predictions agree with direct `trnoise` transients within 5.4 %,
and a run with half the timestep and twice the phases within 0.5 %. One
declared check fails (the fitted spectrum form, at a few bias points of one
startup device that carry under 2e-6 of the variance); see the record's notes.

## Limits of the schematic evidence

1. **Not the graded circuit.** The spec grades the extracted netlist with the
   trim code held. There is no extraction, and the trim bank is not in the
   integrated netlist. Wiring capacitance and the bank both change the timing
   node.
2. **Seven corners**, chosen as process, temperature and supply extremes, of
   the joint grid. The largest of the seven is not shown to be the largest of
   all.
3. **Flicker noise under switching is assumed**, not verified: quasi-static,
   with the PDK's own flicker parameters. It is the smaller part of the sigma
   at every corner (see the record).
4. **Model noise only.** Induced gate noise is not included, and the foundry
   models' noise accuracy is not something this repo can check.
5. **No supply noise**, which in use may well exceed the device noise.

## Verification and repair

Repeat this study on the extracted netlist with the trim bank in, at the held
code, over the C8 grid. Compare the worst point against each proposed limit.
A design change to lower the figure would start with the comparators and the
reference-ladder filtering. [Held-code jitter verification and repair](https://github.com/2AMLogic/sg13g2-rcosc/issues/53)

## Spec status

Row 8 is `PROPOSED`. The 2026-12-31 ruling retains a target of ≤ 0.1 % of the
period and a stretch of ≤ 0.04 %. C8 grades each on the extracted circuit
with the trim code held. [Decision record 0001](0001-initial-target-spec.md)
