# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-30T20:11:59Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#10**: spec: initial target specification, partial ratification of rows 1, 2 and 4 *(held: champion merge-risk hold)*

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#1**: Take the draft target spec through EE and market review
- **#9**: Measure period jitter so the spec's jitter row can be set

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#1**: Take the draft target spec through EE and market review
- **#9**: Measure period jitter so the spec's jitter row can be set

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

_None._

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

- **#10**: spec: initial target specification, partial ratification of rows 1, 2 and 4 — closes #1 *(held: champion merge-risk hold)*

## Proposed

Issues carrying `loom:curated`.

- **#1**: Take the draft target spec through EE and market review *(curated)*
- **#9**: Measure period jitter so the spec's jitter row can be set *(curated)*

## Proposed (Architect / Hermit)

- **#13**: Share the good-cycle rule between startup and ramp grading *(hermit)*
- **#20**: Remove the unused klu and nodeset solver options from split_decks.py *(hermit)* *(held)*
- **#36**: Use one fixed via stack for both timing-capacitor plates *(hermit)*
- **#38**: Read circuit inputs once per period-split deck build *(hermit)*
- **#39**: Share the resistor voltage sweep order between measurement generation and analysis *(hermit)*
- **#41**: Derive the trim-bank period count from the request crossings *(hermit)*
- **#42**: Reuse the startup request across fine-step solver variants *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 1 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 2 |
| Held, no other bucket | 1 |
| PRs awaiting review | 0 |
| Approved PRs awaiting merge | 1 |
| Curated | 2 |
| Architect / Hermit proposals | 7 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
