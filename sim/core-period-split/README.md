# core-period-split

Period of the oscillator core (`design/rcosc_core.spice`) split into
timing-network time and comparator latency at the 45-point grid (five MOS
corners x -40 / 27 / 125 C x 1.08 / 1.20 / 1.32 V, R and C typical), plus
the supply current. Method and findings: decision record
`spec/decision-records/0002-oscillator-core-and-delay-budget.md`.

```sh
# compose the decks (the harness's own compose_deck, DUT injected through
# extra_subckts, fragment inlined, PDK paths as $PDK_ROOT for the fleet)
python3 sim/core-period-split/build_decks.py --variants base --fleet-paths \
    --request sim/core-period-split/klt/base.request.json --out sim/core-period-split/klt/base
klt sim sim/core-period-split/klt/base.request.json --wait-for-capacity 600 -o sim/core-period-split/klt/runs/<stamp>
python3 sim/core-period-split/make_record.py sim/core-period-split/klt/runs/<stamp> \
    sim/core-period-split/records/<stamp>-<slug>.md --title "..." --netlist-sha <sha256 of design/rcosc_core.spice> \
    --report sim/core-period-split/klt/runs/<stamp>/report.json
python3 sim/core-period-split/analyze.py sim/core-period-split/klt/runs/<stamp>   # table only
```

Variants (`--variants`): `base` as the manifest declares it (150 fF
allowance, 0.05 ns maximum step, default tolerances); `refined` with the
step halved and reltol/abstol/chgtol tightened tenfold (the numerical
check); `extracted` with `--cpar-ff` replacing the allowance by the
extracted capacitance (`layout/timing_node/`). `--points tt/27/1.2,...`
restricts the grid for single-point probes.
Before writing a deck or request, the builder checks the installed PDK
revision against `sim/toolchain.json` using the harness's PDK check.

The manifest measures the first 16 cycles of every crossing
(`t_rr1…16` and the like); `analyze.py` pairs them by time, never by
index, and reports a point as `incomplete` if cycle `--cycle` (default 8)
or the three cycles after it lack any event, or if any of the five drive
rises bounding them is missing. A period long enough to need cycle 13 or
beyond therefore comes back `incomplete`, not wrong.

The signed residual is the four-cycle mean period minus the RC time and
delay measured for the first cycle in that window. If its magnitude exceeds
100 ps, the analyzer labels the row `residual_exceeded` in Markdown and JSON
and exits nonzero. A record retains the measured values and excludes that
row from its count of characterized points.

Both the analyzer and the record writer check the per-unit result in
`report.json` and `unit.json` when available. A unit must report `pass`,
exit code 0 and no timeout. The record lists failed units and their reasons
under **Not simulated** and counts the successful points in a partial job.

Pass one run directory to `make_record.py`. Each log needs its corresponding
deck. For klt units, `unit.json` identifies the executed copy beside the log.
Local decks can sit beside the logs or under the run's `decks/` directory.
The writer uses `report.json` in the run directory by default, checks
collected deck hashes against it, and takes the environment from that same
report. Fleet reports must identify the executed worker PDK revision and
match the pin. With only a batch receipt the writer verifies the submitted
input digest and labels the worker PDK unverified. Ambiguous unit
IDs or a run with no logs are errors. Units without logs appear under
**Not collected** and the record shows partial coverage.

The decks go to the batch fleet as a `klt sim` deck-list request; the
grid is never run as local `ngspice` loops. Each deck carries the
harness's provenance header, the model `.lib` sections, the OSDI preload
and the full `.control` block, so a unit's `stdout.bin` and `.spice` under
the run directory are the evidence. Records are append-only under
`records/`; `runs/` holds single-point local probes with their decks.

`split_decks.py` splits a non-converging point into a trip-point deck
(replica only) and a transient deck (core only, trip points as literals).
Use the same unsplit deck for both commands. The trip run echoes its source
deck's SHA256, which covers the netlist, model sections, PVT and parameters.
The helper checks this hash before writing the transient deck. Concatenate
the complete trip log followed by the transient log as `<deck id>.log`.
The analyzer checks the matching source hashes and the thresholds echoed
by the transient before computing the split. Regenerate older split decks
to include these checks.

## Supply-ramp start (all 45 points)

A free-running oscillator has no stable DC operating point, and four
points (ss and fs at 1.08 V, -40 and 27 C) do not simulate with the
unsplit deck. `split_decks.py tran --ramp` ramps the supply from 0 V,
starts the transient from zero (`uic`) and counts crossings from 5 us,
when the divider taps have settled. `ramp_campaign.py` runs the grid this
way on the fleet, with the operating-point start beside it as the check:

```sh
R=sim/core-period-split/klt/runs/<stamp>
python3 sim/core-period-split/build_decks.py --variants extracted --cpar-ff 17.37 --fleet-paths --out $R
python3 sim/core-period-split/ramp_campaign.py trip $R
klt sim $R/trip.request.json --wait-for-capacity 600 -o $R/trip
python3 sim/core-period-split/ramp_campaign.py tran $R
klt sim --batch-set $R/ramp?.request.json $R/fine0.request.json $R/op?.request.json \
    --wait-for-capacity 600 --capacity-retries 3 -o $R/tran
python3 sim/core-period-split/ramp_campaign.py record $R \
    sim/core-period-split/records/<stamp>-<slug>.md --netlist-sha <sha256>
```

`ramp_campaign.py rest $R` repacks uncollected decks into two requests when
the fleet is too busy for many launches. Each request holds few enough decks that their summed timeouts fit the
fleet's one-hour job limit.
