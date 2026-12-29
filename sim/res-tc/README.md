# Temperature-compensated timing resistor (#3)

Design: [decision record 0007](../../spec/decision-records/0007-timing-resistor-series-pair.md).
Schematic stage. Results are under `records/`, one directory per run set.

| File | What it is |
|---|---|
| `make_requests.py` | writes the decks and `klt sim` requests |
| `size.py`, `sizing.json` | one typical-corner local sweep; splits 39.8 kohm between `rppd` and `rhigh` |
| `rtc_pair.spice` | the pair as a subcircuit (generated from `sizing.json`) |
| `rt` | single `rppd` / `rhigh` / `rsil`, three widths, two lengths, 13 temperatures |
| `pair`, `joint` | the pair at nine sheet-resistance combinations; the PDK's joint sections as a check |
| `volt` | voltage sweep, with and without an offset to the substrate |
| `rc` | RC time over resistor, capacitor and temperature corners |
| `mc`, `mcoff` | local mismatch and its control |
| `analyze.py` | checks the runs and writes `records/<id>/{record.md,points.json}` |

```sh
cd sim/res-tc
export PDK_ROOT=$HOME/share/pdk
python3 size.py && python3 make_requests.py
klt sim --batch-set {rt,pair,joint,volt,rc,mc,mcoff}.request.json \
  --wait-for-capacity 2400 --capacity-retries 3 -o $WORK
python3 analyze.py <the seven report.json files>
```

The harness takes one `res` section per corner, so independent `rppd` / `rhigh`
corners are done here with `corners.params` in the request; `harness/` is unchanged.
