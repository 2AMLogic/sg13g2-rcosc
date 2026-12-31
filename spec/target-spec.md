# sg13g2-rcosc target specification

Status: RATIFIED for row 2 only. Rows 1 and 3 to 8 are PROPOSED, including the stretch values in rows 5 to 8. Rows 9 to 11 are OPEN.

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
| 1 | Supply and temperature range | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C | — | PROPOSED | C1 | comparator delay, #4, extracted held-code swing [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50) |
| 2 | Output frequency after trim | 16.0 MHz | OPEN | RATIFIED | C2 | #4, #5 |
| 3 | Trim step | ≤ 0.5 % per code, strictly monotone at every code | OPEN | PROPOSED | C3 | single carry in #5, population mismatch and pass rule [#56](https://github.com/2AMLogic/sg13g2-rcosc/issues/56) |
| 4 | Trim range | Every joint MOS, resistor and capacitor corner calibrates to within ± 0.5 % of 16.0 MHz on a code from 1 to 254 (operating codes 0 to 255, ends excluded). Span in MHz OPEN | — | PROPOSED | C4 | #5, extracted trim range [#49](https://github.com/2AMLogic/sg13g2-rcosc/issues/49) |
| 5 | Frequency error with the code held (one trim at 25 °C, nominal supply) | ± 2.5 % over supply and temperature | ± 1.2 % | PROPOSED | C5 | #3, #4, #5, held-code repair [#48](https://github.com/2AMLogic/sg13g2-rcosc/issues/48), extracted grade [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50) |
| 6 | Startup from enable | ≤ 2.0 µs | ≤ 0.8 µs | PROPOSED | C6 | #6 |
| 7 | Output duty cycle | 48 % to 52 %, 20 fF load | 49 % to 51 % | PROPOSED | C7 | #6, held-code follow-up [#52](https://github.com/2AMLogic/sg13g2-rcosc/issues/52) |
| 8 | RMS period jitter | ≤ 0.1 % of the period | ≤ 0.04 % | PROPOSED | C8 | #9, held-code follow-up [#53](https://github.com/2AMLogic/sg13g2-rcosc/issues/53) |
| 9 | Active supply current | OPEN | — | OPEN | C9 | core current in #4, full-block active current [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |
| 10 | Standby supply current | OPEN | — | OPEN | C10 | untrimmed standby in #6, full-block standby current [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |
| 11 | Area | OPEN | — | OPEN | C11 | resistor and trim sizing in #3 and #5, full layout area [#57](https://github.com/2AMLogic/sg13g2-rcosc/issues/57) |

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

**C1 — Supply and temperature range (proposed).** The integrator supplies a
regulated 1.2 V core rail within ± 10 %. C2, the only ratified row, selects
one code per joint corner at 25 °C and 1.20 V. C4 separately evaluates the
proposed interior-code and residual limits at that calibration point.

For C1, hold each corner's C2 code and test oscillation on the extracted block
with the CT load. C1 passes when all 1,080 points of the C5 grid (24 supply
and temperature points at each of 45 joint corners) show at least 20 consecutive
complete steady-state cycles. Each cycle, from one rising 50 %-of-VDD crossing
to the next, must reach at least 90 % of VDD and fall to at most 10 % of VDD.
Grade held-code frequency error separately under C5.

**C2 — Output frequency after trim.** `f` is (number of full cycles) / (time
between the first and last rising 50 %-of-VDD crossings) of the output, over at
least 20 cycles in steady state. At 25 °C, 1.20 V, for each of the 45 joint
corners, the operating code (CT) whose `f` is nearest 16.0 MHz is selected (a
tie takes the lower code). Row 2 sets the 16.0 MHz calibration reference.
C4 proposes the limit for the residual at calibration and C5 proposes the
limits for held-code error. CT load and stage.

**C3 — Trim step (proposed).** At 25 °C, 1.20 V, CT load and stage. For every adjacent pair
of operating codes (`c` = 0 to 254), `s = (f(c+1) − f(c)) / f(c)`, with `f` as in C2. Simulated at the typical,
fastest and slowest joint corners, with the record showing why the last two are
the extremes. Passes when every `s` has the same sign and `0 < |s| ≤ 0.5 %`.
No subset of codes counts. Local mismatch at the largest segment or carry
boundary is reported, not graded. These deterministic corners cannot show
monotonicity under local mismatch, so this rule is not sufficient to ratify the
row (see CT, Statistics).

**C4 — Trim range (proposed).** At 25 °C, 1.20 V, CT load and stage, all 45 joint corners,
selection as in C2. Passes when no selected code is 0 or 255 and
each selected code has `|f/16 MHz − 1| ≤ 0.5 %`. This tolerance belongs to row 4
and does not depend on row 3 being ratified.

Under the original schematic bank's assumed loads, at all 45 corners a
measured interior code was within 0.1005 % of 16 MHz and both endpoints were
at least 2.1609 % away. Any nearest code therefore meets both C4 inequalities
on that bench. The exact C2 code remains unresolved at the 42 corners without
a full sweep. Row 4 awaits the same checks on the intended extracted circuit.
[Record 0001](decision-records/0001-initial-target-spec.md#trim-span-shortfall)
compares the original and revised bank and the effect of layout loading.

**C5 — Held-code frequency error.**

- Reference `f_ref` = 16.0 MHz. Trim condition 25 °C, 1.20 V.
- An *instance* is one joint corner. Each instance gets its code by the C2 rule
  (a tie takes the lower code). The code is then fixed for the whole sweep of
  that instance; it is never re-chosen with temperature or supply.
- Sweep per instance: 1.08 / 1.20 / 1.32 V × −40, −15, 0, 25, 55, 85, 105,
  125 °C (24 points per corner, 1,080 points over all 45 corners).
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
Use the full C5 grid of 1,080 held-code points with CT load and stage.
At each point, test the long disable and all four short disables defined in
record 0006. Every enabled segment must clear its non-start and short-pulse
checks and meet the time limit for the target or stretch being assessed.
A missing point, failed simulation or incomplete segment prevents a pass.

*Horizon.* For grading this row, every enabled segment lasts at least 4.0 µs
after its rising `EN` crossing, in place of record 0006's 1.5 µs and 2 µs. This
leaves 2.0 µs after the latest passing startup for the ten confirming cycles.
The short disables stay 20 ns: the first follows 4.0 µs of operation, the next
three follow 4.0 µs plus 16, 32 and 48 ns of enabled time, and the final segment
lasts 4.0 µs. A segment with a shorter horizon is an incomplete grade. The runs
already recorded under record 0006 are unchanged.

**C7 — Output duty cycle.** Use the full C5 grid of 1,080 held-code points
with CT load and stage. At each point, measure high time / period at 50 %-of-VDD
crossings for every complete cycle in the last 1 µs of the first enabled segment
of C6. Report the minimum and maximum per point and across the grid. Every
cycle must fall inside the stated interval, including its endpoints. Each point
requires a complete window with at least one complete cycle. A missing point,
failed simulation, truncated window or zero cycles prevents a pass.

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
load. Use the C5 held-code grid and CT stage.

**C10 — Standby supply current.** Mean current from VDD with `EN` low, after
successive averaging windows agree within a declared tolerance, including
junction and gate leakage as modelled. Use the C5 supply, temperature and
corner grid with CT stage and load (the 20 fF draws no DC current).

**C11 — Area.** Bounding box of the block including bias, trim bank and output
stage, excluding pads and ESD, in µm², from a DRC-clean, LVS-matched layout.
Supply, temperature, corners and load do not apply to a geometric quantity.
