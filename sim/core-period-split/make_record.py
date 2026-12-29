#!/usr/bin/env python3
"""Write an append-only Markdown record from a `klt sim` deck-list run or a
directory of local logs.

    python3 sim/core-period-split/make_record.py <run dir> <record.md> \
        --title "..." --netlist-sha <sha256> [--report <report.json>]

The table comes from `analyze.py`; the environment block from the klt
report when there is one (job id, instance, runner, worker PDK stamp,
ngspice banner). Existing records are never rewritten: the output path
must not exist.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import expected_units, find_logs, parse_log, split  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("record", type=Path)
    ap.add_argument("--title", required=True)
    ap.add_argument("--netlist-sha", required=True)
    ap.add_argument("--cycle", type=int, default=8)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--notes", default="")
    args = ap.parse_args()
    if args.record.exists():
        print(f"refusing to overwrite {args.record}", file=sys.stderr)
        return 1
    if args.report and not args.report.is_file():
        print(f"no such report: {args.report}", file=sys.stderr)
        return 1
    logs = find_logs(args.run)
    if not logs:
        print(f"no unit logs under {args.run}: the run is empty or was not collected", file=sys.stderr)
        return 1
    expected = expected_units(args.run, args.report)
    collected = {deck_id for deck_id, _ in logs}
    if expected and collected - expected:
        print(f"logs for units the run did not ask for: {', '.join(sorted(collected - expected))}", file=sys.stderr)
        return 1
    missing = sorted(expected - collected)
    rows, incomplete = [], []
    for deck_id, path in logs:
        r = split(parse_log(path.read_text(errors="replace")), args.cycle)
        if any(v is None for v in r.values()):
            incomplete.append(deck_id)
            continue
        rows.append((deck_id, r))
    env = []
    if args.report:
        rep = json.loads(args.report.read_text())
        e = rep.get("environment", {})
        rem = e.get("remote", {}) or {}
        we = rem.get("worker_environment", {}) or {}
        pdk = we.get("pdk", {}) or {}
        env.append(f"- **Fleet job**: `{rem.get('job_id')}`, {rem.get('instance_type')} (spot), "
                   f"runner klt {rem.get('runner_klt_version')}, client klt {rem.get('client_klt_version')}, "
                   f"{rem.get('elapsed_seconds')} s elapsed, job state `{rem.get('state')}` (exit {rem.get('exit_code')}: "
                   f"{rep.get('passed')} of {rep.get('unit_count')} units passed)")
        env.append(f"- **Worker PDK**: {pdk.get('variant')} {pdk.get('version') if 'version' in pdk else (pdk.get('install') or {}).get('version')} "
                   f"at `{pdk.get('root')}` (store stamp `{pdk.get('stamp_text')}`, install sha256 `{(pdk.get('install') or {}).get('sha256', '')[:16]}…`)")
        banner = (we.get("simulator") or {}).get("version_banner") or (e.get("engine_build") or {}).get("version_banner") or ""
        ver = next((l.strip("* ") for l in banner.splitlines() if "ngspice-" in l), e.get("engine_version", "?"))
        env.append(f"- **Simulator**: {ver}")
    deck_shas = {}
    for deck_id, _ in rows:
        for cand in args.run.rglob(deck_id + ".spice"):
            deck_shas[deck_id] = hashlib.sha256(cand.read_bytes()).hexdigest()
            break
    total = len(rows) + len(incomplete) + len(missing)
    status = f"characterized ({len(rows)} points; {len(incomplete)} not simulated)"
    if missing:
        status = (f"partial ({len(rows)} of {total} points characterized; {len(incomplete)} not simulated; "
                  f"{len(missing)} not collected)")
    lines = [f"# {args.record.stem}", "",
             f"**Status**: {status}", "",
             f"**Experiment**: core-period-split, cycle {args.cycle}", "",
             f"**Written (UTC)**: {dt.datetime.now(dt.timezone.utc).isoformat()}", "",
             "**Claim**: no accuracy claim. Period of the rcosc core split into timing-network time and "
             "comparator latency, and supply current, at fixed sizing; the conditions are in the table.", "",
             "## Input provenance", "",
             f"- **Netlist**: `design/rcosc_core.spice`, sha256 `{args.netlist_sha}` (schematic, xschem through `klt netlist --block`)",
             "- **Testbench**: `sim/core-period-split/testbench/tb_core.spice` (replica trip-point sweep, allowance or "
             "extracted capacitance on the timing node, 20 fF on `out`)", ""]
    if env:
        lines += ["## Environment", ""] + env + [""]
    if deck_shas:
        lines += ["## Deck hashes (sha256, per unit)", ""]
        lines += [f"- `{k}`: `{v}`" for k, v in sorted(deck_shas.items())] + [""]
    lines += ["## Result", "",
              "Variant names the deck: `base` is the manifest as declared (150 fF allowance, 0.05 ns step, default "
              "tolerances); `extracted` replaces the allowance with the capacitance from `layout/timing_node/`; "
              "`refined` halves the maximum step and tightens reltol/abstol/chgtol tenfold. RC time and delay per "
              "decision record 0002; residual = single-cycle period − (RC time + delay).", "",
              "| variant | MOS | T (C) | VDD (V) | f (MHz) | period (ns) | RC time (ns) | delay (ns) | delay/period | t_dH (ns) | t_dL (ns) | residual (ps) | I_VDD (uA) | vtrip_h (V) | vtrip_l (V) | vh (V) | vl (V) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = {"ff": 0, "fs": 1, "tt": 2, "sf": 3, "ss": 4}
    def parse(deck_id):
        variant, point = deck_id.split("__")
        mos, t, vv = point.split("_")
        return variant, mos, t, vv

    def key(item):
        variant, mos, t, vv = parse(item[0])
        return (variant, order.get(mos, 9), float(t[:-1]), float(vv[:-1]))

    for deck_id, r in sorted(rows, key=key):
        variant, mos, t, vv = parse(deck_id)
        lines.append(f"| {variant} | {mos} | {t[:-1]} | {float(vv[:-1]):.2f} | {r['freq_hz']/1e6:.4f} | {r['period_s']*1e9:.3f} | "
                     f"{r['t_rc_s']*1e9:.3f} | {r['t_delay_s']*1e9:.3f} | {100*r['t_delay_s']/r['period_s']:.2f} % | "
                     f"{r['t_dh_s']*1e9:.3f} | {r['t_dl_s']*1e9:.3f} | {r['residual_s']*1e12:.2f} | {r['iq_a']*1e6:.2f} | "
                     f"{r['vtrip_h_v']:.4f} | {r['vtrip_l_v']:.4f} | {r['vh_dc_v']:.4f} | {r['vl_dc_v']:.4f} |")
    lines.append("")
    if incomplete:
        lines += ["## Not simulated", "",
                  ", ".join(f"`{i}`" for i in incomplete) + " — a required measurement or a "
                  "crossing of the measured cycle is missing; see the unit's `stderr.bin` and `stdout.bin`. "
                  "No figure is quoted for these points.", ""]
    if missing:
        lines += ["## Not collected", "",
                  ", ".join(f"`{i}`" for i in missing) + " — asked for by the run, but no log is under "
                  "the run directory. Nothing is known about these points.", ""]
    if args.notes:
        lines += ["## Notes", "", args.notes, ""]
    args.record.write_text("\n".join(lines))
    print(f"wrote {args.record} ({len(rows)} rows, {len(incomplete)} not simulated, {len(missing)} not collected)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
