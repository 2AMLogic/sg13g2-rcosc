#!/usr/bin/env python3
"""Calibrate across all 256 codes, hold one code per corner, and grade steady-state bounds.

See README.md for the two-core campaign and replay commands.
"""

import argparse
import csv
import json
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import collect_core as collector
import core_campaign as core
import steady

BASE_CORE = ROOT / "design/rcosc_core.spice"
VDDS = (1.08, 1.20, 1.32)
TEMPS = (-40, -15, 0, 25, 55, 85, 105, 125)
F_TARGET = 16e6


def point_id(corner, code, vdd, temp):
    return f"{'-'.join(corner)}-{code:03}-{vdd:.2f}-{temp:+04d}"


def parse_id(name):
    m = re.fullmatch(r"(\w+)-(\w+)-(\w+)-(\d+)-([\d.]+)-([+-]\d+)", name)
    if not m:
        raise ValueError(f"invalid point id {name!r}")
    return (m[1], m[2], m[3]), int(m[4]), float(m[5]), int(m[6])


def point_title(corner, code, vdd, temp):
    return f"* Held-code point {'/'.join(corner)}, code {code}, {vdd:g} V, {temp} C"


DIGEST = re.compile(r", deck [0-9a-f]{16}$")


def signed(text):
    """Add a digest of everything below the title to the title, which ngspice repeats.

    Two cores give one point the same title. The digest ties a transcript to
    the circuit, options and measurements that produced it.
    """
    title, _, body = text.partition("\n")
    return f"{DIGEST.sub('', title)}, deck {collector.sha(body.encode())[:16]}\n{body}"


def unsigned(text):
    """The deck as written before titles carried a digest."""
    title, _, body = text.partition("\n")
    return f"{DIGEST.sub('', title)}\n{body}"


def circuit_nodes(deck):
    """Nodes of the subcircuits a deck defines, and the instances it leaves to the PDK."""
    lines, cells = re.sub(r"\n\+", " ", deck.lower()).split("\n")[1:], {}
    top = inside = []
    for line in lines:
        words = re.sub(r"\s*=\s*", "=", line).split()
        if not words or words[0][0] in "*.":
            if words and words[0] == ".subckt":
                inside = []
                cells[words[1]] = [w for w in words[2:] if "=" not in w], inside
            elif words and words[0] == ".ends":
                inside = top
            elif words and words[0] == ".control":
                break
            continue
        inside.append(words)
    nodes, foreign = set(), set()

    def expand(elements, prefix, ports):
        for name, *rest in elements:
            plain = [w for w in rest if "=" not in w]
            used = plain[:-1] if name[0] == "x" else plain[:2]
            named = [ports.get(n, n if n == "0" else prefix + n) for n in used]
            nodes.update(named)
            if name[0] == "x" and plain[-1] in cells:
                formal, body = cells[plain[-1]]
                expand(body, f"{prefix}{name}.", dict(zip(formal, named)))
            elif name[0] == "x":
                foreign.add(f"{prefix}{name}.")
            elif name[0] not in "cvrif":
                raise ValueError(f"unexpected element {name} in the bench")
    expand(top, "", {})
    return nodes - {"0"}, foreign


def check_circuit(deck, log):
    """Refuse a transcript whose operating points list another circuit's nodes.

    For decks written before the title carried a digest. It tells circuits apart
    by their nodes only, not by device sizes.
    """
    nodes, foreign = circuit_nodes(deck)
    tables = re.findall(r"^Node +Voltage\n-+ +-+\n((?:\S+ +\S+\n)+)", log, re.MULTILINE)
    if not tables:
        raise ValueError("no operating point to identify the circuit of this transcript")
    for table in tables:
        listed = {line.split()[0].lower() for line in table.splitlines()}
        listed = {n for n in listed if "#" not in n and not any(n.startswith(f) for f in foreign)}
        if listed != nodes:
            raise ValueError("transcript of another circuit: nodes "
                             f"{sorted(nodes - listed)} missing, {sorted(listed - nodes)} unexpected")


def check_conditions(log, vdd, temp):
    """Refuse a transcript unless every analysis ran at this supply and temperature.

    ngspice prints both for each transient, after any change made once the deck was read.
    """
    temps = re.findall(r"^Doing analysis at TEMP = (\S+)", log, re.MULTILINE)
    supplies = re.findall(r"^vdd +(\S+)$", log, re.MULTILINE)
    if len(temps) != len(supplies) or not temps:
        raise ValueError("expected a temperature and an operating point for every analysis")
    for quantity, found, wanted in (("C", temps, temp), ("V", supplies, vdd)):
        others = sorted({float(value) for value in found} - {float(wanted)})
        if others:
            raise ValueError(f"the transcript ran at {others} {quantity}, not {wanted:g} {quantity}")


END = "quit\n.endc\n.end\n"


def preamble():
    """How the control block of every bench begins."""
    return f"{core.PRELOADS}\nset num_threads=1\n"


def check_control(deck, vdd, appended="", bisection=True):
    """Refuse a control block other than one generated for this supply, to the byte.

    A control block can change the supply, a device or the crossing level after
    the bench is read. `appended` are qualify.py's long runs: after the
    bisection, or alone in a release.
    """
    ran = deck.partition("\n.control\n")[2]
    measured = [steady.control(vdd, revision) for revision in steady.REVISIONS] if bisection else [""]
    if ran not in [preamble() + text + appended + END for text in measured]:
        raise ValueError(f"the control block is not one generated for {vdd:g} V")


CORE_MARK = "* core netlist goes here"


def reported_decks(work):
    """Deck hashes that the fleet reports kept beside a request name for each unit."""
    found = {}
    for path in sorted(work.glob("report*.json")):
        for row in json.loads(path.read_text())["units"]:
            # A unit that never launched has no hash.
            if row.get("deck_sha256"):
                found.setdefault(row["id"], set()).add(row["deck_sha256"])
    return found


def check_campaign(unit, deck, expected, core_sha256, reported):
    """Refuse a submitted deck that is not this campaign's, whatever its unit says.

    A unit reused with its own deck agrees with itself. `expected` is what the
    generator writes for this point with CORE_MARK as the core. Everything
    before the control block must be that bench around the core with the given
    hash. The control block may be an earlier revision's; unit_streams checks it.
    `reported` comes from reported_decks; a unit no report names rests on the
    bench and the control block alone.
    """
    digest = collector.sha(deck)
    if unit in reported and digest not in reported[unit]:
        raise ValueError(f"{unit}: deck {digest[:16]} is not the one in the fleet report")
    text, made = (unsigned(t).partition("\n.control\n")[0] for t in (deck.decode(), expected))
    head, _, tail = made.partition(CORE_MARK)
    if len(text) < len(head) + len(tail) or not text.startswith(head) or not text.endswith(tail):
        raise ValueError(f"{unit}: deck is not the bench and bank of its point")
    found = collector.sha(text[len(head):len(text) - len(tail)].encode())
    if found != core_sha256:
        raise ValueError(f"{unit}: deck holds core {found[:16]}, not this campaign's {core_sha256[:16]}")


def bench(core_text, corner, code, vdd, temp, ctim):
    return f"""{point_title(corner, code, vdd, temp)}
.temp {temp}
.option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15
{core.model_cards(corner, False)}
{core_text}
Vdd vdd 0 {vdd:g}
Xcore vdd 0 out vc rcosc_core ctim_l={ctim}
Cload out 0 20f
Cpar vc 0 {core.CPAR_VC:.6g}
.ic v(vc)=0
{core.nominal_bank(code, False)}
.save v(out) v(vc) i(vdd)
.control
{preamble()}"""


def screen_deck(core_text, corner, code, vdd, temp, stop):
    """Original 10–30 crossing window used only by the historical attribution screen."""
    return bench(core_text, corner, code, vdd, temp, core.CTIM_LENGTH) + f"""set measureprec=12
tran 0.1n {stop} 0 0.1n
{core.crossings("out", vdd / 2, vdd / 2)}
meas tran vmax MAX v(out) FROM=1u TO=1.9u
meas tran vmin MIN v(out) FROM=1u TO=1.9u
meas tran idd AVG i(vdd) FROM=1u TO=1.9u
quit
.endc
.end
"""


def deck(core_text, corner, code, vdd=1.2, temp=25, ctim=core.CTIM_LENGTH):
    if not core.bank_counts(code)[False]:
        raise ValueError(f"code {code}: the bank has no floating off-state node to measure")
    text = bench(core_text, corner, code, vdd, temp, ctim)
    text = text.replace(".ic v(vc)=0", f".param x0={steady.X_LOW:g}\n.ic v(vc)=0 v(boff)={{x0}}")
    text = text.replace(".save v(out) v(vc) i(vdd)", ".save v(out) v(boff)")
    return signed(text + steady.control(vdd) + END)


def write_request(work, entries, timeout=3000):
    work.mkdir(parents=True, exist_ok=True)
    decks = []
    for name, text in entries:
        (work / f"{name}.spice").write_text(text)
        decks.append({"id": name, "deck": f"{name}.spice", "timeout_s": timeout})
    request = {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": decks,
               "batch": {"job_timeout_s": 3600},
               "options": {"max_workers": 16}}
    (work / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{work}: {len(decks)} decks")


# Every attempted run is retained, so the collector's interval can be recomputed.
FIELDS = ("status", "f_low", "f_high", "swing", "node_low", "node_high", "evidence")


def assess(row):
    """Recompute the interval from the retained runs; reject a row that disagrees."""
    _, _, vdd, _ = parse_id(row["id"])
    result = steady.bound(json.loads(row["evidence"]), vdd)
    for key in ("status", "f_low", "f_high", "swing"):
        if str(row.get(key, "")) != str(result.get(key, "")):
            raise ValueError(f"{row['id']}: {key} disagrees with the retained runs")
    if "f_low" not in result:
        return result["status"], None
    if not result["swing"]:
        return "swing_below_10_90", None
    return result["status"], (result["f_low"], result["f_high"])


def make_row(name, log, deck, recorded=False):
    """One collected point. `recorded` replays tables made before the averaging error
    was bounded, in which every drift beyond DRIFT_FLOOR gave an edge."""
    _, _, vdd, _ = parse_id(name)
    runs = steady.read_runs(log, steady.window_starts(deck))
    if recorded:
        runs = [dict(run, slip=0.0) if "slip" in run else run for run in runs]
    result = steady.bound(runs, vdd)
    return dict(id=name, evidence=json.dumps(runs, separators=(",", ":")),
                **{key: result.get(key, "") for key in FIELDS if key != "evidence"})


def unit_streams(directory, unit, digest, appended=""):
    """All held-code units, including releases, must report the requested point and
    circuit, and have run a generated control block at the requested conditions.
    `appended` are the long runs of a release or a hold (check_control)."""
    point = parse_id(unit.removeprefix("hold-").removeprefix("rel-"))
    title, (_, _, vdd, temp) = point_title(*point), point
    deck = (directory / f"{unit}.spice").read_text()
    carries_digest = DIGEST.search(deck.partition("\n")[0])
    if carries_digest:
        title = signed(f"{title}\n{deck.partition(chr(10))[2]}").partition("\n")[0]
    streams = collector.checked_streams(directory, unit, digest, stamped=True, expected_title=title)
    log = streams[0].decode(errors="replace")
    try:
        if not carries_digest:
            check_circuit(deck, log)
        steady.check_step(deck)
        check_control(deck, vdd, appended, bisection=not unit.startswith("rel-"))
        check_conditions(log, vdd, temp)
    except ValueError as error:
        raise ValueError(f"{unit}: {error}") from error
    return streams


def unit_row(directory, name, digest, recorded=False):
    stdout, stderr = unit_streams(directory, name, digest)
    row = make_row(name, stdout.decode(errors="replace"), (directory / f"{name}.spice").read_text(), recorded)
    return dict(row, deck_sha256=digest, stdout_sha256=collector.sha(stdout),
                stderr_sha256=collector.sha(stderr))


def write_rows(out, rows):
    fields = ("id", "deck_sha256", "stdout_sha256", "stderr_sha256", *FIELDS)
    with out.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def collect(work, out, recorded=False):
    request = json.loads((work / "request.json").read_text())
    units = collector.successful_units(work)
    rows = []
    for entry in request["decks"]:
        name = entry["id"]
        if name not in units:
            raise ValueError(f"{name}: duplicate request or missing unit")
        deck = (work / entry["deck"]).read_bytes()
        digest = collector.sha(deck)
        collector.check_result(units.pop(name), name, digest)
        row = unit_row(work / "out" / name, name, digest, recorded)
        problems = steady.replay_problems(json.loads(row["evidence"]), deck.decode())
        if problems:
            raise ValueError(f"{name}: {'; '.join(problems)}")
        rows.append(row)
    if units or not rows:
        raise ValueError("unexpected or empty unit coverage")
    write_rows(out, rows)
    print(f"{out}: {len(rows)} rows")


def validate_codes(codes):
    if set(codes) != set(core.CORNERS):
        raise ValueError("code map must cover all 45 joint corners")
    if any(type(code) is not int or not 0 < code < core.CODES - 1 for code in codes.values()):
        raise ValueError("held codes must be interior integers (1–254)")


def require_points(rows, expected):
    actual = {r["id"] for r in rows}
    if len(rows) != len(expected) or actual != expected:
        raise ValueError(f"expected {len(expected)} distinct campaign points, got {len(rows)} rows "
                         f"with {len(rows) - len(actual)} duplicates, {len(expected - actual)} missing "
                         f"and {len(actual - expected)} unexpected IDs")


def target_distance(interval):
    """Smallest and largest distance to the target of a frequency in the interval (Hz)."""
    low, high = (f - F_TARGET for f in interval)
    return 0 if low <= 0 <= high else min(abs(low), abs(high)), max(abs(low), abs(high))


def nearest_candidates(intervals):
    """Codes that can win for some set of frequencies allowed by the intervals."""
    distances = {code: target_distance(interval) for code, interval in intervals.items()}
    # A code can win if its best case beats every rival's worst case.
    # Comparing (distance, code) applies the lower-code rule at equality.
    cutoff = min((far, code) for code, (_, far) in distances.items())
    return sorted(code for code, (near, _) in distances.items() if (near, code) <= cutoff)


def calibration_candidates(rows, code_ranges, *, bracket_target=False):
    expected = {point_id(c, n, 1.2, 25) for c, codes in code_ranges.items() for n in codes}
    require_points(rows, expected)
    frequencies = {corner: {} for corner in code_ranges}
    for row in rows:
        corner, code, _, _ = parse_id(row["id"])
        status, interval = assess(row)
        if interval is None:
            raise ValueError(f"{row['id']}: calibration has no usable interval ({status})")
        frequencies[corner][code] = interval
    candidates = {}
    for corner, intervals in frequencies.items():
        if bracket_target and not (min(high for _, high in intervals.values()) < F_TARGET
                                   < max(low for low, _ in intervals.values())):
            raise ValueError(f"{'-'.join(corner)}: calibration intervals do not bracket the target")
        candidates[corner] = nearest_candidates(intervals)
    return candidates


def select_codes(rows):
    """Select a code only if it is nearest throughout the provisional intervals."""
    candidates = calibration_candidates(rows, dict.fromkeys(core.CORNERS, range(core.CODES)))
    unresolved = [f"{'-'.join(corner)}: {possible}" for corner, possible in candidates.items()
                  if len(possible) != 1]
    if unresolved:
        raise ValueError("code selection not resolved by the intervals: " + "; ".join(unresolved))
    codes = {corner: possible[0] for corner, possible in candidates.items()}
    validate_codes(codes)
    return codes


def extrema(points):
    """Outer edges of the measured intervals: lowest lower edge, highest upper edge."""
    if points:
        return {"min": min(points, key=lambda p: p["error_low"]),
                "max": max(points, key=lambda p: p["error_high"])}
    return None


def grid_points(codes):
    for corner, code in codes.items():
        for vdd, temp in product(VDDS, TEMPS):
            yield corner, code, vdd, temp


def require_grid_points(rows, codes):
    require_points(rows, {point_id(*point) for point in grid_points(codes)})


def grade(rows, codes, bounds=(0.025, 0.012)):
    """Screen the grid against the bounds, pending validation of the method."""
    validate_codes(codes)
    require_grid_points(rows, codes)
    bounded, invalid = [], []
    for row in rows:
        corner, code, vdd, temp = parse_id(row["id"])
        status, interval = assess(row)
        point = dict(id=row["id"], corner="-".join(corner), code=code, vdd=vdd, temp=temp)
        if interval:
            low, high = (f / F_TARGET - 1 for f in interval)
            bounded.append(dict(point, error_low=low, error_high=high))
        else:
            invalid.append(dict(point, reason=status))
    result = {
        "points": len(rows), "bounded_points": len(bounded),
        "extremes": extrema(bounded),
        "at_1p20v_25c": extrema([p for p in bounded if p["vdd"] == 1.2 and p["temp"] == 25]),
        "supply_slice_25c": extrema([p for p in bounded if p["temp"] == 25]),
        "temperature_slice_1p20v": extrema([p for p in bounded if p["vdd"] == 1.2]),
        "bounds": {},
    }
    for bound in bounds:
        outside, undecided = [], []
        for p in bounded:
            if p["error_low"] > bound or p["error_high"] < -bound:
                outside.append(dict(p, reason="frequency"))
            elif p["error_high"] > bound or p["error_low"] < -bound:
                undecided.append(dict(p, reason="interval_straddles_bound"))
        failures = invalid + undecided + sorted(
            outside, key=lambda p: -max(abs(p["error_low"]), abs(p["error_high"])))
        # The numerical allowance still needs independent validation at the limits.
        result["bounds"][f"{bound:g}"] = {
            "status": "provisional", "pass": False,
            "failing_points": len(failures), "provisional_misses": len(outside),
            "corners_with_a_failure": len({p["corner"] for p in failures}),
            "failures": failures,
        }
    return result


def grid_entries(core_text, codes, ctim=core.CTIM_LENGTH):
    validate_codes(codes)
    for point in grid_points(codes):
        yield point_id(*point), deck(core_text, *point, ctim=ctim)


def calibration_entries(core_text, ctim=core.CTIM_LENGTH):
    for corner in core.CORNERS:
        for code in range(core.CODES):
            yield point_id(corner, code, 1.2, 25), deck(core_text, corner, code, ctim=ctim)


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def read_codes(path):
    return {tuple(k.split("-")): v for k, v in json.loads(path.read_text()).items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for stage in ("calibrate", "grid"):
        p = sub.add_parser(stage)
        p.add_argument("core", type=Path)
        if stage == "grid":
            p.add_argument("codes", type=Path)
        p.add_argument("work", type=Path)
        p.add_argument("--ctim", default=core.CTIM_LENGTH)
        p.add_argument("--timeout-s", type=int, default=3000)
    c = sub.add_parser("collect")
    c.add_argument("work", type=Path)
    c.add_argument("out", type=Path)
    s = sub.add_parser("select")
    s.add_argument("rows", type=Path)
    s.add_argument("out", type=Path)
    r = sub.add_parser("grade")
    r.add_argument("rows", type=Path)
    r.add_argument("codes", type=Path)
    r.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "grade":
        result = grade(read(args.rows), read_codes(args.codes))
        args.out.write_text(json.dumps(result, indent=1) + "\n")
        for bound, outcome in result["bounds"].items():
            print(bound, outcome["status"].upper(), outcome["failing_points"])
        print(json.dumps(result["extremes"]))
    elif args.command == "select":
        codes = select_codes(read(args.rows))
        args.out.write_text(json.dumps({"-".join(c): n for c, n in codes.items()}, indent=1) + "\n")
    elif args.command == "calibrate":
        write_request(args.work, calibration_entries(args.core.read_text(), args.ctim), args.timeout_s)
    elif args.command == "grid":
        entries = grid_entries(args.core.read_text(), read_codes(args.codes), args.ctim)
        write_request(args.work, entries, args.timeout_s)
    else:
        collect(args.work, args.out)
