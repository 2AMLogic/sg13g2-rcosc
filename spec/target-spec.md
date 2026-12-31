# sg13g2-rcosc target specification

Status: RATIFIED for rows 1, 2 and 4 only. Rows 3 and 5 to 8 are PROPOSED, including the stretch values in rows 5 to 8. Rows 9 to 11 are OPEN.

Rationale, sources and arithmetic:
[decision record 0001](decision-records/0001-initial-target-spec.md). This file
states the bounds and how they are graded. A row marked `OPEN` awaits a
numerical target. A row marked `PROPOSED` sets a design aim that awaits
ratification. The last column links the evidence and follow-up for each row.

No row has been shown to be met under the extracted-netlist grading conditions.
The available schematic results characterize parts of the design (see CT,
Stage).

## Rows

| # | Parameter | Target | Stretch | Status | Conditions | Evidence and follow-up |
|---|---|---|---|---|---|---|
| 1 | Supply and temperature range | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C | — | RATIFIED | C1 | comparator delay and supply sensitivity, #4 |
| 2 | Output frequency after trim | 16.0 MHz | OPEN | RATIFIED | C2 | #4, #5 |
| 3 | Trim step | ≤ 0.5 % per code, strictly monotone at every code | OPEN | PROPOSED | C3 | population mismatch evidence and a statistical rule, #5 |
| 4 | Trim range | Every joint MOS, resistor and capacitor corner calibrates to within ± 0.5 % of 16.0 MHz on a code from 1 to 254 (operating codes 0 to 255, ends excluded). Span in MHz OPEN | — | RATIFIED | C4 | #5, span repair [#49](https://github.com/2AMLogic/sg13g2-rcosc/issues/49) |
| 5 | Frequency error with the code held (one trim at 25 °C, nominal supply) | ± 2.5 % over supply and temperature | ± 1.2 % | PROPOSED | C5 | #3, #4, #5, held-code repair [#48](https://github.com/2AMLogic/sg13g2-rcosc/issues/48), extracted grade [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50) |
| 6 | Startup from enable | ≤ 2.0 µs | ≤ 0.8 µs | PROPOSED | C6 | #6 |
| 7 | Output duty cycle | 48 % to 52 %, 20 fF load | 49 % to 51 % | PROPOSED | C7 | #6, held-code follow-up [#52](https://github.com/2AMLogic/sg13g2-rcosc/issues/52) |
| 8 | RMS period jitter | ≤ 0.1 % of the period | ≤ 0.04 % | PROPOSED | C8 | #9, held-code follow-up [#53](https://github.com/2AMLogic/sg13g2-rcosc/issues/53) |
| 9 | Active supply current | OPEN | — | OPEN | C9 | #4 |
| 10 | Standby supply current | OPEN | — | OPEN | C10 | #6 |
| 11 | Area | OPEN | — | OPEN | C11 | #3, #5 |

## Common test conditions (CT)

These apply to every row unless its own condition says otherwise.

- **Supply.** DC, 1.08 / 1.20 / 1.32 V. No supply ripple or noise is applied.
- **Temperature.** −40 to 125 °C, device temperature equal to the stated value
  (no self-heating).
- **Joint corners.** Every combination of MOS `mos_{tt,ss,ff,sf,fs}`, resistor
  `res_{typ,bcs,wcs}` and capacitor `cap_{typ,bcs,wcs}`: 45 joint corners. The
  typical joint corner is `mos_tt` / `res_typ` / `cap_typ`.
- **PDK.** IHP SG13G2 release 0.3.0. A record names the release it used.
- **Load.** 20 fF on the output.
- **Trim codes.** The operating codes are 0 to 255. Selection, step and range
  rules use these codes only, so 0 is the first code and 255 the last. The trim
  word is 9 bits wide; codes 256 to 511 are outside the operating range, and no
  row may be met by using them.
- **Stage.** Pass or fail is decided on the extracted netlist (resistance and
  capacitance parasitics) of a DRC-clean, LVS-matched layout. Schematic results
  are characterization: they carry a stated parasitic allowance and do not show
  that a row is met.
- **Statistics.** No ratified row has a statistical pass rule. Rows are graded on
  deterministic corners. Local mismatch is not covered by these corners; any
  quoted figure says so. A statistical rule needs a new decision record that
  defines the population, statistic and pass rule. Row 3 stays `PROPOSED` until
  such a record exists, because monotonicity depends on local mismatch.

## Conditions, measured quantities and pass rules

**C1 — Supply and temperature range.** This row is the operating range over which
other rows are graded; load, corners and stage are those of each graded row.
It passes when both of these hold:

- every graded row passes over the whole range;
- the block oscillates at every point of the C5 grid (24 supply and temperature
  points on each of the 45 joint corners), with each corner's C2 code held. At
  each point, at least 20 consecutive complete cycles (rising 50 %-of-VDD
  crossing to the next) in steady state each reach at least 90 % of VDD and at
  most 10 % of VDD. CT load and stage. This rule sets no frequency limit; that
  is row 5.

The ± 10 % is a
tolerance on a regulated core rail, which the integrator's regulator has to
meet. It is not a wide input-voltage range.

**C2 — Output frequency after trim.** `f` is (number of full cycles) / (time
between the first and last rising 50 %-of-VDD crossings) of the output, over at
least 20 cycles in steady state. At 25 °C, 1.20 V, for each of the 45 joint
corners, the operating code (CT) whose `f` is nearest 16.0 MHz is selected (a
tie takes the lower code). 16.0 MHz is the
calibration aim and the reference frequency; the accuracy of the result is
row 5 and the residual at calibration is limited by C4. CT load and stage.

**C3 — Trim step (proposed).** At 25 °C, 1.20 V, CT load and stage. For every adjacent pair
of operating codes (`c` = 0 to 254), `s = (f(c+1) − f(c)) / f(c)`, with `f` as in C2. Simulated at the typical,
fastest and slowest joint corners, with the record showing why the last two are
the extremes. Passes when every `s` has the same sign and `0 < |s| ≤ 0.5 %`.
No subset of codes counts. Local mismatch at the largest segment or carry
boundary is reported, not graded. These deterministic corners cannot show
monotonicity under local mismatch, so this rule is not sufficient to ratify the
row (see CT, Statistics).

**C4 — Trim range.** At 25 °C, 1.20 V, CT load and stage, all 45 joint corners,
selection as in C2. Passes when no selected code is 0 or 255 and
each selected code has `|f/16 MHz − 1| ≤ 0.5 %`. This tolerance belongs to row 4
and does not depend on row 3 being ratified.

In the schematic trim-bank study, under its assumed loads, the nearest
*measured* code at each corner was interior and within the calibration
tolerance. All codes were measured at three corners only, so C2 selection over
codes 0 to 255 is not established at the other 42. It fell short of the separate 1.73 sizing ratio from
[record 0005](decision-records/0005-trim-bank.md#span-needed-and-the-bits-that-follow)
at the three reference corners. The endpoint measurements and layout margin
are documented in [record 0001](decision-records/0001-initial-target-spec.md#trim-span-shortfall).

**C5 — Held-code frequency error.**

- Reference `f_ref` = 16.0 MHz. Trim condition 25 °C, 1.20 V.
- An *instance* is one joint corner. Each instance gets its code by the C2 rule
  (a tie takes the lower code). The code is then fixed for the whole sweep of
  that instance; it is never re-chosen with temperature or supply.
- Sweep per instance: 1.08 / 1.20 / 1.32 V × −40, −15, 0, 25, 55, 85, 105,
  125 °C (24 points; 1080 over all instances).
- Error `e = (f(V,T) − f_ref) / f_ref`. The trim residual is therefore included.
- A bound `[−L, +L]` passes when every point of every instance is inside it.
  The result quotes the minimum and maximum `e`, with trim point, code held,
  V and T range, joint corners and schematic or extracted.

The schematic supply sweep at 25 °C falls outside the proposed limits.
[Record 0001](decision-records/0001-initial-target-spec.md#reconciliation-with-the-trim-bank-study-2026-12-31)
documents the test conditions and error.

**C6 — Startup from enable.** Time from the rising 50 % crossing of `EN` to the
end of the first output cycle from which every later complete cycle of that
enabled segment is good, as defined in
[decision record 0006](decision-records/0006-enable-startup-and-standby-definitions.md)
(Startup). A cycle runs from one rising 50 %-of-VDD crossing to the next.
`T_final` is the mean period of the last 10 complete cycles of the same segment
of the same run. A cycle is good when its *period* is within ± 5 % of `T_final`
and it reaches at least 90 % of VDD and at most 10 % of VDD (limits included).
Every enable segment must clear record 0006's non-start checks and meet the
time limit for the target or stretch being assessed. Use CT supply,
temperature, corners, load and stage, with the code held as in C5. Record 0006
defines the disabled durations and the short-pulse check.

*Horizon.* For grading this row, every enabled segment lasts at least 4.0 µs
after its rising `EN` crossing, in place of record 0006's 1.5 µs and 2 µs. This
leaves 2.0 µs after the latest passing startup for the ten confirming cycles.
The short disables stay 20 ns: the first follows 4.0 µs of operation, the next
three follow 4.0 µs plus 16, 32 and 48 ns of enabled time, and the final segment
lasts 4.0 µs. A segment with a shorter horizon is an incomplete grade. The runs
already recorded under record 0006 are unchanged.

**C7 — Output duty cycle.** Measure high time / period at 50 %-of-VDD crossings
for every complete cycle in the last 1 µs of the first enabled segment, as in
record 0006. Report the minimum and maximum. Every measured cycle must fall
inside the stated interval, including its endpoints. Use CT supply,
temperature, corners, load and stage, with the code held as in C5.

**C8 — RMS period jitter.** Standard deviation of the period / mean period from
device noise, by the method of
[record 0009](decision-records/0009-period-jitter.md) (noise spectra carried
into the period). Each test point must be at or below the applicable limit. Use
CT load and stage, with the code held as in C5 and no supply noise.

- *Mandatory points:* all 45 joint corners × 1.08 / 1.20 / 1.32 V × −40, 25,
  125 °C (405 points).
- *Observation interval:* 1 s of consecutive periods, so flicker noise is
  integrated from 1 Hz.
- *Noise bandwidth:* device noise spectra from 1 Hz to 1 GHz.

A mandatory point that is missing, fails to simulate or does not oscillate
makes the grade incomplete, and an incomplete grade does not pass. Any point
above a limit fails that limit. Record 0009 documents the method's omissions and
the schematic study.

**C9 — Active supply current.** Mean current from the block's VDD over an integer
number of steady cycles, including bias, trim bank, output buffer and the 20 fF
load. CT supply, temperature, corners and stage, code held as in C5.

**C10 — Standby supply current.** Mean current from VDD with `EN` low, after
successive averaging windows agree within a declared tolerance, including
junction and gate leakage as modelled. CT supply, temperature, corners and
stage; 20 fF load (it draws no DC current).

**C11 — Area.** Bounding box of the block including bias, trim bank and output
stage, excluding pads and ESD, in µm², from a DRC-clean, LVS-matched layout.
Supply, temperature, corners and load do not apply to a geometric quantity.
