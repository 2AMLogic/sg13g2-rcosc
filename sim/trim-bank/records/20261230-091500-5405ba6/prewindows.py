"""cal_predictions.json from recorded tables, same formula as analyze.cmd_sweep;
the slowest corner's table may be partial (b is fitted on the codes it has)."""
import json, sys
sys.path.insert(0, ".")
import analyze as a
t = json.load(open("records/20261230-061000-ce744b2/sweep_tables.json"))
f = {c: {int(n): v * 1e6 for n, v in t[c]["default"]["f_mhz"].items()} for c in t}
typ = f["tt-typ-typ"]
assert sorted(typ) == list(range(a.CODES))
b = sorted((1 / v - s / typ[n]) / (1 - s)
           for c, s in (("ff-bcs-bcs", 0.81), ("ss-wcs-wcs", 1.21)) for n, v in f[c].items())
b = b[len(b) // 2]
pred = []
for mos in a.MOS:
    for res in a.PASSIVE:
        for cap in a.PASSIVE:
            s = a.R_SHEET[res] / 260.0 * a.C_SCALE[cap]
            est = {n: s * (1 / typ[n] - b) + b for n in typ}
            best = min(est, key=lambda n: abs(est[n] - 1 / a.F_TARGET))
            pred.append({"corner": [mos, res, cap], "code": best,
                         "codes": list(range(max(0, best - 8), min(a.CODES, best + 9)))})
json.dump(pred, open(sys.argv[1], "w"), indent=1)
print("b = %.4f ns" % (b * 1e9))
print([(p["corner"], p["code"]) for p in pred], sum(len(p["codes"]) for p in pred))
