# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-31T23:03:27Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

- **#48**: Recover the proposed ±2.5% held-code frequency target on the schematic

## Important

`loom:important`; taken before unlabelled work.

- **#49**: Recover trim-bank span and interior-code margin across layout loads *(held)*

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#48**: Recover the proposed ±2.5% held-code frequency target on the schematic

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

_None._

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

_None._

## Proposed

Issues carrying `loom:curated`.

- **#48**: Recover the proposed ±2.5% held-code frequency target on the schematic *(curated)*
- **#49**: Recover trim-bank span and interior-code margin across layout loads *(curated)* *(held)*
- **#50**: Grade extracted held-code frequency on the shared #49 oscillator layout *(curated)* *(held)*
- **#52**: Verify the proposed 48-52 % duty target at held trim codes and repair a confirmed miss *(curated)* *(held)*
- **#53**: Verify the proposed 0.1 % period-jitter target at held trim codes and repair a confirmed miss *(curated)* *(held)*
- **#57**: Measure full oscillator active current, standby current and area for rows 9–11 *(curated)* *(held)*

## Proposed (Architect / Hermit)

- **#13**: Share the good-cycle rule between startup and ramp grading *(hermit)*
- **#20**: Remove the unused klu and nodeset solver options from split_decks.py *(hermit)* *(held)*
- **#36**: Use one fixed via stack for both timing-capacitor plates *(hermit)*
- **#38**: Read circuit inputs once per period-split deck build *(hermit)*
- **#39**: Share the resistor voltage sweep order between measurement generation and analysis *(hermit)*
- **#41**: Derive the trim-bank period count from the request crossings *(hermit)*
- **#42**: Reuse the startup request across fine-step solver variants *(hermit)*
- **#47**: Build the jitter grade and evidence from one pass over simulator outputs *(hermit)*
- **#51**: Share the measured-code bracket rule between trim top-up and calibration *(hermit)*
- **#54**: Share charge-injection unit layout between jitter decks and replay *(hermit)*
- **#59**: Reuse the validated trim collector for span campaigns *(hermit)*
- **#60**: Retire the stand-in enable/startup tooling now that the integrated core has its own benches *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 1 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 1 |
| Held, no other bucket | 2 |
| PRs awaiting review | 0 |
| Approved PRs awaiting merge | 0 |
| Curated | 6 |
| Architect / Hermit proposals | 12 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
