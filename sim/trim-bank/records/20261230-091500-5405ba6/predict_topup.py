"""Extrapolate each unbracketed corner's code; write the top-up cal request and a
provisional calibration for the held-code runs (checked against cal2 afterwards)."""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
import analyze as a, make_requests as m
W = Path("_build/ce744b2")
by = {}
for r in a.rows(a.load(W, "cal")):
    if a.usable(r):
        by.setdefault(a.corner_name(r["corner"]), {})[r["code"]] = a.freq(r)
prov, points = [], []
for mos in a.MOS:
    for res in a.PASSIVE:
        for cap in a.PASSIVE:
            fs = by[f"{mos}-{res}-{cap}"]
            lo, hi = min(fs), max(fs)
            est = dict(fs)
            for n in range(hi + 1, hi + 17):
                est[n] = fs[hi] + (n - hi) * (fs[hi] - fs[hi - 4]) / 4
            for n in range(lo - 16, lo):
                if n >= 0:
                    est[n] = fs[lo] + (lo - n) * (fs[lo] - fs[lo + 4]) / 4
            best = min(est, key=lambda n: abs(est[n] - 16e6))
            prov.append({"corner": [mos, res, cap], "code": best})
            if not (best - 1 in fs and best + 1 in fs and fs[best - 1] >= 16e6 >= fs[best + 1]):
                new = [n for n in range(best - 2, best + 3) if n not in fs]
                points += [m.unit(mos, res, cap, n, 1.2) for n in new]
                print(mos, res, cap, best, new)
(W / "holdspec").mkdir(exist_ok=True)
(W / "holdspec/calibration.json").write_text(json.dumps(prov, indent=1) + "\n")
nom = next(c for c in prov if c["corner"] == ["tt", "typ", "typ"])["code"]
centre = 16 * max(1, (nom + 8) // 16)
(W / "holdspec/mc_codes.json").write_text(json.dumps([centre - 2, centre - 1, centre, centre + 1]) + "\n")
m.write("cal_topup", m.request("bench.spice", points, 0.1e-9, m.meas_cards(1.2)))
print(len(points), "units", nom, centre)
