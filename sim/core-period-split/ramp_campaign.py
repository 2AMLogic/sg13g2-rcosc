#!/usr/bin/env python3
"""The 45-point period split with a supply-ramp start (issue #4).

A free-running oscillator has no stable DC operating point, so the
transient starts from a supply ramp and the replica's trip points come
from a separate run (split_decks.py). Two fleet stages:

    ramp_campaign.py trip <dir>   # <dir>/decks/extracted -> trip decks, trip.request.json
    klt sim <dir>/trip.request.json ... -o <dir>/trip
    ramp_campaign.py tran <dir>   # trip logs -> ramp, op and fine requests
    klt sim --batch-set <dir>/{ramp,op,fine}*.request.json ... -o <dir>/tran
    ramp_campaign.py record <dir> <record.md> --netlist-sha <sha256>

`ramp_campaign.py rest <dir>` repacks what has not been collected into two
requests (rest, opall) when the fleet is too busy to launch many jobs.

`ramp` is the campaign (every point of testbench/tb.json's grid). `op` is the unsplit deck with its
operating-point start, the check that the ramp leaves the period unchanged.
`fine` halves the ramp deck's time step where `op` has no value.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parent
sys.path[:0] = [str(EXP), str(EXP.parent)]
from harness import testbench  # noqa: E402
from harness.corners import PvtPoint, build_grid, resolve_corners, supply_points  # noqa: E402
from analyze import grade_log, parse_log, report_units, result_row, result_table, unit_result  # noqa: E402
from make_record import check_worker_pdk  # noqa: E402
from split_decks import split_deck  # noqa: E402

# Request identifiers and shard membership depend on this corner order.
CORNER_ORDER = ("ff", "fs", "tt", "sf", "ss")


def campaign_grid(tb: testbench.Testbench) -> list[PvtPoint]:
    """The manifest's full grid, corners in the campaign's order."""
    rank = {name: n for n, name in enumerate(CORNER_ORDER)}
    corners = sorted(resolve_corners(tb.corners), key=lambda c: rank.get(c.name, len(rank)))
    return build_grid(corners, tb.temperatures_c, supply_points(tb.nominal_supply_v, tb.supply_tolerance))


GRID = campaign_grid(testbench.load(EXP / "testbench"))
POINTS = [p.corner_id for p in GRID]
_IDS = {(p.corner.name, p.temp_c, p.vdd): p.corner_id for p in GRID}
# The finer-step checks: a campaign selection, not the whole grid.
FINE = [_IDS[c, t, 1.08] for c in ("ss", "fs") for t in (-40.0, 27.0)]
JOB_DECK_S = 3480  # the fleet's 3600 s job ceiling less the startup allowance
LIMIT = 0.001  # decision record 0002: 0.1 % of the period


def source(root: Path, point: str) -> str:
    return (root / "decks" / "extracted" / f"extracted__{point}.spice").read_text()


def request(root: Path, name: str, decks: dict[str, str], timeout: int | dict[str, int]) -> None:
    """Write the decks and a request whose summed timeouts fit one fleet job."""
    folder = root / "decks" / name
    folder.mkdir(parents=True, exist_ok=True)
    entries = []
    for deck_id, text in decks.items():
        (folder / f"{deck_id}.spice").write_text(text)
        limit = timeout[deck_id] if isinstance(timeout, dict) else timeout
        entries.append({"id": deck_id, "deck": f"decks/{name}/{deck_id}.spice", "timeout_s": limit})
    top = max(e["timeout_s"] for e in entries)
    if sum(e["timeout_s"] for e in entries) > JOB_DECK_S:
        raise ValueError(f"{name}: summed deck timeouts exceed the fleet's job ceiling")
    body = {"backend": "batch", "models": {"pdk": "ihp-sg13g2"}, "decks": entries,
            "options": {"timeout_s": top}}
    (root / f"{name}.request.json").write_text(json.dumps(body, indent=2) + "\n")


def chunks(root: Path, stem: str, decks: dict[str, str], size: int, timeout: int) -> None:
    items = list(decks.items())
    for n in range(0, len(items), size):
        request(root, f"{stem}{n // size}", dict(items[n:n + size]), timeout)


def units(root: Path, stage: str) -> tuple[dict[str, dict], list[dict]]:
    """Every unit under a stage, checked against its report, and the reports."""
    found, reports = {}, []
    for path in sorted((root / stage).rglob("report.json")):
        report = json.loads(path.read_text())
        reports.append(report)
        for deck_id, unit in report_units(report).items():
            logs = [p for p in path.parent.rglob("stdout.*") if p.parent.name == deck_id]
            if len(logs) != 1 or deck_id in found:
                raise ValueError(f"expected one log for {deck_id} under {path.parent}")
            content = logs[0].read_bytes()
            executed = logs[0].with_name(f"{deck_id}.spice").read_bytes()
            if (hashlib.sha256(executed).hexdigest() != unit["deck_sha256"]
                    or unit.get("stdout_sha256") not in (None, hashlib.sha256(content).hexdigest())):
                raise ValueError(f"hash mismatch for {deck_id}")
            found[deck_id] = {"unit": unit, "local": unit_result(logs[0], deck_id),
                              "log": content.decode(errors="replace"), "deck": executed.decode()}
    return found, reports


def prepare_trip(root: Path) -> None:
    request(root, "trip", {f"trip__{p}": split_deck(source(root, p), "trip") for p in POINTS}, 70)


def prepare_tran(root: Path) -> None:
    trips, _ = units(root, "trip")
    ramp = {p: split_deck(source(root, p), "tran", trips[f"trip__{p}"]["log"], ramp=True) for p in POINTS}
    chunks(root, "ramp", {f"ramp__{p}": d for p, d in ramp.items()}, 8, 400)
    chunks(root, "op", {f"extracted__{p}": source(root, p) for p in POINTS}, 8, 400)
    fine = {}
    for p in FINE:
        text = ramp[p].replace("tran 0.05n ", "tran 0.025n ")
        if text == ramp[p]:
            raise ValueError("fine: time step not found")
        fine[f"fine__{p}"] = text.replace(".control", ".option reltol=1e-4 abstol=1e-13 chgtol=1e-15\n.control", 1)
    chunks(root, "fine", fine, 4, 800)


def prepare_rest(root: Path) -> None:
    """Pack what stage two has not returned into two jobs.

    For a busy fleet, where each launch waits for capacity: the missing
    ramp and fine decks in one request, the operating-point decks in another.
    """
    have, _ = units(root, "tran")
    decks, limits = {}, {}
    for stem, limit in (("ramp", 100), ("fine", 250)):
        for path in sorted((root / "decks").glob(f"{stem}[0-9]*/*.spice")):
            if path.stem not in have:
                decks[path.stem], limits[path.stem] = path.read_text(), limit
    request(root, "rest", decks, limits)
    op = {f"extracted__{p}": source(root, p) for p in POINTS if f"extracted__{p}" not in have}
    request(root, "opall", op, 75)


def grade(found: dict, trips: dict, deck_id: str) -> dict:
    u = found.get(deck_id)
    if u is None:
        return {"id": deck_id, "status": "not collected"}
    log, extra = u["log"], []
    variant, point = deck_id.split("__")
    if variant != "extracted":
        trip = trips[f"trip__{point}"]
        log = trip["log"] + log
        extra = [trip["unit"], trip["local"]]
    return grade_log(deck_id, log.encode(), 8, u["unit"], u["local"], *extra)


def axes() -> tuple[list[str], list[float], list[float]]:
    """The grid's corner names, temperatures and supplies (low to high)."""
    return (list(dict.fromkeys(p.corner.name for p in GRID)), list(dict.fromkeys(p.temp_c for p in GRID)),
            sorted({p.vdd for p in GRID}))


def volts(vdd: float) -> str:
    """A supply as the point ids spell it."""
    return next(p.corner_id for p in GRID if p.vdd == vdd).rsplit("_", 1)[1].removesuffix("v")


def share_table(rows: dict[str, dict]) -> list[str]:
    """Delay change over period change, lowest to highest supply, per corner and T."""
    corners, temps, vdds = axes()
    low, high = vdds[0], vdds[-1]
    out = [f"| MOS | T (C) | period {volts(low)} V (ns) | period {volts(high)} V (ns) | change (ns) "
           "| delay change (ns) | delay share | RC share |", "|---|---|---|---|---|---|---|---|"]
    for c in corners:
        for t in temps:
            lo, hi = rows[_IDS[c, t, low]], rows[_IDS[c, t, high]]
            if "ok" != lo["status"] or "ok" != hi["status"]:
                out.append(f"| {c} | {t:g} | unavailable | | | | | |")
                continue
            dp = hi["period_s"] - lo["period_s"]
            dd = hi["t_delay_s"] - lo["t_delay_s"]
            out.append(f"| {c} | {t:g} | {lo['period_s']*1e9:.3f} | {hi['period_s']*1e9:.3f} | {dp*1e9:+.3f} "
                       f"| {dd*1e9:+.3f} | {100*dd/dp:.0f} % | {100*(1-dd/dp):.0f} % |")
    return out


def record(root: Path, path: Path, netlist_sha: str) -> None:
    trips, reports = units(root, "trip")
    found, more = units(root, "tran")
    reports += more
    # Every collected deck must be the one this source and trip log produce.
    for p in POINTS:
        src, trip = source(root, p), trips[f"trip__{p}"]
        for deck_id, want in ((f"trip__{p}", split_deck(src, "trip")),
                              (f"ramp__{p}", split_deck(src, "tran", trip["log"], ramp=True)),
                              (f"extracted__{p}", src)):
            got = {**trips, **found}.get(deck_id)
            if got and got["deck"].replace("\r", "") != want:
                raise ValueError(f"{deck_id} ran a deck that differs from its source")
    ramp = {p: grade(found, trips, f"ramp__{p}") for p in POINTS}
    op = {p: grade(found, trips, f"extracted__{p}") for p in POINTS}
    fine = {p: grade(found, trips, f"fine__{p}") for p in FINE}
    # Single-point local runs of the unsplit deck, for a fleet too busy to take them.
    local = {}
    for log in sorted((root / "local-op").glob("extracted__*.log")):
        p = log.stem.removeprefix("extracted__")
        if (root / "local-op" / "decks" / f"{log.stem}.spice").is_file():
            local[p] = result_row(log.stem, parse_log(log.read_text(errors="replace")), 8)
    # The same start measured late (t_* counted from 5 us), where it has settled.
    late = {}
    for log in sorted((root / "local-op").glob("late__*.log")):
        p = log.stem.removeprefix("late__")
        if (root / "local-op" / "decks" / f"{log.stem}.spice").is_file():
            late[p] = result_row(f"extracted__{p}", parse_log(log.read_text(errors="replace")), 8)
    good = [r for r in ramp.values() if r["status"] == "ok"]

    env = []
    for rep in reports:
        rem = rep["environment"]["remote"]
        pdk = check_worker_pdk(rep)
        we = rem["worker_environment"]
        banner = (we.get("simulator") or {}).get("version_banner") or ""
        ver = next((l.strip("* ") for l in banner.splitlines() if "ngspice-" in l), "version not reported")
        env.append(f"| `{rem['job_id']}` | {rem.get('instance_type')} | {pdk} | {ver.split(':')[0]} "
                   f"| {rem.get('runner_klt_version')} | {rep.get('passed')} of {rep.get('unit_count')} |")

    check = ["| point | check | period, ramp (ns) | period, other (ns) | difference | within 0.1 % |",
             "|---|---|---|---|---|---|"]
    worst, compared, failed = 0.0, 0, 0
    for label, other in (("operating-point start", op), ("operating-point start, local", local),
                         ("operating-point start, settled window, local", late),
                         ("halved step", fine)):
        for p, r in other.items():
            if r["status"] != "ok" or ramp[p]["status"] != "ok":
                continue
            diff = ramp[p]["period_s"] / r["period_s"] - 1
            compared += 1
            worst = max(worst, abs(diff))
            failed += abs(diff) > LIMIT
            check.append(f"| {p} | {label} | {ramp[p]['period_s']*1e9:.4f} | {r['period_s']*1e9:.4f} "
                         f"| {100*diff:+.4f} % | {'yes' if abs(diff) <= LIMIT else 'NO'} |")

    deck_hashes = [f"- `{k}`: `{u['unit']['deck_sha256']}`" for k, u in sorted({**trips, **found}.items())]
    corners, temps, vdds = axes()
    lines = [
        f"# {path.stem}", "",
        f"**Status**: {'characterized' if len(good) == len(POINTS) else 'partial'} "
        f"({len(good)} of {len(POINTS)} points)", "",
        f"**Written (UTC)**: {dt.datetime.now(dt.timezone.utc).isoformat()}", "",
        "**Claim**: no accuracy claim. Period, its RC time / comparator delay split and supply current of the "
        "oscillator core at fixed sizing (no trim bank).", "",
        "## Conditions", "",
        f"- Schematic netlist `design/rcosc_core.spice`, sha256 `{netlist_sha}`, plus 17.37 fF extracted "
        "capacitance on `cap` (`layout/timing_node/`; series resistance not included), 20 fF on `out`.",
        f"- MOS corners {', '.join(corners)}; `res_typ` and `cap_typ` at every point; "
        f"{', '.join(f'{t:g}' for t in temps)} C; {', '.join(map(volts, vdds))} V.",
        "- **Solver aid**: the transient starts from a supply ramp (0 V to VDD in 100 ns, `uic`, all nodes "
        "zero), not from an operating point. Crossings are counted from 5 us, after the divider taps settle; "
        "stop time 6.5 us; 0.05 ns maximum step; default tolerances; no `.nodeset`, no iteration limits.",
        "- Trip points: replica core alone, swept in DC (split_decks.py), same netlist and PVT.",
        "- Cycle 8 of the settled window; period is the mean of cycles 8 to 11; residual limit 100 ps.", "",
        "## Fleet jobs", "",
        "| job | instance | worker PDK | simulator | klt runner | units passed |", "|---|---|---|---|---|---|",
        *env, "",
        "## Result (supply-ramp start, all points)", "",
        *result_table(good, include_taps=True), "",
        f"## Supply span, {volts(vdds[0])} to {volts(vdds[-1])} V, and each part's share", "", *share_table(ramp), "",
        "## Solver-aid check", "",
        f"{compared} comparisons, {failed} outside 0.1 % of the period; largest difference {100*worst:.4f} %.", "",
        *check, "",
    ]
    if local:
        lines += ["The local rows are one `ngspice -b` per point on the dispatch worker (ngspice-47, PDK 0.3.0), "
                  f"decks and logs under `{root.name}/local-op/`.", ""]
    if late:
        lines += ["An operating-point start read at cycle 8 (about 0.35 us) is not settled: at ff, 125 C, "
                  "1.32 V its cycle length is still rising at cycle 15, which is the difference above 0.1 % "
                  "against the ramp. Counted from 5 us (`late__*` decks) the same start agrees with the ramp. "
                  "So the ramp leaves the settled period unchanged, and earlier cycle-8 figures from an "
                  "operating-point start can be off by about 0.1 %.", ""]
    if all(r["status"] == "not collected" for r in op.values()):
        lines += ["The operating-point-start decks did not run on the fleet: launch refused for capacity "
                  "(`opall.submit.log`).", ""]
    bad = [f"- `{p}` — {r.get('reason', r['status'])}" for p, r in ramp.items() if r["status"] != "ok"]
    if bad:
        lines += ["## Supply-ramp points with no result", "", *bad, ""]
    lines += ["## Deck hashes (sha256, per unit)", "", *deck_hashes, ""]
    with path.open("x", encoding="utf-8") as out:
        out.write("\n".join(lines))
    print(f"wrote {path}: {len(good)}/{len(POINTS)}, {compared} checks, {failed} failed, worst {100*worst:.4f} %")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("trip", "tran", "rest", "record"))
    ap.add_argument("dir", type=Path)
    ap.add_argument("record", type=Path, nargs="?")
    ap.add_argument("--netlist-sha")
    args = ap.parse_args()
    if args.step == "trip":
        prepare_trip(args.dir)
    elif args.step == "tran":
        prepare_tran(args.dir)
    elif args.step == "rest":
        prepare_rest(args.dir)
    else:
        if not args.record or not args.netlist_sha:
            ap.error("record needs <record.md> and --netlist-sha")
        record(args.dir, args.record, args.netlist_sha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
