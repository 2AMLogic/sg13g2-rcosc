# Held-code frequency campaign (#48)

C5 on the integrated core and trim bank: one code per joint corner, selected at
25 °C / 1.20 V, held over supply and temperature. Latest record:
[20261231-160500-d96dd31](records/20261231-160500-d96dd31/record.md) (**FAIL**
at ±2.5 %). [20261231-152500-da16911](records/20261231-152500-da16911/record.md)
graded the bank before record 0010 and holds the attribution.

The bench is `sim/trim-bank/core_campaign.py`'s. Run from the repository root
with `PDK_ROOT` set. Every grid goes to the batch fleet.

```sh
W=_build/held-code
sim() { klt sim "$1/request.json" --backend batch --wait-for-capacity 600 \
    --max-units-per-job 360 -o "$1/out" --report-out "$1/report.json"; }
# `core_campaign.py` requests state no job bound; the fleet refuses them without one.
bound() { python3 -c 'import json,sys
p=sys.argv[1]+"/request.json"; r=json.load(open(p))
r["batch"]={"job_timeout_s":3600}; r["options"]={"max_workers":16}
json.dump(r,open(p,"w"))' "$1"; }
camp() { python3 sim/trim-bank/core_campaign.py $1 $W && bound $W/$1 && sim $W/$1 &&
    python3 sim/trim-bank/collect_core.py $1 $W; }
camp range && camp cal
python3 sim/trim-bank/core_campaign.py topup $W   # writes a request only if a bracket is missing
[ ! -e $W/topup/request.json ] || camp topup
camp sweep
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, "sim/trim-bank")
import core_campaign as c
cal = c.calibration(Path("_build/held-code"))
Path("_build/held-code/codes.json").write_text(
    json.dumps({"-".join(r["corner"]): r["code"] for r in cal}, indent=1))
PY
python3 sim/held-code/held_code.py grid design/rcosc_core.spice $W/codes.json $W/grid
sim $W/grid
python3 sim/held-code/held_code.py collect $W/grid $W/grid.csv
python3 sim/held-code/held_code.py grade $W/grid.csv $W/codes.json $W/grades.json

git show af41e1a:design/rcosc_core.spice > $W/base_core.spice
python3 sim/held-code/attribution.py decks $W/base_core.spice $W/attr
sim $W/attr
python3 sim/held-code/attribution.py grade $W/attr $W/attribution.json
```

The attribution in the first record was run at commit `da16911`, on the bank
before record 0010. `attribution.py` checks that its cumulative ladder ends at the committed core,
so it applies to this circuit revision only.
