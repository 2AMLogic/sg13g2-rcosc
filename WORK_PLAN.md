# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-29T05:50:44Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#1**: Take the draft target spec through EE and market review
- **#3**: Build a timing resistor whose temperature drift cancels, and prove it over corners
- **#4**: Choose the oscillator core and size it so comparator delay does not set the supply error
- **#5**: Design a trim bank that is monotone at every code and covers every corner

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

- **#5**: Design a trim bank that is monotone at every code and covers every corner — open PR #14 (in review)

## In Progress

Issues currently being built (`loom:building`).

- **#1**: Take the draft target spec through EE and market review
- **#3**: Build a timing resistor whose temperature drift cancels, and prove it over corners
- **#4**: Choose the oscillator core and size it so comparator delay does not set the supply error

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#10**: spec: initial target specification, partial ratification of rows 1, 2 and 4
- **#11**: feat(design): ratiometric two-comparator RC core, period split over the grid, timing-node extraction
- **#14**: feat(design): thermometer-coded capacitor trim bank with its bench and record 0005 (fleet runs pending)
- **#15**: feat(sim): temperature-compensated rppd + rhigh timing resistor over corners (#3)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

_None._

## Proposed

Issues carrying `loom:curated`.

- **#1**: Take the draft target spec through EE and market review *(curated)*
- **#3**: Build a timing resistor whose temperature drift cancels, and prove it over corners *(curated)*
- **#4**: Choose the oscillator core and size it so comparator delay does not set the supply error *(curated)*
- **#5**: Design a trim bank that is monotone at every code and covers every corner *(curated)*
- **#6**: Design enable, startup, standby and the output divider *(curated)* *(held)*
- **#9**: Measure period jitter so the spec's jitter row can be set *(curated)* *(held)*

## Proposed (Architect / Hermit)

- **#7**: Use the worker map to collect PVT grid results *(hermit)*
- **#13**: Share the good-cycle rule between startup and ramp grading *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 0 |
| Important | 4 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 3 |
| Held, no other bucket | 0 |
| PRs awaiting review | 4 |
| Approved PRs awaiting merge | 0 |
| Curated | 6 |
| Architect / Hermit proposals | 2 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
