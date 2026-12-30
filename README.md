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
and 1.2 V the nearest measured settings for 16 MHz span codes 26–241
across all 45 joint process corners. [Trim-bank measurements](sim/trim-bank/records/20261230-131945-5c49ccb/record.md)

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

## Target specification (DRAFT — engineering to ratify, see issue #1)

| Parameter | Target | Stretch | Source of the draft |
|---|---|---|---|
| Supply | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C. 3.3 V (`sg13_hv`) is the alternative to weigh in issue #1 | — | core supply used by [sg13g2-sar-adc](https://github.com/2AMLogic/sg13g2-sar-adc); temperature range from sky130-rcosc |
| Output frequency after trim | 16.0 MHz | 32.0 MHz | [sky130-rcosc proposed spec](https://github.com/2AMLogic/sky130-rcosc/blob/main/spec/target-spec.md) |
| Trim step | ≤ 0.5 % per code, strictly monotone at every code | ≤ 0.25 % | sky130-rcosc |
| Trim range | Every joint MOS, resistor and capacitor corner calibrates to a code that is not the first or last. Span in MHz OPEN | — | rule from sky130-rcosc; span re-derived in issue #5 |
| Frequency error with the code held (one trim at 25 °C, nominal supply) | ± 2.5 % over supply and temperature | ± 1.2 % | sky130-rcosc; not yet shown on any sibling |
| Startup from enable | ≤ 2.0 µs | ≤ 0.8 µs | sky130-rcosc |
| Output duty cycle | 48 % to 52 %, 20 fF load | 49 % to 51 % | sky130-rcosc |
| RMS period jitter | ≤ 0.1 % of the period | ≤ 0.04 % | sky130-rcosc, an engineering choice there |
| Active supply current | OPEN. Measured 58 µA at tt, 27 °C, 1.2 V (44 to 109 µA over the grid) for the core without trim bank, divider included, schematic, 20 fF on the output pin (record 0002); no bound proposed | — | issue #4 |
| Standby supply current | OPEN. Leakage of this process decides it | — | issue #6 |
| Area | OPEN. The MIM density here is 1.5 fF/µm², against 2.0 on sky130 | — | SG13G2 `cornerCAP.lib`; issues #3 and #5 |

Every row is a draft. The trim measurements above cover code range, step
size and held-code supply sensitivity at 25 °C. The active-current entry
uses the untrimmed core in record 0002. `OPEN` marks an undecided value.

Issue #1 takes this target spec through review. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read centrally pinned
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
