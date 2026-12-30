# Enable, startup, duty and standby runs (#6)

Rules: [decision record 0006](../../spec/decision-records/0006-enable-startup-and-standby-definitions.md).
## Integrated #4 core

The five-pin DUT is `design/netlist/rcosc_enabled.spice`. The bench connects EN,
17.37 fF on the timing pin, and 20 fF on the direct output. `start` and `ramp`
each request the 45 MOS/temperature/supply points with typical R/C and fixed
untrimmed sizing. Standby uses two single-point requests. The generated request
files select the batch fleet for the grids. Run from the repository root with
`PDK_ROOT` pointing at the installed 0.3.0 PDK and `WORK` at a fresh results
directory.

To build the public PDK, run KLT's IHP fetch script followed by its SG13G2
simulation toolchain script from the same KLT checkout. Set `PDK_ROOT` to
that checkout's `pdks/ihp-open-pdk` directory. [Fetch the IHP release](https://github.com/2AMLogic/klayout-tools/blob/7d787d69e6a380cf59a0041a7afa7efe6139ae09/scripts/fetch-ihp-sg13g2.sh), [compile the OSDI models](https://github.com/2AMLogic/klayout-tools/blob/7d787d69e6a380cf59a0041a7afa7efe6139ae09/scripts/fetch-sg13g2-sim-toolchain.sh).

```sh
python3 design/gen_rcosc.py
design/netlist.sh --check
cd sim/enable-startup/integrated
python3 make_benches.py
mkdir -p "$WORK"
for run in start ramp standby_hot standby_typ; do
  klt sim "$run.request.json" -o "$WORK/$run" \
    --report-out "$WORK/$run.report.json"
done
python3 record.py "$WORK"
```

Add `--backend local` to `klt sim` to run the grids on the local installation.

Keep the per-corner waveform and deck artifacts reachable at the paths in each
report. The grader writes an append-only record under `../records/` and returns
nonzero for missing corners, failed state or pulse checks, a non-start, an
out-of-centre nominal frequency, or unsettled standby. A partial record shows
the measured and outstanding coverage separately.

The grader checks the executed corner deck against the reported supply, process
and temperature. Startup and ramp require an unaided DC operating point.
`.nodeset`, `.ic` and `uic` invalidate those runs. Each enabled segment needs a
rising output edge within 1.05 final periods of its end. Standby uses record
0006's duration, windows and solver tolerances, with OUT at most 10 % of VDD in
the last three windows. The executed PDK must match the pin in
`../toolchain.json`.

The grader checks the pinned MOS, R and C text-library digests per job before
merging. KLT hashes the top-level libraries, and the PDK version identifies
the release containing their nested includes. The deck may include only the
bench and must use the allowed simulation cards.

KLT must report a digest for each of `psp103.osdi`, `psp103_nqs.osdi` and
`r3_cmc.osdi`. Independently compiled binaries can have different digests.
The grader records the reported values for the local run or each executed
fleet job in `points.json` under `runs.<run>.osdi_builds`.

### Published results

The [fleet grid record](records/20261230-065500-0e121bc/record.md) has 40 of 45
startup points and all 45 ramp points. It was graded at `0e121bc`. A later deck
audit applied the solver-setting and `.spiceinit` line rules to the 85 `start`
and `ramp` decks. Its scope excludes both standby runs and all waveforms.
The decimation check, deck card and include checks, text-library digest checks
and OSDI digest collection were added after the audit and remain unapplied to
the published points. [Deck audit](records/20261230-081701-d245253/notes.md),
[coverage note for the five outstanding points](records/20261230-065500-0e121bc/notes.md).
It supersedes [the first grading](records/20261230-041410-d8b03a6/record.md) of
the same fleet runs. The stand-in and first integrated records below predate
these checks.

The [first integrated phase and standby measurements](records/20261229-195520-679721f/record.md)
include a [coverage note](records/20261229-195520-679721f/notes.md) with the single-point commands.

## Stand-in experiment (PR #12)

Schematic stage, **stand-in core**: these results do not close #6.

| File | What it is |
|---|---|
| `make_requests.py` | writes the decks and `klt sim` requests; lists the state nodes |
| `start.*` | long disable, then four 20 ns disables; 45 points |
| `ramp.*` | supply ramp with `EN` tied to VDD; 45 points |
| `noinj.*`, `noinj_bias.spice` | negative control: the ramp without the startup injector |
| `standby_hot.*`, `standby_typ.*` | 1 ms disabled, one point each |
| `make_retries.py`, `retry/` | the points ngspice aborted, under other solver settings |
| `finestep/`, `make_finestep.py`, `grade_finestep.py` | finer-step reruns of the points with runt pulses |
| `analyze.py` | grades a set of runs and writes `records/<id>/` |

```sh
cd sim/enable-startup
export PDK_ROOT=$HOME/share/pdk
for g in start ramp noinj; do
  klt sim $g.request.json --wait-for-capacity 600 --max-units-per-job 9 \
    -o $WORK/$g --report-out $WORK/$g.report.json
done
for g in standby_hot standby_typ; do
  klt sim $g.request.json --backend local -o $WORK/$g --report-out $WORK/$g.report.json
done
# then, while points are missing (WORK/old holds an earlier setting's reports)
python3 make_retries.py $WORK $WORK/old     # submit retry/*.request.json
python3 analyze.py $WORK
```

The first record is under `records/`; read its `notes.md` with it. ngspice is
fragile on this circuit at a 0.25 ns step: use 0.1 ns or less next time.

Waveforms are not committed (about 1 GB per full set); `points.json` holds
every graded number.
