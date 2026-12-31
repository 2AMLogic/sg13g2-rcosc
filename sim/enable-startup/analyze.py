#!/usr/bin/env python3
"""Grade the #6 runs by the rules of decision record 0006 and write a record.

    python3 sim/enable-startup/analyze.py WORKDIR

WORKDIR holds the `--report-out` files of the `klt sim` calls, with their
waveforms where the reports point: `<grid>.report.json` (setting s1),
`old/<grid>.report.json` (s0), `retry/<grid>-<s2..s5>.report.json`, and
`standby_{hot,typ}.report.json`. Each point is graded from the first setting of
`make_retries.SOLVERS` that completed it; where a second setting also completed
it, both are graded and compared. The record is a new directory under
`records/`; an existing one is never overwritten.
"""

from __future__ import annotations

import bisect
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import make_requests as rq
import make_retries

HERE = Path(__file__).resolve().parent

BAND = 0.05          # period tolerance against T_final
PULSE_MIN = 0.4      # of T_final
STARTUP_LIMIT = 2.0e-6
STATE_TOL = 0.1      # of VDD


class Wave:
    def __init__(self, path: Path):
        data = json.loads(path.read_text())
        names = [v["name"].lower() for v in data["variables"]]
        columns = list(zip(*data["points"]))
        self.t = columns[names.index("time")]
        self.sig = {n: c for n, c in zip(names, columns)}

    def v(self, node: str):
        return self.sig[f"v({node.lower()})"]

    def at(self, node: str, time: float) -> float:
        t, x = self.t, self.v(node)
        i = min(max(bisect.bisect_left(t, time), 1), len(t) - 1)
        f = (time - t[i - 1]) / (t[i] - t[i - 1])
        return x[i - 1] + f * (x[i] - x[i - 1])

    def span(self, t0: float, t1: float) -> tuple[int, int]:
        return bisect.bisect_left(self.t, t0), bisect.bisect_right(self.t, t1)


def crossings(t, x, level, lo, hi):
    """(rises, falls) of x through level between sample indices lo and hi."""
    rises, falls = [], []
    for i in range(max(lo, 1), hi):
        a, b = x[i - 1], x[i]
        if a < level <= b or a >= level > b:
            when = t[i - 1] + (level - a) / (b - a) * (t[i] - t[i - 1])
            (rises if b >= level else falls).append(when)
    return rises, falls


def partial_swings(x, vdd, lo, hi) -> int:
    """Excursions out of one rail band that return without reaching the other."""
    low, high = 0.1 * vdd, 0.9 * vdd
    rail, away, count = 0, False, 0  # the output starts low (disabled)
    for value in x[lo:hi]:
        at_low, at_high = value <= low, value >= high
        here = 0 if at_low else 1 if at_high else None
        if here is None:
            away = True
        else:
            if here == rail and away:
                count += 1
            rail, away = here, False
    return count


def window_edges(w: Wave, level: float, start: float, end: float):
    """Interpolate across both window boundaries, then keep crossings inside."""
    lo, hi = w.span(start, end)
    edges = crossings(w.t, w.v("out"), level, lo, min(hi + 1, len(w.t)))
    return tuple([t for t in times if start <= t <= end] for times in edges)


def good_cycle(w: Wave, vdd: float, a: float, b: float, mean: float) -> bool:
    lo, hi = w.span(a, b)
    out = w.v("out")[lo:hi]
    return bool(out and abs((b - a) / mean - 1) <= BAND
                and max(out) >= 0.9 * vdd and min(out) <= 0.1 * vdd)


def segment(w: Wave, vdd: float, t0: float, t1: float) -> dict:
    """Startup and short-pulse grading of one enabled segment [t0, t1]."""
    out = w.v("out")
    lo, hi = w.span(t0, t1)
    rises, falls = window_edges(w, vdd / 2, t0, t1)
    n = len(rises) - 1
    seg = {"cycles": max(n, 0), "starts": False, "pass": False}
    if n < 15:
        return seg
    t_final = (rises[-1] - rises[-11]) / 10
    good = [good_cycle(w, vdd, a, b, t_final) for a, b in zip(rises, rises[1:])]
    bad = [k for k, ok in enumerate(good) if not ok]
    first = bad[-1] + 1 if bad else 0
    edges = sorted(rises + falls)
    widths = [b - a for a, b in zip(edges, edges[1:])]
    seg.update(
        t_final_ns=t_final * 1e9,
        f_final_mhz=1e-6 / t_final,
        first_rise_ns=(rises[0] - t0) * 1e9,
        bad_cycles=len(bad),
        min_pulse_ns=min(widths) * 1e9,
        min_pulse_frac=min(widths) / t_final,
        partial_swings=partial_swings(out, vdd, lo, hi),
    )
    # an output that stops while EN stays high leaves T_final untouched
    tail = t1 - rises[-1]
    seg["last_rise_before_end_ns"] = tail * 1e9
    if n - first - 1 >= 10 and tail <= (1 + BAND) * t_final:
        startup = rises[first + 1] - t0
        seg.update(starts=True, startup_ns=startup * 1e9,
                   **{"pass": startup <= STARTUP_LIMIT})
    seg["pulse_pass"] = (seg["min_pulse_frac"] >= PULSE_MIN
                         and seg["partial_swings"] == 0)
    return seg


def duty(w: Wave, vdd: float, t1: float) -> dict:
    """Measure complete cycles only when the trace covers the entire C7 window."""
    start = t1 - 1e-6
    if not w.t or w.t[0] > start or w.t[-1] < t1:
        return {"cycles": 0, "per_cycle_pct": [], "min_pct": None, "max_pct": None}
    rises, falls = window_edges(w, vdd / 2, start, t1)
    values = []
    for a, b in zip(rises, rises[1:]):
        fall = falls[bisect.bisect_right(falls, a)]
        values.append(100 * (fall - a) / (b - a))
    return {"cycles": len(values), "per_cycle_pct": values,
            "min_pct": min(values, default=None), "max_pct": max(values, default=None)}


def state_errors(w: Wave, vdd: float, time: float, state=rq.STATE) -> dict:
    wrong = {}
    for block in state.values():
        for node, level in block.items():
            value = w.at(node, time)
            if abs(value - level * vdd) > STATE_TOL * vdd:
                wrong[node] = round(value, 3)
    return wrong


def grade_start(w: Wave, vdd: float, *, state=rq.STATE, bias_prefix="",
                end_time=rq.T_END_START, disables=rq.SHORT) -> dict:
    half = rq.EDGE / 2
    enables = [rq.T_EN + half] + [t + rq.T_LOW + half for t in disables]
    ends = [t + half for t in disables] + [end_time]
    segments = [segment(w, vdd, a, b) for a, b in zip(enables, ends)]
    # the output just before each short disable, and the pulse the disable cuts
    out = w.v("out")
    cut = []
    for t in disables:
        high = w.at("out", t) > vdd / 2
        lo, hi = w.span(t - 0.5e-6, t + 3 * rq.EDGE + 2e-9)
        rises, falls = crossings(w.t, out, vdd / 2, lo, hi)
        entry = {"out_high_at_disable": high}
        if high and falls and rises and falls[-1] > rises[-1]:
            entry["cut_pulse_ns"] = (falls[-1] - rises[-1]) * 1e9
        cut.append(entry)
    idd = w.sig["i(vdd)"]
    return {
        "long": segments[0],
        "short": segments[1:],
        "duty": duty(w, vdd, ends[0]),
        "disable_cuts": cut,
        "state_long": state_errors(w, vdd, 0.0, state),
        "state_short": [state_errors(w, vdd, t + rq.T_LOW, state) for t in disables],
        "idd_disabled_op_a": -idd[0],
        "bias_op_v": {n: w.at(bias_prefix + n, 0.0) for n in ("pbias", "nbias")},
    }


def grade_ramp(w: Wave, vdd: float, *, bias_prefix="") -> dict:
    rises, _ = window_edges(w, vdd / 2, rq.T_END_RAMP - 1.5e-6, rq.T_END_RAMP)
    result = {n + "_end_v": w.v(bias_prefix + n)[-1] for n in ("pbias", "nbias")}
    result["oscillates"] = False
    if len(rises) > 10:
        last = rises[-11:]
        mean = (last[-1] - last[0]) / 10
        ok = (rq.T_END_RAMP - last[-1] <= (1 + BAND) * mean
              and all(good_cycle(w, vdd, a, b, mean) for a, b in zip(last, last[1:])))
        result.update(oscillates=ok, f_mhz=1e-6 / mean)
    return result


def standby(report: dict) -> dict:
    values = {m["name"]: m["value"] for m in report["corners"][0]["measurements"]}
    windows = [-values[f"idd_w{k}"] for k in range(rq.WINDOWS)]
    last = windows[-3:]
    spread = max(last) - min(last)
    mean = sum(last) / 3
    c = report["corners"][0]
    return {
        "corner": c["process"], "temp_c": c["temperature_c"],
        "vdd": c["params"]["vdd_val"],
        "res": "res_typ", "cap": "cap_typ",
        "window_us": rq.WINDOW * 1e6,
        "idd_windows_a": windows,
        "vout_max_windows_v": [values[f"vout_w{k}"] for k in range(rq.WINDOWS)],
        "spread_last3_a": spread,
        "settled": spread <= max(0.01 * abs(mean), 1e-10),
        "idd_a": windows[-1],
    }


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def point_key(corner: dict) -> tuple:
    return (corner["process"].split("-")[0], corner["temperature_c"],
            corner["params"]["vdd_val"])


def report_path(work: Path, grid: str, setting: str) -> Path:
    if setting == "s1":
        return work / f"{grid}.report.json"
    if setting == "s0":
        return work / "old" / f"{grid}.report.json"
    return work / "retry" / f"{grid}-{setting}.report.json"


def headline(grid: str, result: dict) -> dict:
    """The numbers two solver settings are compared on."""
    if grid != "start":
        return {"oscillates": result["oscillates"], "f_mhz": result.get("f_mhz")}
    segs = [result["long"], *result["short"]]
    return {
        "verdicts": [(x["starts"], x["pass"], x.get("pulse_pass")) for x in segs],
        "startup_ns": result["long"].get("startup_ns"),
        "f_mhz": result["long"].get("f_final_mhz"),
        "duty_min_pct": result["duty"]["min_pct"],
        "duty_max_pct": result["duty"]["max_pct"],
    }


def compare(crosscheck: dict, grid: str, key: tuple, a: dict, b: dict) -> None:
    c = crosscheck.setdefault(grid, {"points": 0, "verdict_disagreements": []})
    c["points"] += 1
    x, y = headline(grid, a), headline(grid, b)
    flag = "verdicts" if grid == "start" else "oscillates"
    if x[flag] != y[flag]:
        c["verdict_disagreements"].append(list(key))
    for name in ("startup_ns", "f_mhz", "duty_min_pct", "duty_max_pct"):
        if x.get(name) is not None and y.get(name) is not None:
            field = f"max_abs_diff_{name}"
            c[field] = max(c.get(field, 0.0), abs(x[name] - y[name]))


def main(work: Path) -> int:
    reports: dict[str, dict] = {}
    points: dict[tuple, dict] = {}
    crosscheck: dict[str, dict] = {}
    problems = []
    graders = {"start": grade_start, "ramp": grade_ramp, "noinj": grade_ramp}
    for grid, grader in graders.items():
        completed: dict[tuple, list] = {}
        for setting in make_retries.SOLVERS:
            path = report_path(work, grid, setting)
            if not path.is_file():
                continue
            report = reports[f"{grid}-{setting}"] = json.loads(path.read_text())
            for corner in report["corners"]:
                key = point_key(corner)
                points.setdefault(key, {})
                wave = corner.get("artifacts", {}).get("waveform")
                if corner["status"] == "pass" and wave and Path(wave).is_file():
                    completed.setdefault(key, []).append((setting, Path(wave)))
        for key in sorted(points):
            runs = completed.get(key, [])
            if not runs:
                problems.append(f"{grid} {key}: no solver setting completed it")
                continue
            graded = [grader(Wave(p), key[2]) for _, p in runs[:2]]
            points[key][grid] = {**graded[0], "solver": runs[0][0]}
            if grid == "start" and not graded[0]["duty"]["cycles"]:
                problems.append(f"start {key}: incomplete duty measurement")
            if len(graded) == 2:
                compare(crosscheck, grid, key, *graded)
    for name in ("standby_hot", "standby_typ"):
        reports[name] = json.loads((work / f"{name}.report.json").read_text())
    if len(points) != 45:
        problems.append(f"expected 45 points, got {len(points)}")

    stamp = datetime.datetime.now(datetime.timezone.utc)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE,
                            capture_output=True, text=True, check=True).stdout.strip()
    record_id = f"{stamp:%Y%m%d-%H%M%S}-{commit}"
    out_dir = HERE / "records" / record_id

    rows = [{"mos": k[0], "temp_c": k[1], "vdd": k[2], **v}
            for k, v in sorted(points.items())]
    standbys = [standby(reports["standby_hot"]), standby(reports["standby_typ"])]
    meta = {
        "record_id": record_id,
        "netlist_provenance": "schematic",
        "core": "stand-in (rcosc_standin_core), not the #4 core",
        "res_section": "res_typ", "cap_section": "cap_typ", "trim": "none",
        "netlist_sha256": {p.name: sha(p) for p in sorted(
            (HERE / rq.BLOCKS).resolve().glob("*.spice"))},
        "deck_sha256": {
            **{f"{n}.spice": sha(HERE / f"{n}.spice")
               for n in ("start", "ramp", "noinj", "standby")},
            **{f"retry/{p.name}": sha(p)
               for p in sorted((HERE / "retry").glob("*.spice"))}},
        "solver_settings": make_retries.SOLVERS,
        "crosscheck": crosscheck,
        "runs": {
            name: {
                "engine": r["environment"]["engine"],
                "engine_version": r["environment"].get("engine_version"),
                "backend": r["environment"]["backend"],
                "pdk": r["provenance"]["pdk"]["version"],
                "klt": r["provenance"]["klt_version"],
                "jobs": job_ids(r["environment"]),
                "points_completed": sum(c["status"] == "pass"
                                        for c in r["corners"]),
                "points_run": len(r["corners"]),
            } for name, r in reports.items()
        },
        "problems": problems,
    }
    markdown = render(meta, rows, standbys)
    data = json.dumps({**meta, "standby": standbys, "points": rows}, indent=1) + "\n"
    out_dir.mkdir(parents=True, exist_ok=False)
    (out_dir / "points.json").write_text(data)
    (out_dir / "record.md").write_text(markdown)
    print(markdown)
    print(out_dir)
    return 1 if problems else 0


def job_ids(environment: dict) -> list[str]:
    found: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "job_id" and isinstance(value, str) and value not in found:
                    found.append(value)
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(environment.get("remote", {}))
    return found


def span_of(values, digits=1) -> str:
    values = list(values)
    if not values:
        return "none"
    return f"{min(values):.{digits}f} to {max(values):.{digits}f}"


def duty_summary(duties, expected: int) -> str:
    measured = [d for d in duties if d["cycles"]]
    if not measured:
        return f"Duty coverage incomplete (0 of {expected} points)."
    low = min(d["min_pct"] for d in measured)
    high = max(d["max_pct"] for d in measured)
    span = f"{low:.2f} to {high:.2f} %"
    if len(measured) == expected:
        return f"Duty cycle over all points: {span}."
    return (f"Duty coverage incomplete ({len(measured)} of {expected} points). "
            f"Duty cycle over measured points only: {span}.")


def duty_cells(duty: dict) -> str:
    if not duty["cycles"]:
        return "incomplete | —"
    return f"{duty['min_pct']:.2f} | {duty['max_pct']:.2f}"


def render(meta, rows, standbys) -> str:
    graded = [r for r in rows if "start" in r]
    longs = [r["start"]["long"] for r in graded]
    shorts = [s for r in graded for s in r["start"]["short"]]
    segs = longs + shorts
    started = [s for s in segs if s.get("starts")]
    lines = [
        f"# Record {meta['record_id']}: enable, startup, duty, standby",
        "",
        "Schematic stage. **Stand-in core**, not the #4 core. MOS corners × "
        "temperature × supply with `res_typ` / `cap_typ` held; no trim code. "
        "Rules: decision record 0006. No figure here is a ratified bound.",
        "",
        "## Provenance",
        "",
        "| Run | ngspice | PDK | Backend | Jobs | Completed |",
        "|---|---|---|---|---|---|",
    ]
    for name, r in meta["runs"].items():
        jobs = ", ".join(f"`{j}`" for j in r["jobs"]) or "local single point"
        lines.append(f"| {name} | {r['engine_version']} | {r['pdk']} | "
                     f"{r['backend']['resolved']} | {jobs} | "
                     f"{r['points_completed']} of {r['points_run']} |")
    lines += ["", f"klt {meta['runs']['start-s1']['klt']}.", "",
              "| Netlist or deck | SHA-256 |", "|---|---|"]
    for name, digest in {**meta["netlist_sha256"], **meta["deck_sha256"]}.items():
        lines.append(f"| `{name}` | `{digest}` |")
    if meta["problems"]:
        lines += ["", "## Problems", ""] + [f"- {p}" for p in meta["problems"]]

    lines += [
        "", "## Solver settings and cross-check", "",
        "ngspice aborted part of every grid run with \"timestep too small\", at "
        "different points under different settings. Each point below is graded "
        "from the first setting, in this order, that ran it to the end. A point "
        "that a setting aborted was not graded under it.", "",
        "| Setting | Added to the deck |", "|---|---|",
    ]
    lines += [f"| {k} | {'`' + v + '`' if v else 'nothing (`cshunt` only)'} |"
              for k, v in meta["solver_settings"].items()]
    lines += ["", "Where a second setting also completed a point, both were graded:", ""]
    for grid, c in meta["crosscheck"].items():
        diffs = ", ".join(f"{k[len('max_abs_diff_'):]} {v:.3g}"
                          for k, v in c.items() if k.startswith("max_abs_diff_"))
        lines.append(
            f"- `{grid}`: {c['points']} points compared, "
            f"{len(c['verdict_disagreements'])} verdict disagreements; largest "
            f"difference: {diffs or 'none'}.")
    lines += [
        "", "## Summary", "",
        f"- Points graded: {len(graded)} of 45.",
        f"- Startup pass after the long disable: {sum(s['pass'] for s in longs)} "
        f"of {len(longs)}; after the four short disables: "
        f"{sum(s['pass'] for s in shorts)} of {len(shorts)}.",
        f"- Startup time: {span_of(s['startup_ns'] for s in started)} ns. "
        f"Final frequency (stand-in, untrimmed): "
        f"{span_of((s['f_final_mhz'] for s in started), 2)} MHz.",
        f"- Short pulses: {sum(s.get('pulse_pass', False) for s in segs)} of "
        f"{len(segs)} segments pass; smallest pulse "
        f"{min((s['min_pulse_frac'] for s in started), default=0):.3f} × T_final; "
        f"partial swings {sum(s.get('partial_swings', 0) for s in segs)}.",
        "- " + duty_summary((r["start"]["duty"] for r in graded), 45),
        f"- State nodes off their declared level: long disable "
        f"{sum(bool(r['start']['state_long']) for r in graded)} points; short "
        f"disables {sum(bool(e) for r in graded for e in r['start']['state_short'])} "
        f"of {4 * len(graded)} samples.",
        f"- Disabled supply current at the operating point, all points: "
        f"{span_of((r['start']['idd_disabled_op_a'] * 1e9 for r in graded), 2)} nA.",
        f"- Supply ramp with `EN` tied to VDD: "
        f"{sum(r.get('ramp', {}).get('oscillates', False) for r in rows)} of "
        f"{sum('ramp' in r for r in rows)} points oscillate.",
        f"- Negative control, startup injector removed: "
        f"{sum(r.get('noinj', {}).get('oscillates', False) for r in rows)} of "
        f"{sum('noinj' in r for r in rows)} points still oscillate after the ramp.",
    ]
    high = [c for r in graded for c in r["start"]["disable_cuts"] if "cut_pulse_ns" in c]
    n_high = sum(c["out_high_at_disable"] for r in graded
                 for c in r["start"]["disable_cuts"])
    lines.append(
        f"- Disables that fell while the output was high: {n_high} of "
        f"{4 * len(graded)}; width of the cut high pulse "
        f"{span_of(c['cut_pulse_ns'] for c in high)} ns (not graded).")

    lines += [
        "", "## Standby", "",
        "| Corner | T (°C) | VDD (V) | R / C | Settled | Supply current, last window "
        "| Spread of last 3 | Max v(out) |", "|---|---|---|---|---|---|---|---|",
    ]
    for s in standbys:
        lines.append(
            f"| {s['corner']} | {s['temp_c']} | {s['vdd']} | {s['res']} / {s['cap']} "
            f"| {'yes' if s['settled'] else 'NO'} | {s['idd_a'] * 1e9:.3f} nA "
            f"| {s['spread_last3_a'] * 1e12:.2g} pA "
            f"| {s['vout_max_windows_v'][-1] * 1e6:.3g} µV |")
    for s in standbys:
        windows = ", ".join(f"{v * 1e9:.5g}" for v in s["idd_windows_a"])
        lines += ["", f"Windows ({s['corner']}, {s['window_us']:.0f} µs each, nA): "
                  f"{windows}."]

    lines += [
        "", "## Per point", "",
        "`startup` is after the long disable; `worst short` is the largest of the "
        "four. Duty is over every complete cycle of the steady window.", "",
        "| MOS | T | VDD | f (MHz) | startup (ns) | worst short (ns) | min pulse / T "
        "| duty min (%) | duty max (%) | ramp | solver (start, ramp) |",
        "|---" * 11 + "|",
    ]
    for r in rows:
        if "start" not in r:
            lines.append(f"| {r['mos']} | {r['temp_c']} | {r['vdd']} | not graded "
                         "| | | | incomplete | — | | |")
            continue
        s = r["start"]
        every = [s["long"], *s["short"]]
        worst = (f"{max(x['startup_ns'] for x in s['short']):.1f}"
                 if all(x["starts"] for x in s["short"]) else "NON-START")
        lines.append(
            f"| {r['mos']} | {r['temp_c']} | {r['vdd']} "
            f"| {s['long'].get('f_final_mhz', 0):.2f} "
            f"| {s['long'].get('startup_ns', float('nan')):.1f} | {worst} "
            f"| {min(x.get('min_pulse_frac', 0) for x in every):.3f} "
            f"| {duty_cells(s['duty'])} "
            f"| {'ok' if r.get('ramp', {}).get('oscillates') else 'FAIL'} "
            f"| {s['solver']}, {r.get('ramp', {}).get('solver', '-')} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
