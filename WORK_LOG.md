# Work Log

Chronological record of completed work in this repository, maintained by the Guide role.

Entries are grouped by date, newest first. Each entry references the merged PR or closed issue.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

## Archives

## Entries

### 2026-12-31

- **PR #61**: Record a partial held-code campaign (grade pending) and fix the settling test
- **PR #10**: spec: initial targets and partial ratification of the 16 MHz calibration reference
- **PR #58**: Revise the core to cut held-code drift (early-window screen only; no settled grade, ±2.5 % not met)
- **PR #55**: sim(trim-bank): recover trim span at schematic stage (1.50 um units, 9.5 um fixed MIM)
- **Issue #1** (closed): Take the draft target spec through EE and market review

### 2026-12-30

- **PR #46**: Measure schematic period jitter and record why no bound is set yet (#9)
- **Issue #9** (closed): Measure period jitter so the spec's jitter row can be set
- **PR #44**: sim(enable-startup): complete integrated startup, ramp and standby evidence
- **PR #43**: Integrate the capacitor trim bank and verify all 256 operating codes
- **PR #25**: Integrate enable and bias startup with the #4 core; partial fleet grids (#6)
- **PR #37**: chore(sim): trim bank sweeps, 45-corner calibration, supply and mismatch on the ideal bench (#5)
- **Issue #6** (closed): Complete integrated oscillator startup, duty-cycle and standby verification
- **Issue #5** (closed): Design a trim bank that is monotone at every code and covers every corner
- **PR #35**: refactor(sim): derive ramp campaign points from the core period-split manifest
- **PR #31**: refactor(sim): one reference corner list for trim sweep generation and grading
- **PR #33**: refactor(sim): build enable-startup exclude lists from one PVT grid
- **PR #34**: refactor(sim): collect PVT grid results from the worker map
- **PR #32**: refactor(sim): drop unused overrides from the resistor request generator
- **PR #30**: refactor(trim): share trim-bank pin and node enumeration between schematic and benches
- **PR #27**: chore(sim): trim bank sweeps, tt complete at both solver settings (#5)
- **PR #23**: chore(sim): trim bank fleet results on the fixed decks, two default corners complete (#5)
- **Issue #28** (closed): Derive ramp campaign points from the core period-split manifest
- **Issue #24** (closed): Use one reference corner list for trim sweep generation and grading
- **Issue #26** (closed): Build klt exclude lists from one PVT grid in enable-startup
- **Issue #7** (closed): Use the worker map to collect PVT grid results
- **Issue #21** (closed): Remove unused bias and measurement overrides from the resistor request generator
- **Issue #22** (closed): Share trim-bank pin and node enumeration between schematic and benches

### 2026-12-29

- **PR #19**: fix(sim): trim bench decoder closed one unit early at codes 3, 6, 7; refined shard ceiling; second sweep shard (#5)
- **PR #18**: feat(sim): period split at all 45 points from a supply-ramp start
- **PR #17**: fix(design): one switch per trim unit so every segment boundary steps by one fine step (#5)
- **PR #11**: feat(design): ratiometric two-comparator RC core, period split over the grid, timing-node extraction
- **PR #14**: feat(design): thermometer-coded capacitor trim bank with its bench and record 0005 (fleet runs pending)
- **PR #15**: feat(sim): temperature-compensated rppd + rhigh timing resistor over corners (#3)
- **Issue #4** (closed): Choose the oscillator core and size it so comparator delay does not set the supply error
- **Issue #3** (closed): Build a timing resistor whose temperature drift cancels, and prove it over corners
- **PR #12**: Design enable, bias startup and divide-by-two, with first runs on a stand-in core

### 2026-12-28

- **PR #8**: Run the sim harness on SG13G2 with an RC smoke bench
- **Issue #2** (closed): Get the harness running with one smoke simulation on the real PDK
