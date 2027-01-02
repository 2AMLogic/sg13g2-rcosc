# sg13g2-rcosc

An RC relaxation oscillator on the [IHP SG13G2](https://github.com/IHP-GmbH/IHP-Open-PDK) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — xschem + ngspice, with layout, DRC, and LVS through klayout-tools.

It makes a clock on the chip with no crystal, by timing how long a resistor takes
to charge a capacitor, and a digital trim word corrects the frequency.

## Status

```
Area (measured, post-layout): not yet measured
Design stage: schematic-sim
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**Specification phase, with the oscillator core chosen and simulated at the
schematic level** (decision record 0002, issue #4). Nothing has been taped out
and nothing has been measured on silicon.

The switched trim bank has also been simulated on that core. At 25 °C
and 1.2 V the nearest measured settings for 16 MHz span codes 26–241 on the
original bank and 30–198 after resizing, across all 45 joint process corners
with the assumed bank wiring load. [Trim-span measurements](spec/decision-records/0010-trim-span-repair.md)

**Not here yet, and not being built yet:**

- **A full layout, DRC/LVS and a ratified accuracy figure.** The
  repo has a schematic core ([design/](design/)), its simulations
  ([sim/](sim/)) and a hand-drawn extraction of the timing node only
  ([layout/timing_node/](layout/timing_node/)). Two sibling designs exist on other processes
  ([gf180-rcosc](https://github.com/2AMLogic/gf180-rcosc) and [sky130-rcosc](https://github.com/2AMLogic/sky130-rcosc)); neither one's sizes or numbers
  carry over.
- **Trim storage.** The trim word arrives on input pins. There is no fuse or
  memory.
- **Correction while running.** The block does not lock to an outside timing
  source.
- **A low-jitter clock.** Multiplied, low-jitter clocks belong to
  [sg13g2-pll](https://github.com/2AMLogic/sg13g2-pll).

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using IHP SG13G2, not just this repo.

## Target specification

This table mirrors [`spec/target-spec.md`](spec/target-spec.md), which gives the
test conditions and pass rules. The evidence behind the initial targets is in
[decision record 0001](spec/decision-records/0001-initial-target-spec.md).

| # | Parameter | Target | Stretch | Status |
|---|---|---|---|---|
| 1 | Supply and temperature range | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C | — | PROPOSED |
| 2 | Output frequency after trim | 16.0 MHz | OPEN | RATIFIED |
| 3 | Trim step | ≤ 0.5 % per code, strictly monotone at every code | OPEN | PROPOSED |
| 4 | Trim range | Every joint MOS, resistor and capacitor corner calibrates to within ± 0.5 % of 16.0 MHz on a code from 1 to 254 (operating codes 0 to 255, ends excluded). Span in MHz OPEN | — | PROPOSED |
| 5 | Frequency error with the code held (one trim at 25 °C, nominal supply) | ± 2.5 % over supply and temperature | ± 1.2 % | PROPOSED |
| 6 | Startup from enable | ≤ 2.0 µs | ≤ 0.8 µs | PROPOSED |
| 7 | Output duty cycle | 48 % to 52 %, 20 fF load | 49 % to 51 % | PROPOSED |
| 8 | RMS period jitter | ≤ 0.1 % of the period | ≤ 0.04 % | PROPOSED |
| 9 | Active supply current | OPEN | — | OPEN |
| 10 | Standby supply current | OPEN | — | OPEN |
| 11 | Area | OPEN | — | OPEN |

No row has been shown to be met under the spec's extracted-netlist grading
conditions. `OPEN` means a numerical target is still to be set. `PROPOSED`
marks a design aim awaiting ratification. The integrator supplies the regulated
1.2 V core rail. Rows 1 and 4 await full-swing operation over the held-code
grid and interior-code calibration on the extracted circuit, respectively.

The original schematic trim-bank study calibrated once at 25 °C and 1.20 V for each of
45 joint MOS, resistor and capacitor corners, then held each code while
sweeping 1.08, 1.20 and 1.32 V at 25 °C. Every corner exceeded the proposed
± 2.5 % limit against 16 MHz at one or more supplies. The worst absolute error
was 6.513 %.

The revised schematic meets ± 2.5 % without mismatch. Holding the nearest code
from 25 °C and 1.20 V at each of 45 corners gives −2.16 % to +1.50 % of 16 MHz
over 1,080 points at 1.08 to 1.32 V and −40 to 125 °C. It misses the ± 1.2 %
stretch at 28 corners. The fine calibration includes uncertainty in the plate
correction, using 7 % at ff and fs on the revised core and 20 % elsewhere.
The baseline fails at all 45 corners, including both choices at eight corners
where selection remains open (−7.71 % to +33.88 % across all candidates). See the
[held-code record](sim/held-code/records/20270102-150000-verdict/record.md). The
extracted grade is [#50](https://github.com/2AMLogic/sg13g2-rcosc/issues/50).

At the same calibration point, 43 of 45 corners fell short of the separate
1.73 trim-bank sizing ratio. Resizing the bank brought all 45 above 1.73
under the assumed schematic loads. Extracted span and interior-code margin
remain open under [#49](https://github.com/2AMLogic/sg13g2-rcosc/issues/49).

[Decision record 0002](spec/decision-records/0002-oscillator-core-and-delay-budget.md)
reports 58 µA at `mos_tt`, 27 °C and 1.20 V, and 40 to 109 µA across five MOS
corners at 1.08, 1.20 and 1.32 V and −40, 27 and 125 °C (`res_typ` and
`cap_typ`). The core-only simulation uses the schematic netlist with its
reference divider, 17.37 fF of extracted timing-node capacitance and a 20 fF
output load. Row 9 remains `OPEN`.

Ratification needs a separate EE reviewer and a separate market reviewer,
neither the author of the PR or of the design, who read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over.

## Repo layout

```
design/        schematics (xschem)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
sim/           analog testbenches + PVT corner results
spec/          ratified spec + decision records
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
