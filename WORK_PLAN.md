# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-30T10:42:00Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#10**: spec: initial target specification, partial ratification of rows 1, 2 and 4 — needs EE and market verdicts and `2am/ratification` (digest: #29)

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#1**: Take the draft target spec through EE and market review
- **#5**: Design a trim bank that is monotone at every code and covers every corner

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#1**: Take the draft target spec through EE and market review
- **#5**: Design a trim bank that is monotone at every code and covers every corner
- **#6**: Design enable, startup, standby and the output divider

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#25**: Integrate enable and bias startup with the #4 core; partial fleet grids (#6)
- **#37**: chore(sim): trim bank sweeps, 45-corner calibration, supply and mismatch on the ideal bench (#5)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

- **#10**: spec: initial target specification, partial ratification of rows 1, 2 and 4 *(held: `loom:blocked`)*

## Proposed

Issues carrying `loom:curated`.

- **#1**: Take the draft target spec through EE and market review *(curated)*
- **#5**: Design a trim bank that is monotone at every code and covers every corner *(curated)*
- **#6**: Design enable, startup, standby and the output divider *(curated)*
- **#9**: Measure period jitter so the spec's jitter row can be set *(curated)* *(held)*

## Proposed (Architect / Hermit)

- **#13**: Share the good-cycle rule between startup and ramp grading *(hermit)* *(held)*
- **#20**: Remove the unused klu and nodeset solver options from split_decks.py *(hermit)* *(held)*
- **#36**: Use one fixed via stack for both timing-capacitor plates *(hermit)*
- **#38**: Read circuit inputs once per period-split deck build *(hermit)*
- **#39**: Share the resistor voltage sweep order between measurement generation and analysis *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 1 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 3 |
| Held, no other bucket | 1 |
| PRs awaiting review | 2 |
| Approved PRs awaiting merge | 1 |
| Curated | 4 |
| Architect / Hermit proposals | 5 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
