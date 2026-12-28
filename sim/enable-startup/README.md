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
python3 analyze.py $WORK
```

To repeat on the #4 core, give it the stand-in's ports and swap the include and
instance lines in `make_requests.py` (and the core's state nodes).

Waveforms are not committed (about 1 GB per full set); `points.json` holds
every graded number.
