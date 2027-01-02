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


def extent(held, corner, codes):
    """Lowest and highest error of a corner over its possible codes."""
    rows = [held[f"{corner}-{code:03}"] for code in codes]
    return min((r["min"] for r in rows), key=lambda p: p["error"]), max((r["max"] for r in rows), key=lambda p: p["error"])


def corner_table(s):
    new, old = s["revised"], s["baseline"]
    print("| Corner | Code | Trim error | Lowest | Highest | ±2.5 % | ±1.2 % | Baseline code | Baseline lowest | Baseline highest |")
    print("|---|---:|---:|---|---|---|---|---:|---|---|")
    for corner, row in new["codes"].items():
        code = row["codes"][0]
        held = new["grid"]["held"][f"{corner}-{code:03}"]
        low, high = extent(old["grid"]["held"], corner, old["codes"][corner]["codes"])
        print(f"| {corner.replace('-', '/')} | {code} | {pct(row['nearest_hz'] / 16e6 - 1)} | "
              f"{pct(held['min']['error'])} ({where(held['min'])}) | {pct(held['max']['error'])} ({where(held['max'])}) | "
              f"{held['verdicts']['0.025']} | {held['verdicts']['0.012']} | {', '.join(map(str, old['codes'][corner]['codes']))} | "
              f"{pct(low['error'])} ({where(low)}) | {pct(high['error'])} ({where(high)}) |")


def order_table(s):
    for core in ("revised", "baseline"):
        print(f"\n{core}\n\n| Corner | Codes | Lead of the nearer code (ppm) | Sum of half-widths (ppm) | Nearest |\n|---|---|---:|---:|---|")
        for corner, row in s[core]["codes"].items():
            if len(row["before"]) > 1:
                print(f"| {corner.replace('-', '/')} | {', '.join(map(str, row['before']))} | {row['lead_ppm']:.0f} | "
                      f"{row['half_sum_ppm']:.0f} | {', '.join(map(str, row['codes']))} |")


def terms_table(s):
    print("\n| Term | Baseline | Present core |\n|---|---|---|")
    for term in ("calibration", "supply", "temperature", "interaction"):
        cells = []
        for core in ("baseline", "revised"):
            e = s[core]["grid"]["effects"][term]
            cells.append("; ".join(f"{pct(v)} ({where_, v_, t_})".replace("'", "") for v, where_, v_, t_ in (e["min"], e["max"])))
        print(f"| {term} | {cells[0]} | {cells[1]} |")


if __name__ == "__main__":
    s = json.loads((HERE / "summary.json").read_text())
    corner_table(s)
    order_table(s)
    terms_table(s)
    for point, r in s["revised"]["checks"]["releases"].items():
        print(point, {k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()})
