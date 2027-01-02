"""Print the tables of record.md from summary.json.

    python3 tables.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pct(x):
    return f"{100 * x:+.2f} %"


def where(p):
    return f"{p['vdd']:.2f} V, {p['temp']} °C"


def corner_table(s):
    new, old = s["revised"], s["baseline"]
    print("| Corner | Code | Trim error | Lowest | Highest | ±2.5 % | ±1.2 % | Baseline code | Baseline lowest | Baseline highest |")
    print("|---|---:|---:|---|---|---|---|---:|---|---|")
    for corner, row in new["codes"].items():
        code, = row["codes"]
        baseline, = old["codes"][corner]["codes"]
        held = new["grid"]["held"][f"{corner}-{code:03}"]
        previous = old["grid"]["held"][f"{corner}-{baseline:03}"]
        low, high = previous["min"], previous["max"]
        print(f"| {corner.replace('-', '/')} | {code} | {pct(row['nearest_hz'] / 16e6 - 1)} | "
              f"{pct(held['min']['error'])} ({where(held['min'])}) | {pct(held['max']['error'])} ({where(held['max'])}) | "
              f"{held['verdicts']['0.025']} | {held['verdicts']['0.012']} | {baseline} | "
              f"{pct(low['error'])} ({where(low)}) | {pct(high['error'])} ({where(high)}) |")


def order_table(s):
    for core, title in (("revised", "Present core"), ("baseline", "Baseline")):
        print(f"\n### {title}\n")
        print("| Corner | Codes | Offset (mV) | Correction (ppm) | Share | Lead (ppm) | Half-width sum (ppm) | Possible |")
        print("|---|---|---:|---:|---:|---:|---:|---|")
        for corner, row in s[core]["codes"].items():
            if len(row["before"]) > 1:
                passes = row["fine"].values()
                offsets = " / ".join(", ".join(f"{v:+.2f}" for v in p["offset_mv"]) for p in passes)
                corrections = " / ".join(", ".join(f"{v:+.1f}" for v in p["correction_ppm"]) for p in passes)
                print(f"| {corner.replace('-', '/')} | {', '.join(map(str, row['before']))} | {offsets} | {corrections} | "
                      f"{row['fine']['first']['slope_share']:.0%} | {row['lead_ppm']:.1f} | "
                      f"{row['half_sum_ppm']:.1f} | {', '.join(map(str, row['codes']))} |")


def timing_table(s):
    print("| Core | Corner, code | Below (mV) | Above (mV) | Long steps (ps) | Last windows (Hz) | Distance (ppm) |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for core in ("revised", "baseline"):
        for point, pair in s[core]["checks"]["timing"].items():
            corner, code, _, _ = point.rsplit("-", 3)
            runs = [pair["below"], pair["above"]]
            plates = " | ".join(f"{r['first_mv']:+.3f} to {r['last_mv']:+.3f}" for r in runs)
            steps = ", ".join(f"{r['long_step_ps']:.4f}" for r in runs)
            ends = ", ".join(f"{r['last_hz']:,.1f}" for r in runs)
            row = s[core]["two_sided"][point]
            low, high = sorted(abs(row[k] - 16e6) / 16 for k in ("f_low", "f_high"))
            print(f"| {core} | {corner.replace('-', '/')} {int(code)} | {plates} | {steps} | {ends} | {low:.2f} to {high:.2f} |")


def terms_table(s):
    def term_point(value, point, volts, temp):
        corner, code = point.rsplit("-", 1)
        return f"{pct(value)} ({corner.replace('-', '/')} {int(code)}, {volts:.2f} V, {temp} °C)"

    print("\n| Term | Baseline | Present core |\n|---|---|---|")
    cores = [s[c]["grid"] for c in ("baseline", "revised")]
    spans = [f"{pct(grid['min']['error'])} to {pct(grid['max']['error'])}" for grid in cores]
    print(f"| Held-code error | {spans[0]} | {spans[1]} |")
    for term, title in (("calibration", "Calibration residual"), ("supply", "Supply alone, at 25 °C"),
                        ("temperature", "Temperature alone, at 1.20 V"), ("interaction", "Interaction")):
        cells = []
        for grid in cores:
            e = grid["effects"][term]
            cells.append(" to ".join(term_point(*e[key]) for key in ("min", "max")))
        print(f"| {title} | {cells[0]} | {cells[1]} |")


if __name__ == "__main__":
    s = json.loads((HERE / "summary.json").read_text())
    corner_table(s)
    order_table(s)
    timing_table(s)
    terms_table(s)
    for point, r in s["revised"]["checks"]["releases"].items():
        print(point, {k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()})
