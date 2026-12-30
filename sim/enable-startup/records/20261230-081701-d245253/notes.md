# Solver-setting audit of the fleet decks (2026-12-30)

Schematic stage. This adds evidence about solver settings to
[20261230-065500-0e121bc](../20261230-065500-0e121bc/record.md). It grades no
waveform and changes no figure or verdict. **The startup grid is still 40 of 45
points.**

## Why

Commits `e13547a` and `d245253` added rules that 065500 had not been graded with:
on the `start` and `ramp` grids, the corner deck may not override the solver
settings of the committed bench, and on every run `.spiceinit` may hold only the
lines of the committed request.

## What was checked

`audit.py` in this directory downloaded the deck and `.spiceinit` that each fleet
worker ran, and applied `record.check_corner_deck` at `d245253`, which then
included the `.spiceinit` line rule (now `record.check_ngspice_init`). Results are in
`deck-audit.json`. A rerun writes `WORK/deck-audit.json` and leaves that file
as published.

- 85 of 85 decks pass: the 40 `start` and 45 `ramp` points of 065500, matched by
  job ID and corner.
- No deck hash equals the `corner_deck_sha256` in 065500. Those are of the copies
  collected on another host, which were not retained. Each deck embeds the
  absolute path of the netlist it includes, so the link here is by job and
  corner, not byte for byte.
- The two standby points are not fleet runs and are not in this audit. Their
  solver rule on deck cards is unchanged. The new `.spiceinit` rule was not
  applied to the runs behind 065500, whose files were not retained.

## Merge script

065500 was made with a `merge.py` that validated with `assert`. The checks are now
in `integrated/merge.py` and raise in any interpreter mode. The copy in the 065500
directory only forwards to it; commit `a4da41a` has the original.
