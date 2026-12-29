# Enable, startup, duty and standby runs (#6)

Rules: [decision record 0006](../../spec/decision-records/0006-enable-startup-and-standby-definitions.md).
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

To repeat on the #4 core, give it the stand-in's ports and swap the include and
instance lines in `make_requests.py` (and the core's state nodes).

Waveforms are not committed (about 1 GB per full set); `points.json` holds
every graded number.
