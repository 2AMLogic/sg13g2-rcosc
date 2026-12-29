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
from collections import defaultdict
from pathlib import Path

EXP = Path(__file__).resolve().parent
sys.path[:0] = [str(EXP), str(EXP.parent)]
from analyze import (ID_RE, RESIDUAL_LIMIT_PS, find_logs, grade_log, report_units,  # noqa: E402
                     result_table, unit_result)
from harness import toolchain  # noqa: E402


def check_worker_pdk(report: dict) -> str | None:
    """Use the worker's executed model revision, not the submitting host's."""
    remote = report.get("environment", {}).get("remote")
    if not remote and report.get("backend") != "batch":
        return None
    worker = (remote or {}).get("worker_environment") or {}
    pdk = worker.get("pdk") or {}
    if pdk.get("models_staged") or pdk.get("stamp_scope") != "executed":
        raise ValueError("worker PDK stamp does not describe the executed models")
    install = pdk.get("install") or {}
    versions = {v for v in (pdk.get("version"), install.get("version")) if v}
    stamp = pdk.get("stamp_text") or ""
    if stamp.startswith("store:"):
        versions.add(stamp.removeprefix("store:"))
    if not versions:
        raise ValueError("missing executed worker PDK revision")
    pins = toolchain.load_pins(EXP.parent)
    for version in sorted(versions):
        drift = toolchain.pdk_drift(version, pins)
        if drift:
            raise ValueError(f"worker PDK: {drift}")
    if len(versions) != 1:
        raise ValueError("conflicting worker PDK revisions")
    return versions.pop()


def receipt_digest(deck_id: str, deck_sha: str) -> str:
    """klt deck_inputs digest for the self-contained requests from build_decks.py.

    The receipt covers the input key and worker settings, whereas the report's
    deck_sha256 covers just the deck bytes.
    """
    key = {
        "engine": "ngspice", "deck": deck_id + ".spice", "deck_sha256": deck_sha,
        "inputs": {}, "includes": {}, "outputs": [], "timeout_s": 1800.0,
        "worker": {"models": {"pdk": "ihp-sg13g2"}, "ngspice_binary": None,
                   "ngspice_init": [], "threads_per_worker": None},
    }
    return hashlib.sha256(json.dumps(key, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def collected_deck_sha(run: Path, deck_id: str, log: Path, candidates: list[Path], unit: dict | None) -> str:
    if log.parent not in (run, run / deck_id):
        raise ValueError(f"{log} belongs to a nested run; select its run directory")
    beside_log = log.with_name(deck_id + ".spice")
    if unit is not None:
        # klt captures the executed deck alongside stdout. A separate decks/
        # tree may also contain the original local input, with different paths.
        digest = hashlib.sha256(beside_log.read_bytes()).hexdigest()
        if digest != unit["deck_sha256"]:
            raise ValueError(f"{beside_log} differs from the deck recorded in {log.with_name('unit.json')}")
        return digest
    if not candidates:
        raise ValueError(f"no deck for {deck_id} under {run}")
    if len(candidates) > 1:
        raise ValueError(f"multiple decks for {deck_id}: {', '.join(map(str, candidates))}")
    deck = candidates[0]
    if deck != beside_log and not deck.is_relative_to(run / "decks"):
        raise ValueError(f"{deck} is outside the unit that produced {log}")
    return hashlib.sha256(deck.read_bytes()).hexdigest()


def collect(run: Path, report_path: Path | None, cycle: int = 8):
    """Bind each log to its deck and reconcile coverage before writing a record."""
    logs = find_logs(run)
    if not logs:
        raise ValueError(f"no unit logs under {run}: the run is empty or was not collected")
    decks = defaultdict(list)
    for deck in sorted(run.rglob("*.spice")):
        if ID_RE.fullmatch(deck.stem):
            decks[deck.stem].append(deck)

    local_report = run / "report.json"
    report = worker_version = None
    units = {}
    if report_path is not None or local_report.exists():
        report = json.loads((report_path or local_report).read_text())
        if report_path and local_report.exists() and not report_path.samefile(local_report):
            if report != json.loads(local_report.read_text()):
                raise ValueError(f"{report_path} conflicts with the run's {local_report}")
        units = report_units(report)
        worker_version = check_worker_pdk(report)

    receipt_file = run / "batch-receipt.json"
    receipt = json.loads(receipt_file.read_text()) if receipt_file.exists() else None
    if receipt is not None:
        expected = set(receipt["deck_inputs"])
        if len(expected) != receipt.get("unit_count", len(expected)):
            raise ValueError("batch receipt unit count differs from its inputs")
        if report is not None:
            job_id = report["environment"]["remote"]["job_id"]
            if set(units) != expected or job_id != receipt["job_id"]:
                raise ValueError("report and batch receipt describe different runs")
    elif report is not None:
        expected = set(units)
    else:
        expected = set(decks)

    collected = {}
    for deck_id, log in logs:
        if deck_id not in expected:
            raise ValueError(f"unexpected unit {deck_id} under {run}")
        unit = unit_result(log, deck_id)
        deck_sha = collected_deck_sha(run, deck_id, log, decks[deck_id], unit)
        if report is not None and deck_sha != units[deck_id]["deck_sha256"]:
            raise ValueError(f"deck hash mismatch for {deck_id} against report")
        if report is None and receipt is not None:
            if receipt_digest(deck_id, deck_sha) != receipt["deck_inputs"][deck_id]:
                raise ValueError(f"input hash mismatch for {deck_id} against batch receipt")
        content = log.read_bytes()
        stdout_sha = units.get(deck_id, {}).get("stdout_sha256")
        if stdout_sha and hashlib.sha256(content).hexdigest() != stdout_sha:
            raise ValueError(f"log hash mismatch for {deck_id} against report")
        row = grade_log(deck_id, content, cycle, units.get(deck_id), unit)
        collected[deck_id] = (row, deck_sha)
    return collected, sorted(expected - collected.keys()), report, worker_version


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
    try:
        collected, missing, rep, worker_version = collect(args.run, args.report, args.cycle)
    except (OSError, ValueError, KeyError, TypeError, toolchain.PinsError) as exc:
        print(f"cannot record {args.run}: {exc}", file=sys.stderr)
        return 1
    results = [row for row, _ in collected.values()]
    rows = [r for r in results if r["status"] in ("ok", "residual_exceeded")]
    failures = {r["id"]: r["reason"] for r in results if r["status"] == "failed"}
    incomplete = [r["id"] for r in results if r["status"] == "incomplete"]
    exceeded = sum(r["status"] == "residual_exceeded" for r in rows)
    env = []
    if rep is not None:
        e = rep.get("environment", {})
        rem = e.get("remote", {}) or {}
        we = rem.get("worker_environment", {}) or {}
        pdk = we.get("pdk", {}) or {}
        if rem.get("job_id"):
            capacity = f" ({rem['capacity']})" if rem.get("capacity") else ""
            env.append(f"- **Fleet job**: `{rem['job_id']}`, {rem.get('instance_type')}{capacity}, "
                       f"runner klt {rem.get('runner_klt_version')}, client klt {rem.get('client_klt_version')}, "
                       f"{rem.get('elapsed_seconds')} s elapsed, job state `{rem.get('state')}` (exit {rem.get('exit_code')}: "
                       f"{rep.get('passed')} of {rep.get('unit_count')} units passed)")
        if pdk:
            install = pdk.get("install") or {}
            env.append(f"- **Worker PDK**: {pdk.get('variant')} {worker_version} "
                       f"at `{pdk.get('root')}` (store stamp `{pdk.get('stamp_text')}`, "
                       f"install sha256 `{(install.get('sha256') or '')[:16]}…`)")
        banner = (we.get("simulator") or {}).get("version_banner") or (e.get("engine_build") or {}).get("version_banner") or ""
        ver = next((l.strip("* ") for l in banner.splitlines() if "ngspice-" in l), e.get("engine_version"))
        if ver:
            env.append(f"- **Simulator**: {ver}")
    total = len(collected) + len(missing)
    accepted = len(rows) - exceeded
    not_simulated = len(incomplete) + len(failures)
    status = f"characterized ({accepted} points; {not_simulated} not simulated)"
    if missing or exceeded or failures:
        rejected = f"{exceeded} outside the residual limit; " if exceeded else ""
        status = (f"partial ({accepted} of {total} points characterized; {rejected}{not_simulated} not simulated; "
                  f"{len(missing)} not collected)")
    if rep is None and (args.run / "batch-receipt.json").exists():
        status += " — worker PDK unverified (receipt only)"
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
    lines += ["## Deck hashes (sha256, per unit)", ""]
    lines += [f"- `{k}`: `{sha}`" for k, (_, sha) in sorted(collected.items())] + [""]
    lines += ["## Result", "",
              "Variant names the deck: `base` is the manifest as declared (150 fF allowance, 0.05 ns step, default "
              "tolerances); `extracted` uses the extracted `cpar` value specified in that unit's deck; "
              "`refined` halves the maximum step and tightens reltol/abstol/chgtol tenfold. RC time and delay per "
              "decision record 0002. Residual = four-cycle mean period − (RC time + delay). "
              f"The absolute residual limit is {RESIDUAL_LIMIT_PS} ps.", ""]
    order = {"ff": 0, "fs": 1, "tt": 2, "sf": 3, "ss": 4}
    rows.sort(key=lambda r: (r["variant"], order.get(r["mos"], 9), r["temp_c"], r["vdd_v"]))
    lines.extend(result_table(rows, include_taps=True))
    lines.append("")
    if incomplete or failures:
        lines += ["## Not simulated", ""]
        lines += [f"- `{i}` — {reason}" for i, reason in sorted(failures.items())]
        lines += [f"- `{i}` — a required measurement or crossing is missing" for i in incomplete]
        lines += ["", "See the unit's `stderr.bin` and `stdout.bin`. No figure is quoted for these points.", ""]
    if missing:
        lines += ["## Not collected", "",
                  ", ".join(f"`{i}`" for i in missing) + " — asked for by the run, but no log is under "
                  "the run directory. Nothing is known about these points.", ""]
    if args.notes:
        lines += ["## Notes", "", args.notes, ""]
    try:
        with args.record.open("x", encoding="utf-8") as output:
            output.write("\n".join(lines))
    except FileExistsError:
        print(f"refusing to overwrite {args.record}", file=sys.stderr)
        return 1
    print(f"wrote {args.record}: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
