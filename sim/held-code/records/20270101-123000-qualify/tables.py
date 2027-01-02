"""Markdown tables of this record, from its committed JSON.

    python3 tables.py            # every table
    python3 tables.py fill       # rewrite the marked tables of record.md

The record quotes these tables between `<!-- table NAME N -->` and `<!-- end -->`;
a test checks that filling it again changes nothing.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def point(name):
    corner, code, vdd, temp = name[:10], name[11:14], name[15:19], name[20:]
    return f"{corner.replace('-', '/')} | {int(code)} | {vdd} V | {int(temp)} °C"


def mhz(hz):
    return f"{hz / 1e6:.6f}"


def drift(r):
    """A release's fitted drift with its uncertainty, if the fit could give one."""
    if r["node_drift_uncertainty_uv"] is None:
        return "—"
    return f"{r['node_drift_uv']:+.0f} ± {r['node_drift_uncertainty_uv']:.0f}"


def release(summary):
    """From the release: where the run ended against the bisection's interval."""
    def comparison(value, digits=1):
        return "—" if value is None else f"{value:+.{digits}f}"

    lines = ["| Corner | Code | Supply | Temp. | Run (µs) | Settled | Plate net move / range as read (µV) | Max. correction to net move (µV) | Fitted drift ± (95 % uncertainty + start error) (µV) | Reading at the bisection's window, above raw upper edge (ppm) | Mean of the five end windows (MHz) | Their spread (ppm) | Mean outside raw interval (ppm) | Worst end window outside raw interval (ppm) | Mean outside widened interval (ppm) | Swing verified |",
             "|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    state = {True: "yes", False: "no", None: "not resolved"}
    for name, p in summary["points"].items():
        r = p.get("release")
        if r:
            lines.append(f"| {point(name)} | {r['length_us']:g} | {state[r['settled']]} | "
                         f"{r['node_moved_uv']:+.0f} / {r['node_range_uv']:.0f} | "
                         f"{r['node_slip_bound_uv']:.2f} | {drift(r)} | "
                         f"{comparison(r['early_reading_above_raw_ppm'], 0)} | {mhz(r['hz'])} | {r['tail_spread_ppm']:.1f} | "
                         f"{comparison(r['outside_raw_ppm'])} | {comparison(r['worst_end_window_outside_raw_ppm'])} | "
                         f"{comparison(r['outside_widened_ppm'])} | {'yes' if r['swing'] else 'no'} |")
    return "\n".join(lines)


def hold(summary):
    """Both bracket edges held: which way each moved, and how far the runs crossed or left the interval."""
    def reversals(hd):
        """The clearest move of each plate away from the other edge, if any exceeds its error."""
        found = [f"{edge} {r['moved_uv']:+.0f} ± {r['error_uv']:.0f} ({r['from_us']:g} to {r['to_us']:g} µs)"
                 for edge, r in (("lower", hd["below_reversal"]["node"]), ("upper", hd["above_reversal"]["node"])) if r]
        return ", ".join(found) or "none"

    furthest = lambda part: max((part["below_outside_raw_ppm"], part["above_outside_raw_ppm"]), key=abs)
    lines = ["| Corner | Code | Supply | Temp. | Bisection | Runs | Raw width (ppm) | Hold (µs) | Lower edge's node moved (µV) | Upper edge's node moved (µV) | Clearest move the wrong way between two windows (µV) | Edges bracket | Outside raw interval, mean of five end windows (ppm) | Outside raw interval, worst window (ppm) | Crossed, mean of five end windows (ppm) | Crossed, worst window (ppm) | Swing verified on both runs |",
             "|---|---:|---|---:|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---|"]
    for name, p in summary["points"].items():
        hd = p.get("hold")
        if hd:
            lines.append(f"| {point(name)} | {p['status']} | {p['bisection_runs']} | {p['raw_width_ppm']:.1f} | "
                         f"{hd['length_us']:g} | {hd['below_node_rise_uv']:+.0f} ± {hd['below_node_error_uv']:.0f} | "
                         f"{-hd['above_node_fall_uv']:+.0f} ± {hd['above_node_error_uv']:.0f} | {reversals(hd)} | "
                         f"{ {True: 'yes', False: '**no**', None: 'not resolved'}[hd['edges_bracket']]} | {furthest(hd):+.1f} | "
                         f"{furthest(hd['windows']):+.1f} | {hd['crossed_ppm']:.1f} | {hd['windows']['crossed_ppm']:.1f} | "
                         f"{'yes' if hd['swing'] else 'no'} |")
    return "\n".join(lines)


def ordering(summary):
    """Distance to 16 MHz of each code of a pair, by each measurement."""
    names = {"estimate_raw": "bisection, raw interval", "estimate_widened": "bisection, widened by 100 ppm",
             "release": "from the release, settled", "hold": "between the two held edges"}
    lines = ["| Corner | Measurement | Lower code: distance (kHz) | Higher code: distance (kHz) | Can be nearest |",
             "|---|---|---|---|---|"]
    for pair in summary["ordering"]:
        low, high = (str(code) for code in pair["codes"])
        for key, label in names.items():
            entry = pair[key]
            if entry is None:
                lines.append(f"| {pair['corner'].replace('-', '/')} | {label} | — | — | not available |")
                continue
            span = lambda code: "{} : {:.3f} to {:.3f}".format(code, *entry["distance_khz"][code])
            lines.append(f"| {pair['corner'].replace('-', '/')} | {label} | {span(low)} | {span(high)} | "
                         f"{', '.join(str(c) for c in entry['nearest'])} |")
    return "\n".join(lines)


def bank(summary):
    """Held-code grids on the real bank. A code with only its calibration point has no range."""
    lines = ["| Corner | Code | Selection | At 1.20 V / 25 °C (%) | Points bounded | Lowest (%) | Highest (%) | Outside / straddling ±2.5 % | Outside / straddling ±1.2 % | All 24 inside ±2.5 % |",
             "|---|---:|---|---|---:|---|---|---|---|---|"]
    for name, corner in summary["corners"].items():
        for grade in corner["held"]:
            where = lambda p, key: f"{p[key] * 100:+.3f} ({p['vdd']:.2f} V, {p['temp']:g} °C)"
            chosen = "one of " + " / ".join(str(c) for c in corner["calibration"]["nearest_candidates"]) \
                if corner["conditional"] else "unique in its window"
            centre = grade.get("calibration")
            residual = "{:+.3f} to {:+.3f}".format(*(100 * e for e in centre)) if centre else "—"
            coverage = f"{grade['bounded']} of {grade['expected']}"
            if grade["bounded"] < 2:
                lines.append(f"| {name.replace('-', '/')} | {grade['code']} | {chosen} | {residual} | "
                             f"{coverage} | grid not run | grid not run | — | — | not shown |")
                continue
            counts = lambda b: f"{len(grade[b]['outside'])} / {len(grade[b]['straddling'])}"
            lines.append(f"| {name.replace('-', '/')} | {grade['code']} | {chosen} | {residual} | {coverage} | "
                         f"{where(grade['min'], 'error_low')} | {where(grade['max'], 'error_high')} | "
                         f"{counts('0.025')} | {counts('0.012')} | "
                         f"{'yes' if grade['0.025']['all_24_inside'] else 'no'} |")
    return "\n".join(lines)


def windows(path):
    """How far each held edge's node average moved between the reading windows."""
    runs = defaultdict(dict)
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            if row["side"] != "release":
                runs[row["unit"], row["side"]][float(row["window_start_us"])] = float(row["node_avg_16_cycles_v"])
    lines = ["| Corner | Code | Supply | Temp. | Edge | 1 to 3.5 µs (µV) | 3.5 to 6 µs (µV) | 6 µs to the end (µV) |",
             "|---|---:|---|---:|---|---:|---:|---:|"]
    for (unit, side), nodes in sorted(runs.items()):
        moved = lambda a, b: f"{(nodes[b] - nodes[a]) * 1e6:+.0f}"
        lines.append(f"| {point(unit.removeprefix('hold-'))} | {'upper' if side == 'above' else 'lower'} | "
                     f"{moved(1, 3.5)} | {moved(3.5, 6)} | {moved(6, max(nodes))} |")
    return "\n".join(lines)


def shift(first, second):
    """Each point's interval from the 1 / 3.5 us windows against the one from 3.5 / 6 us."""
    ppm = lambda a, b: (a / b - 1) * 1e6
    lines = ["| Corner | Code | Supply | Temp. | Raw interval, first request (MHz) | Raw interval, second request (MHz) | Second's lower edge above first's raw upper edge (ppm) | Above first's widened upper edge (ppm) | First's widened interval holds the second's raw one |",
             "|---|---:|---|---:|---|---|---:|---:|---|"]
    for name, new in second["points"].items():
        old = first["points"][name]
        if "raw_low_hz" not in new:
            lines.append(f"| {point(name)} | {mhz(old['raw_low_hz'])} to {mhz(old['raw_high_hz'])} | "
                         f"{new['status']} | — | — | — |")
            continue
        inside = old["low_hz"] <= new["raw_low_hz"] and new["raw_high_hz"] <= old["high_hz"]
        lines.append(f"| {point(name)} | {mhz(old['raw_low_hz'])} to {mhz(old['raw_high_hz'])} | "
                     f"{mhz(new['raw_low_hz'])} to {mhz(new['raw_high_hz'])} | "
                     f"{ppm(new['raw_low_hz'], old['raw_high_hz']):+.0f} | {ppm(new['raw_low_hz'], old['high_hz']):+.0f} | "
                     f"{'yes' if inside else '**no**'} |")
    return "\n".join(lines)


SOURCES = {"first": ("summary.json", "long-runs.csv"), "retimed": ("summary-retimed.json", "long-runs-retimed.csv")}


def tables():
    """Every table the record quotes, for the requests whose tables are committed."""
    out = {}
    for label, (summary, runs) in SOURCES.items():
        if (HERE / summary).exists():
            data = json.loads((HERE / summary).read_text())
            out[label] = [release(data), hold(data), ordering(data), windows(HERE / runs)]
    if "retimed" in out:
        first, second = (json.loads((HERE / SOURCES[label][0]).read_text()) for label in SOURCES)
        out["retimed"].append(shift(first, second))
    out["bank"] = [bank(json.loads((HERE / "bank-summary.json").read_text()))]
    return out


# A table holds no "<", so a match cannot run past its own end marker.
MARK = re.compile(r"(<!-- table (\w+) (\d) -->\n)[^<]*(<!-- end -->)")


def fill(text):
    """The record with each marked table replaced by the one its data gives now."""
    found = tables()
    if len(MARK.findall(text)) != text.count("<!-- table ") or text.count("<!-- table ") != text.count("<!-- end -->"):
        raise ValueError("a table marker has no end of its own")
    return MARK.sub(lambda m: m.group(1) + found[m.group(2)][int(m.group(3))] + "\n" + m.group(4), text)


if __name__ == "__main__":
    if sys.argv[1:] == ["fill"]:
        record = HERE / "record.md"
        record.write_text(fill(record.read_text()))
        raise SystemExit

    for label, found in tables().items():
        print(f"== {label}\n\n" + "\n\n".join(found) + "\n")
