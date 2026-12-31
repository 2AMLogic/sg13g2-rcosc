# 0009 — Period jitter: method, schematic result, and why no bound is set yet

Status: proposed
Date: 2026-12-30
Issue: #9
Classification: it concerns the jitter row of the target specification and
proposes to leave it without a number, so it takes both an EE and a market
review.

## Proposal

**Do not set a bound for RMS period jitter yet. The row stays `OPEN`.**

The draft figure of ≤ 0.1 % (stretch 0.04 %) must not be carried forward as a
target that is expected to be met: the schematic circuit exceeds 0.1 % at five
of the seven corners simulated, and reaches the 0.04 % stretch at none.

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

## Why this does not support a bound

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

## What would set it

Repeat this study on the extracted netlist with the trim bank in, at the held
code, over the grid the spec adopts; then set the bound from the worst corner
with a stated margin. A design change to lower the figure would start with the
comparators and the reference-ladder filtering.

## Spec status

This study proposed leaving row 8 `OPEN`. The 2026-12-31 ruling recorded in
[decision record 0001](0001-initial-target-spec.md) retains ≤ 0.1 % of the period
and the ≤ 0.04 % stretch as proposed design aims. The schematic results above
remain evidence for the untrimmed circuit. C8 requires an extracted circuit
with the trim code held.
