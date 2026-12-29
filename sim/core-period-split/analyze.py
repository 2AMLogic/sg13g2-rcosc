#!/usr/bin/env python3
"""Reduce the period-split decks' logs to one row per point.

Reads every unit's ngspice log under a `klt sim` deck-list run directory
(`<run>/<deck id>/stdout.log` or a plain `<dir>/<deck id>.log`), pairs the
crossings of the measured cycle by time (the start-up cycle may produce an
extra crossing of one kind, so indices are not trusted), and writes a
Markdown table and a JSON file.

Method (decision record 0002):
  * `vtrip_h` / `vtrip_l` are the static trip points of the two
    comparators, read from a replica core whose timing node is swept in
    DC: the timing-node voltage at which the replica latch releases.
  * In the transient, cycle k starts at the k-th rise of the drive node
    (`t_rr{k}`) and ends at the next rise. Within it: `t_h` is the
    timing node rising through `vtrip_h`, `t_rf` the drive falling,
    `t_l` the timing node falling through `vtrip_l`.
  * RC time  = (t_h - t_rr) + (t_l - t_rf)
    delay     = (t_rf - t_h) + (t_rr_next - t_l)
    residual  = four-cycle mean period - (RC time + delay for cycle k).
    An absolute residual above 100 ps exceeds the decision record's limit.

    python3 sim/core-period-split/analyze.py <run dir> [--cycle 8] [--out out]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from split_decks import check_pair

MEAS_RE = re.compile(r"^\s*(\w+)\s*=\s*([-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?)", re.M)
ID_RE = re.compile(r"^(?P<variant>[a-z]+)__(?P<mos>[a-z]+)_(?P<temp>-?\d+)c_(?P<vdd>[0-9.]+)v$")


def parse_log(text: str) -> dict[str, float]:
    check_pair(text)
    out: dict[str, float] = {}
    for m in MEAS_RE.finditer(text):
        try:
            out.setdefault(m.group(1), float(m.group(2)))
        except ValueError:
            pass
    return out


def series(d: dict[str, float], prefix: str, n: int = 16) -> list[float]:
    return [d[f"{prefix}{k}"] for k in range(1, n + 1) if f"{prefix}{k}" in d]


def first_after(lst: list[float], t: float) -> float | None:
    return next((x for x in lst if x > t + 1e-12), None)


NO_ROW = ("period_s", "freq_hz", "period_cycle_s", "t_rc_s", "t_delay_s", "t_dh_s", "t_dl_s",
          "residual_s", "iq_a", "vtrip_h_v", "vtrip_l_v", "vh_dc_v", "vl_dc_v", "nb_dc_v",
          "vcap_max_v", "vcap_min_v")
SCALARS = ("iq_avg", "vtrip_h", "vtrip_l", "vh_dc", "vl_dc", "nb_dc", "vcap_max", "vcap_min")
RESIDUAL_LIMIT_PS = 100


def split(d: dict[str, float], cycle: int) -> dict[str, float | None]:
    """One row for `cycle`, or every value `None` if the point is incomplete.

    Drive rises are looked up by their own numbers (`t_rr{cycle}` to
    `t_rr{cycle + 4}`): a missing one must not let a later rise slide into
    its place, which would average five periods as four. Each of the four
    cycles of the window must hold its crossings, in order.
    """
    rr = [d.get(f"t_rr{k}") for k in range(cycle, cycle + 5)]
    rf, th, tl = series(d, "t_rf"), series(d, "t_h"), series(d, "t_l")
    incomplete = dict.fromkeys(NO_ROW)
    if None in rr or any(k not in d for k in SCALARS):
        return incomplete
    events = []
    for start, end in zip(rr, rr[1:]):
        # A crossing borrowed from the next cycle is a missing one.
        tf_k, th_k = first_after(rf, start), first_after(th, start)
        tl_k = first_after(tl, tf_k) if tf_k is not None else None
        if None in (th_k, tf_k, tl_k) or not start < th_k < tf_k < tl_k < end:
            return incomplete
        events.append((th_k, tf_k, tl_k))
    tr, trn = rr[0], rr[1]
    th_, tf, tl_ = events[0]
    period_avg = (rr[4] - rr[0]) / 4
    t_rc = (th_ - tr) + (tl_ - tf)
    t_d = (tf - th_) + (trn - tl_)
    return {
        "period_s": period_avg,
        "freq_hz": 1.0 / period_avg,
        "period_cycle_s": trn - tr,
        "t_rc_s": t_rc,
        "t_delay_s": t_d,
        "t_dh_s": tf - th_,
        "t_dl_s": trn - tl_,
        "residual_s": period_avg - (t_rc + t_d),
        "iq_a": -d["iq_avg"],
        "vtrip_h_v": d["vtrip_h"],
        "vtrip_l_v": d["vtrip_l"],
        "vh_dc_v": d["vh_dc"],
        "vl_dc_v": d["vl_dc"],
        "nb_dc_v": d["nb_dc"],
        "vcap_max_v": d["vcap_max"],
        "vcap_min_v": d["vcap_min"],
    }


def report_units(report: dict) -> dict[str, dict]:
    units = {}
    for unit in report["units"]:
        if unit["id"] in units:
            raise ValueError(f"duplicate unit in report: {unit['id']}")
        units[unit["id"]] = unit
    if len(units) != report.get("unit_count", len(units)):
        raise ValueError("report unit count differs from its unit list")
    return units


def unit_result(log: Path, deck_id: str) -> dict | None:
    """Read a klt unit's own execution result, if present."""
    path = log.with_name("unit.json")
    if not path.is_file():
        return None
    result = json.loads(path.read_text())["result"]
    if result["id"] != deck_id or result["deck"] != deck_id + ".spice":
        raise ValueError(f"{path} does not describe {deck_id}")
    return result


def grade_log(deck_id: str, content: bytes, cycle: int, *results: dict | None) -> dict:
    """A failure in either copy of the execution result overrides stdout."""
    for result in results:
        if result is None:
            continue
        status = result.get("status")
        code = result.get("exit_code")
        timed_out = result.get("timed_out")
        if status != "pass" or code != 0 or timed_out is not False:
            reason = f"status={status}, exit_code={code}, timed_out={timed_out}"
            return {"id": deck_id, "status": "failed", "reason": reason}
    return result_row(deck_id, parse_log(content.decode(errors="replace")), cycle)


def result_row(deck_id: str, measurements: dict[str, float], cycle: int) -> dict:
    values = split(measurements, cycle)
    residual = values["residual_s"]
    if residual is None:
        return {"id": deck_id, "status": "incomplete"}
    point = ID_RE.fullmatch(deck_id)
    return {
        **values, "id": deck_id, "variant": point["variant"], "mos": point["mos"],
        "temp_c": float(point["temp"]), "vdd_v": float(point["vdd"]),
        "status": "residual_exceeded" if abs(residual) > RESIDUAL_LIMIT_PS * 1e-12 else "ok",
    }


def result_table(rows: list[dict], *, include_taps: bool = False) -> list[str]:
    columns = ["variant", "MOS", "T (C)", "VDD (V)", "f (MHz)", "period (ns)", "RC time (ns)",
               "delay (ns)", "delay/period", "t_dH (ns)", "t_dL (ns)", "residual (ps)",
               "I_VDD (uA)", "vtrip_h (V)", "vtrip_l (V)"]
    if include_taps:
        columns.extend(["vh (V)", "vl (V)"])
    columns.append("status")
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for r in rows:
        cells = [r["variant"], r["mos"], f"{r['temp_c']:g}", f"{r['vdd_v']:.2f}",
                 f"{r['freq_hz']/1e6:.4f}", f"{r['period_s']*1e9:.3f}", f"{r['t_rc_s']*1e9:.3f}",
                 f"{r['t_delay_s']*1e9:.3f}", f"{100*r['t_delay_s']/r['period_s']:.2f} %",
                 f"{r['t_dh_s']*1e9:.3f}", f"{r['t_dl_s']*1e9:.3f}", f"{r['residual_s']*1e12:.2f}",
                 f"{r['iq_a']*1e6:.2f}", f"{r['vtrip_h_v']:.4f}", f"{r['vtrip_l_v']:.4f}"]
        if include_taps:
            cells.extend([f"{r['vh_dc_v']:.4f}", f"{r['vl_dc_v']:.4f}"])
        cells.append(r["status"])
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def find_logs(run: Path) -> list[tuple[str, Path]]:
    """`(deck id, log)` for every unit under a run directory.

    A deck-list unit directory is named after its deck id and holds
    `stdout.bin`/`stdout.log` (klt) or `ngspice.log` (older runners); a
    flat directory of `<deck id>.log` files is accepted too. Anything
    whose id is not a deck id is ignored.
    """
    logs = {}
    for p in sorted(run.rglob("*")):
        if p.suffix not in (".log", ".bin") or not p.is_file():
            continue
        if p.name.startswith("stderr"):
            continue
        deck_id = p.parent.name if p.stem in ("stdout", "ngspice") else p.stem
        if ID_RE.fullmatch(deck_id):
            if deck_id in logs:
                raise ValueError(f"multiple logs for {deck_id}: {logs[deck_id]} and {p}")
            logs[deck_id] = p
    return list(logs.items())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--cycle", type=int, default=8)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    try:
        logs = find_logs(args.run)
        report = args.run / "report.json"
        units = report_units(json.loads(report.read_text())) if report.exists() else None
        rows = []
        for deck_id, path in logs:
            row = grade_log(deck_id, path.read_bytes(), args.cycle,
                            units[deck_id] if units is not None else None, unit_result(path, deck_id))
            rows.append(row)
            if row["status"] == "failed":
                print(f"{deck_id}: {row['reason']}", file=sys.stderr)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    measured = [r for r in rows if r["status"] not in ("failed", "incomplete")]
    measured.sort(key=lambda r: (r["variant"], r["mos"], r["temp_c"], r["vdd_v"]))
    print("\n".join(result_table(measured)))
    if args.out:
        args.out.write_text(json.dumps({"cycle": args.cycle, "rows": rows}, indent=2) + "\n")
    return 0 if measured and all(r["status"] in ("ok", "incomplete") for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
