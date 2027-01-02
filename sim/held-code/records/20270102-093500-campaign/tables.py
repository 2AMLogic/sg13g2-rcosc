"""Print the tables of record.md from summary.json.

    python3 tables.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pct(x):
    return f"{100 * x:+.2f} %"


def where(p):
    return f"{p['vdd']:g} V, {p['temp']} °C" if p else "—"


def codes_table(s):
    print("| Corner | Nearest | Possible | f at nearest (MHz) | Error at nearest | Interval (ppm) | Tight repeat (MHz) |")
    print("|---|---:|---|---:|---|---|---:|")
    for corner, row in s["codes"].items():
        r = next((t for t in row["trim"] if t["code"] == row["nearest"]), row["trim"][0])
        rep = f"{r['repeat_hz'] / 1e6:.6f}" if "repeat_hz" in r else "—"
        print(f"| {corner} | {row['nearest']} | {', '.join(map(str, row['possible']))} | {r['trim_hz'] / 1e6:.6f} | "
              f"{pct(r['error'])} | [{(r['trim_low'] / 16e6 - 1) * 1e6:.0f}, {(r['trim_high'] / 16e6 - 1) * 1e6:.0f}] | {rep} |")


def grid_table(s):
    print("| Corner | Code | Lowest error | Highest error | Missing | ±2.5 % | ±1.2 % |")
    print("|---|---:|---|---|---:|---|---|")
    for r in s["held"].values():
        print(f"| {r['corner']} | {r['code']} | {pct(r['min']['error'])} ({where(r['min'])}) | "
              f"{pct(r['max']['error'])} ({where(r['max'])}) | {len(r['missing'])} | "
              f"{r['verdicts']['0.025']} | {r['verdicts']['0.012']} |")


if __name__ == "__main__":
    s = json.loads((HERE / "summary.json").read_text())
    print("### Codes\n")
    codes_table(s["revised"])
    print("\n### Held-code result\n")
    grid_table(s["revised"])
