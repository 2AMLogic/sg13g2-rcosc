#!/usr/bin/env python3
"""Check the steady-state estimate of steady.py against transients that simply run.

    python3 qualify.py decks PLAN WORK [--core NETLIST]   # request.json, decks and the plan
    python3 qualify.py report WORK OUT [--core NETLIST]   # csv and summary.json from a finished run

PLAN is a record's points.json: the validation points with the length of their
long runs, plain bisection points, and pairs of codes to order.

Three kinds of unit, all on the bench of held_code.bench:

* ``rel-<point>``: from the physical release (`.ic v(vc)=0`, the floating node
  not set), one long transient sampled in 20-cycle windows.
* ``hold-<point>``: the unchanged bisection of held_code.deck, then two long
  transients that start the floating node at the final bracket edges.
* ``<point>``: the unchanged bisection alone.

The report compares each estimate with the transients that did not use it, and
replays the deck's bisection decisions from the collected runs. Every submitted
deck must hold the core given by --core (default: the committed one).
"""

import argparse
import csv
import json
import math
import re
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held_code as h

steady = h.steady
STEP = steady.STEP
AVERAGED = steady.AVERAGED_CYCLES
WINDOW = steady.WINDOW
# 21 rises fit in 2.5 us down to 8.4 MHz; tail windows are 2 us apart.
TAIL_WINDOWS, TAIL_SPACING_US, LAST_START_US = 5, 2.0, 2.5
# A release run is called settled only if the node average over the tail is shown
# to move by less than the rate steady.py cannot resolve (DRIFT_FLOOR per 2.5 us).
FLOOR_RATE = steady.DRIFT_FLOOR / (steady.LATE_US - steady.EARLY_US)  # V per us
# `$&` passes six digits of a crossing time to the AVG cards: steps of 10 ps up to
# 10 us, 0.1 ns up to 100 us and 1 ns beyond. The plate carries the oscillation, so
# a slipped window edge moves the average, by up to about 300 uV beyond 100 us
# and 30 uV before (see node_drift).
# From 1 ms the steps are 10 ns. Edges off by up to 5 ns in a 1 us average allow a
# correction of millivolts (release_motion) against a limit of 64 uV, so no longer
# run is generated until the deck averages without passing times through `$&`.
LONGEST_US = 1000
NODE_SCATTER = 1e-6  # V; the least scatter assumed of an average once slip is removed
STUDENT_95 = {2: 4.303, 3: 3.182}  # two-sided 95 % factor by degrees of freedom
# Only use windows with plate movement (V) far above what slip moves an average.
RELAXING = 5e-3
# A held run repeats its bracket edge's transient. The seven digits kept of the
# bisection's period are worth 0.4 ppm.
REPEAT_PPM = 1
ROUND_OFF_PPM = 1e-6  # far above double precision, far below any reading's error

PLAN = "points.json"


def load_plan(path):
    """The validation plan a request was generated from (see a record's points.json).

    points: corner, code, supply, temperature, release length (us), hold length (us).
    limiting: corner, code, supply, temperature of plain bisection units.
    pairs: corner and two codes whose nearest-code order is to be checked.
    """
    plan = json.loads(path.read_text())
    return {key: [tuple(item) for item in plan[key]] for key in ("points", "limiting", "pairs")}


def name_of(corner, code, vdd, temp):
    return h.point_id(tuple(corner.split("-")), code, vdd, temp)


def window_starts(stop_us):
    """Early windows that match steady.py, a coarse series, then five at the end."""
    if not math.isfinite(stop_us):
        raise ValueError("expected a finite run length")
    if stop_us > LONGEST_US:
        raise ValueError(f"a {stop_us:g} us run cannot show settlement: beyond {LONGEST_US} us "
                         "the plate averages' edges are cut to steps of 10 ns")
    # The comparison always needs the bisection reading. Leave one spacing
    # before the tail so it also has five distinct, evenly spaced windows.
    minimum = steady.LATE_US + TAIL_WINDOWS * TAIL_SPACING_US + LAST_START_US
    if stop_us < minimum:
        raise ValueError(f"need at least {minimum:g} us for the {steady.LATE_US:g} us window "
                         f"and {TAIL_WINDOWS} end windows, got {stop_us:g} us")
    last = stop_us - LAST_START_US
    tail = [last - TAIL_SPACING_US * i for i in range(TAIL_WINDOWS)]
    coarse = [1, 10, 14, 20] + list(range(40, int(stop_us), 20))
    extra = {s for s in coarse if s < tail[-1] - TAIL_SPACING_US}
    return sorted({steady.EARLY_US, steady.LATE_US, *tail} | extra)


def window_cards(starts, vdd):
    """20 cycles and the 16-cycle node average from the first rise after each start."""
    half = f"{vdd / 2:g}"
    cards = []
    for k, start in enumerate(starts):
        cards += [
            f"meas tran qa{k} WHEN v(out)={half} RISE=1 TD={start:g}u",
            f"meas tran qb{k} WHEN v(out)={half} RISE={AVERAGED + 1} TD={start:g}u",
            f"meas tran qc{k} WHEN v(out)={half} RISE={WINDOW + 1} TD={start:g}u",
            f"meas tran qn{k} AVG v(boff) FROM=$&qa{k} TO=$&qb{k}",
        ]
    # Every crossing and each cycle's extrema in the last window.
    start = starts[-1]
    cards += [f"meas tran qr{i} WHEN v(out)={half} RISE={i + 1} TD={start:g}u"
              for i in range(WINDOW + 1)]
    cards += [f"meas tran q{name}{i} {op} v(out) FROM=$&qr{i} TO=$&qr{i + 1}"
              for i in range(WINDOW) for name, op in (("lo", "MIN"), ("hi", "MAX"))]
    return "\n".join(cards) + "\n"


def window_names(count):
    return [f"q{kind}{k}" for k in range(count) for kind in "abcn"]


def release_bench(core_text, corner, code, vdd, temp):
    """The bench with nothing set but v(vc)=0."""
    text = h.bench(core_text, corner, code, vdd, temp, h.core.CTIM_LENGTH)
    saved = ".save v(out) v(vc) i(vdd)"
    if text.count(saved) != 1 or "boff" in text.split(".ic ")[1].split("\n")[0]:
        raise ValueError("unexpected bench")
    return text.replace(saved, ".save v(out) v(boff)")


def release_block(vdd, stop_us):
    return (f"set numdgt=15\nset measureprec=15\ntran {STEP} {stop_us:g}u 0 {STEP}\n"
            + "echo LONG_RUN release 0\n" + window_cards(window_starts(stop_us), vdd)
            + "echo LONG_DONE\n")


def release_deck(core_text, corner, code, vdd, temp, stop_us):
    """One long run from the release."""
    return h.signed(release_bench(core_text, corner, code, vdd, temp) + release_block(vdd, stop_us) + END)


END = h.END


def hold_block(vdd, hold_us):
    cards = window_cards(window_starts(hold_us), vdd)
    runs = "".join(f"""  alterparam x0 = $&const.x{edge}
  reset
  tran {STEP} {hold_us:g}u 0 {STEP}
  echo LONG_RUN {side} $&const.x{edge}
{cards}  destroy $curplot
  setplot const
""" for side, edge in (("below", "lo"), ("above", "hi")))
    return f"setplot const\nif (flo > 0) and (fhi > 0)\n{runs}end\necho LONG_DONE\n"


def hold_deck(core_text, corner, code, vdd, temp, hold_us):
    """The bisection deck, byte for byte below its title, then long runs from its two bracket edges."""
    base = h.deck(core_text, corner, code, vdd, temp)
    if not base.endswith(END):
        raise ValueError("unexpected bisection deck")
    return h.signed(base[:-len(END)] + hold_block(vdd, hold_us) + END)


def bisection_part(deck, vdd, hold_us):
    """Recover the plain bisection deck from a hold deck."""
    block = hold_block(vdd, hold_us) + END
    if not deck.endswith(block):
        raise ValueError("not a hold deck of this length")
    plain = deck[:-len(block)] + END
    return h.signed(plain) if h.DIGEST.search(deck.partition("\n")[0]) else plain


def entries(core_text, plan, names_only=False):
    """Unit ids and decks of a plan, in request order."""
    for corner, code, vdd, temp, release_us, hold_us in plan["points"]:
        point = (tuple(corner.split("-")), code, vdd, temp)
        name = h.point_id(*point)
        yield "rel-" + name, names_only or release_deck(core_text, *point, release_us)
        yield "hold-" + name, names_only or hold_deck(core_text, *point, hold_us)
    for corner, code, vdd, temp in plan["limiting"]:
        point = (tuple(corner.split("-")), code, vdd, temp)
        yield h.point_id(*point), names_only or h.deck(core_text, *point)


# ---------------------------------------------------------------- collection

def long_runs(log, starts):
    """Every long run after the bisection: side, start voltage and its windows."""
    body, done, _ = log.partition("LONG_DONE")
    if not done:
        raise ValueError("unfinished long run")
    runs = []
    for block in re.split(r"^LONG_RUN ", body, flags=re.MULTILINE)[1:]:
        header, text = block.split("\n", 1)
        side, x = header.split()
        if not math.isfinite(float(x)):
            raise ValueError(f"the {side} run has no finite start voltage")
        values = {}
        for name in window_names(len(starts)):
            hits = re.findall(rf"^{name}\s*=\s*(\S+)", text, re.MULTILINE)
            if len(hits) != 1 or not math.isfinite(float(hits[0])):
                raise ValueError(f"expected one finite {name} in the {side} run")
            values[name] = float(hits[0])
        windows = []
        for k, start in enumerate(starts):
            first, end, last = (values[f"q{kind}{k}"] for kind in "abc")
            if not start * 1e-6 <= first < end < last:
                raise ValueError(f"window {k} of the {side} run is out of order")
            if not steady.on_time(start, first, end, (last - first) / WINDOW):
                raise ValueError(f"window {k} of the {side} run was not taken at {start:g} us")
            if last - first <= 2 * steady.SAMPLE_STEP_S:
                raise ValueError(f"window {k} of the {side} run cannot resolve the crossing times")
            windows.append(dict(start_us=start, first_rise=first, last_rise=last,
                                step_s=steady.SAMPLE_STEP_S, avg_duration_s=end - first,
                                hz=WINDOW / (last - first), node=values[f"qn{k}"],
                                slip=steady.edge_slip(text, f"qn{k}", first, end)))
        cycles = steady.read_cycles(text, "q", first, end, last, side)
        runs.append(dict(side=side, x=float(x), windows=windows, **cycles))
    return runs


def unseen_start(window):
    return steady.unseen_start(window["slip"], window["avg_duration_s"], window["step_s"])


def node_change(a, b, vdd):
    """Change of the node average from window a to window b, and the averages' largest error in it (V)."""
    return b["node"] - a["node"], vdd * steady.slip_between(
        [a["slip"], b["slip"]], [a["avg_duration_s"], b["avg_duration_s"]], [a["step_s"], b["step_s"]])


def deck_agreement(log, deck):
    """Problems found when the collected runs are replayed through the rules of `deck`."""
    try:
        runs = steady.read_runs(log, steady.window_starts(deck))
    except ValueError as error:
        return [str(error)]
    return steady.replay_problems(runs, deck)


def print_rounding_ppm(runs):
    """Largest change the seven printed digits make to a 20-cycle period."""
    return max((abs(ppm(r["period"] / r["measured_period"])) for r in runs if "period" in r), default=0.0)


def ppm(ratio):
    return (ratio - 1) * 1e6


def raw_interval(runs, vdd):
    """The bisection's interval before steady.py widens it."""
    result = steady.bound(runs, vdd)
    if "f_low" not in result:
        return result, None
    return result, (result["f_low"] / (1 - steady.MARGIN), result["f_high"] / (1 + steady.MARGIN))


def edge_runs(runs):
    """The last rising and the last falling run, the bracket the deck ends with. None for a side without one."""
    drifts = [(run["late"] - run["early"], run) for run in runs if "late" in run]
    return (next((run for drift, run in reversed(drifts) if drift > steady.DRIFT_FLOOR), None),
            next((run for drift, run in reversed(drifts) if drift < -steady.DRIFT_FLOOR), None))


def check_hold(bisection, long, late_us):
    """Refuse long runs that are not the two bracket edges of their own bisection."""
    edges = edge_runs(bisection)
    # The deck holds edges only when it has both; two starts that met have none.
    expected = [] if None in edges else ["below", "above"]
    if [run["side"] for run in long] != expected:
        raise ValueError(f"expected held runs {expected}, found {[run['side'] for run in long]}")
    for run, edge in zip(long, edges):
        if run["x"] != edge["x"]:
            raise ValueError(f"the {run['side']} run starts at {run['x']:g} V, its bracket edge at {edge['x']:g} V")
        if abs(repeat_ppm(run, edge, late_us)) > REPEAT_PPM:
            raise ValueError(f"the {run['side']} run does not repeat the frequency of its bracket edge")


def repeat_ppm(run, edge, late_us):
    """A held run's reading in the bisection's window against the edge run it repeats."""
    return ppm(late_window(run, late_us)["hz"] * edge["period"] / WINDOW)


def node_drift(windows, vdd=max(h.VDDS)):
    """Fitted movement and its 95 % uncertainty plus the unseen-start allowance (V).

    A window whose excess length is a fraction s of its duration reads s * e too high,
    where e is how far the plate at the window's edge is above its mean. The edges
    are all rises of v(out), so e is one number for the run. It is fitted together
    with a straight drift, and what the two leave over gives the uncertainty.
    Discard the fit if slip and drift cannot be told apart or if explaining
    the averages would require an edge excursion larger than the supply.
    """
    def centred(values):
        mean = sum(values) / len(values)
        return [value - mean for value in values]

    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def without(a, b, factor):
        return [x - factor * y for x, y in zip(a, b)]

    times = centred([w["start_us"] for w in windows])
    nodes, slips = centred([w["node"] for w in windows]), centred([w["slip"] for w in windows])
    span, freedom = windows[-1]["start_us"] - windows[0]["start_us"], len(windows) - 2
    spread = dot(times, times)
    size = dot(slips, slips)
    if size:
        time_projection = dot(times, slips) / size
        node_projection = dot(nodes, slips) / size
        times = without(times, slips, time_projection)
        nodes = without(nodes, slips, node_projection)
        freedom -= 1
    left = dot(times, times)
    if left < 1e-9 * spread:
        return None, math.inf
    rate = dot(times, nodes) / left
    # Project node - rate * time back onto slip to recover e. A relaxing
    # frequency can make slip track the actual transient almost perfectly.
    if size and abs(node_projection - rate * time_projection) > vdd:
        return None, math.inf
    rest = without(nodes, times, rate)
    scatter = max(NODE_SCATTER, math.sqrt(dot(rest, rest) / freedom))
    # AVG's unseen start can track time with no residual. The slope is a
    # weighted sum of the averages, with weights times / left. Each start
    # adds between zero and one step, all with the same edge voltage. The
    # worst bias takes a full step on just the weights of one sign.
    bias = max(sum(max(0, sign * t) * unseen_start(w) for t, w in zip(times, windows))
               for sign in (-1, 1)) * vdd / left
    return rate * span, (STUDENT_95[freedom] * scatter / math.sqrt(left) + bias) * span


def release_motion(windows, vdd):
    """Check the fit and independently bound the net movement for every |e| <= VDD.

    The off plate is driven through its trim capacitor, with shunt capacitance
    and an off switch to ground. Allow a full supply swing about the mean in
    either direction. The same edge offset multiplies both endpoint slips.
    """
    limit = FLOOR_RATE * (windows[-1]["start_us"] - windows[0]["start_us"])
    net, correction = node_change(windows[0], windows[-1], vdd)
    moved, uncertainty = node_drift(windows, vdd)
    decision = None
    # Either check can rule out settlement. Both must support it.
    if abs(net) - correction >= limit or (moved is not None and abs(moved) - uncertainty >= limit):
        decision = False
    elif moved is not None and abs(moved) + uncertainty < limit and abs(net) + correction < limit:
        decision = True
    return dict(node_moved_uv=net * 1e6, node_slip_bound_uv=correction * 1e6,
                node_unseen_start_uv=vdd * max(map(unseen_start, windows)) * 1e6,
                node_drift_uv=moved * 1e6 if moved is not None else None,
                node_drift_uncertainty_uv=uncertainty * 1e6 if math.isfinite(uncertainty) else None,
                settled=decision)


def settled(windows, vdd=max(h.VDDS)):
    """Whether the node moves by less than steady.py can resolve, or None if unresolved."""
    return release_motion(windows, vdd)["settled"]


def hz_range(window):
    """Frequencies a window allows: each of its two rises can lie anywhere in one sample step."""
    duration, error = WINDOW / window["hz"], 2 * window["step_s"]
    return WINDOW / (duration + error), WINDOW / (duration - error)


def tail(run, vdd=max(h.VDDS)):
    """The five end windows: mean and spread of frequency, and the node's movement.

    node_moved_uv and node_range_uv are of the averages as read. node_slip_bound_uv
    includes the unseen start in the net movement bound. Each rise can be
    anywhere in the sample step that brackets it. Expand both ends of each
    20-cycle duration before taking the frequency envelope. The same error
    can recur in every window, including a repeat of the edge run.
    """
    last = run["windows"][-TAIL_WINDOWS:]
    hz, nodes = [w["hz"] for w in last], [w["node"] for w in last]
    return dict(hz=sum(hz) / len(hz), spread_ppm=ppm(max(hz) / min(hz)), node=last[-1]["node"],
                low_hz=min(hz_range(w)[0] for w in last), high_hz=max(hz_range(w)[1] for w in last),
                node_range_uv=(max(nodes) - min(nodes)) * 1e6, **release_motion(last, vdd))


def distance_left(moved, time, drift, span):
    """Largest distance from equilibrium that the end of a relaxing node allows.

    The node moved at least `moved` over the last `time` and at most `drift` over the
    last `span` of it. With R left at the end, its mean relative rate over the two is
    ln(1 + moved/R)/time and ln(1 + drift/R)/span. An exponential has equal rates.
    The bound holds for any node whose relative rate does not fall on the way in.
    Infinite if the movement is compatible with a constant rate of change.
    """
    if drift / span >= moved / time:
        return math.inf
    low, high = 1e-12, 1e3
    for _ in range(100):
        left = math.sqrt(low * high)
        if math.log1p(drift / left) / span >= math.log1p(moved / left) / time:
            low = left
        else:
            high = left
    return high


def residual_hz(windows, vdd, max_hz_per_v=None):
    """Bound the frequency change left given an independent sensitivity limit.

    The plate's relaxation can bound the voltage left under the rate assumption
    in distance_left. Secants to earlier readings cannot bound the frequency
    slope closer to equilibrium. The caller must supply a limit valid throughout
    that remaining range. The physical releases have no such characterization.
    """
    if max_hz_per_v is None:
        return None
    if not math.isfinite(max_hz_per_v) or max_hz_per_v <= 0:
        raise ValueError("expected a finite positive sensitivity limit in Hz/V")
    last = windows[-TAIL_WINDOWS:]
    end, span = last[-1], last[-1]["start_us"] - last[0]["start_us"]
    drift, uncertainty = node_drift(last, vdd)
    if drift is None or abs(drift) > uncertainty:
        return None
    left = []
    for w in windows[:-TAIL_WINDOWS]:
        change, error = node_change(w, end, vdd)
        moved = abs(change) - error
        if w["start_us"] >= steady.LATE_US and moved >= RELAXING:
            left.append(distance_left(moved, end["start_us"] - w["start_us"],
                                      abs(drift) + uncertainty, span))
    bound = max(left, default=math.inf) * max_hz_per_v
    return bound if math.isfinite(bound) else None


def outside_ppm(hz, interval):
    """How far a frequency lies outside an interval (0 inside), signed by side."""
    low, high = interval
    if hz > high:
        return ppm(hz / high)
    if hz < low:
        return -ppm(low / hz)
    return 0.0


def worst_outside_ppm(windows, interval):
    """The largest excursion of any single window outside an interval, signed by side."""
    return max((outside_ppm(w["hz"], interval) for w in windows), key=abs)


def held_windows(run, late_us):
    """The windows of a held run from the one the bisection reads to its end."""
    return [w for w in run["windows"] if w["start_us"] >= late_us]


def node_error(window, vdd):
    """Largest error of one node average (V), with any part of a step before its printed start."""
    return vdd * max(abs(window["slip"]), abs(window["slip"] + unseen_start(window)))


def reversal(run, late_us, vdd):
    """The clearest move of a held run away from the other edge, in its plate and in its frequency.

    From the bisection's reading on, the run from the lower edge may only rise
    and the one from the upper edge only fall, between any two windows. The ends
    alone can hide an excursion between them. Each part is None unless the move
    exceeds the error of its two readings.
    """
    sign = 1 if run["side"] == "below" else -1
    node, hz = [], []
    for a, b in combinations(held_windows(run, late_us), 2):
        change, error = node_change(a, b, vdd)
        if steady.direction(change, error) == -sign:
            node.append((abs(change) - error, dict(from_us=a["start_us"], to_us=b["start_us"],
                                                   moved_uv=change * 1e6, error_uv=error * 1e6)))
        higher, lower = (a, b) if sign > 0 else (b, a)
        gap = ppm(hz_range(higher)[0] / hz_range(lower)[1])
        if gap > ROUND_OFF_PPM:
            hz.append((gap, dict(from_us=a["start_us"], to_us=b["start_us"], beyond_error_ppm=gap)))
    return {key: max(found, key=lambda item: item[0])[1] if found else None
            for key, found in (("node", node), ("hz", hz))}


def swings(run, vdd):
    return steady.swings((run,), vdd)


def late_window(run, late_us):
    """The window of a long run that the bisection reads."""
    windows = [w for w in run["windows"] if w["start_us"] == late_us]
    if len(windows) != 1:
        raise ValueError(f"expected one {late_us:g} us window in the {run['side']} run")
    return windows[0]


def compare(name, vdd, bisection, release, holds, agreement=(), late_us=steady.LATE_US, *,
            max_hz_per_v=None):
    """One validation point: the estimate against the runs that did not use it.

    A release is reported whatever became of its bisection (None if that unit is
    missing); only the comparisons with an interval need one. `late_us` is where
    this point's bisection reads, None if it is missing.
    """
    result, raw = raw_interval(bisection, vdd) if bisection else (dict(status="no_bisection"), None)
    out = dict(id=name, status=result["status"], bisection_runs=len(bisection or ()),
               bisection_reads_from_us=late_us,
               deck_agreement=list(agreement))
    if raw is not None:
        widened = (result["f_low"], result["f_high"])
        out.update(swing=result["swing"],
                   raw_low_hz=raw[0], raw_high_hz=raw[1], raw_width_ppm=ppm(raw[1] / raw[0]),
                   low_hz=widened[0], high_hz=widened[1], node_low=result["node_low"],
                   node_high=result["node_high"])
    elif result["status"] == "starts_met":
        # Preserve the two measurements and any independent release. Neither
        # start supplies an edge for an interval or a code comparison.
        out.update(swing=result["swing"], start_readings=[
            dict(x=r["x"], node=r["late"], hz=WINDOW / r["period"]) for r in bisection])
    if release:
        end = tail(release, vdd)
        first = late_window(release, late_us) if late_us is not None else None
        residual = residual_hz(release["windows"], vdd, max_hz_per_v) if end["settled"] else None
        out["release"] = dict(
            length_us=release["windows"][-1]["start_us"] + LAST_START_US,
            bisection_window_us=late_us, hz_at_bisection_window=first["hz"] if first else None,
            early_reading_above_raw_ppm=ppm(first["hz"] / raw[1]) if raw else None,
            # hz is the mean of the five end windows.
            hz=end["hz"], tail_spread_ppm=end["spread_ppm"], node=end["node"],
            node_moved_uv=end["node_moved_uv"], node_range_uv=end["node_range_uv"],
            node_slip_bound_uv=end["node_slip_bound_uv"],
            node_unseen_start_uv=end["node_unseen_start_uv"],
            node_drift_uv=end["node_drift_uv"],
            node_drift_uncertainty_uv=end["node_drift_uncertainty_uv"],
            settled=end["settled"], swing=swings(release, vdd),
            # Where the equilibrium can be: the end readings and the change still to come.
            max_hz_per_v=max_hz_per_v, residual_hz=residual,
            equilibrium_hz=None if residual is None else [end["low_hz"] - residual, end["high_hz"] + residual],
            outside_raw_ppm=None, worst_end_window_outside_raw_ppm=None, outside_widened_ppm=None,
            consistent=None)
        if raw is not None:
            outside = outside_ppm(end["hz"], widened)
            # From the release the node approaches from above, so a run that is not
            # shown to have settled only has to stay at or above the lower edge.
            out["release"].update(
                outside_raw_ppm=outside_ppm(end["hz"], raw),
                worst_end_window_outside_raw_ppm=worst_outside_ppm(release["windows"][-TAIL_WINDOWS:], raw),
                outside_widened_ppm=outside,
                consistent=outside == 0 if end["settled"] else end["hz"] >= widened[0])
    if holds and raw is not None:
        below, above = holds
        b, a = tail(below, vdd), tail(above, vdd)
        rise, rise_error = node_change(late_window(below, late_us), below["windows"][-1], vdd)
        fall, fall_error = node_change(late_window(above, late_us), above["windows"][-1], vdd)
        # The copy of each edge run must reproduce the bisection's own window.
        repeat = max(abs(repeat_ppm(run, edge, late_us)) for run, edge in zip(holds, edge_runs(bisection)))
        held_below, held_above = held_windows(below, late_us), held_windows(above, late_us)
        crossings = [(ppm(lo["hz"] / hi["hz"]), lo["start_us"]) for lo, hi in zip(held_below, held_above)]
        out["hold"] = hold = dict(
            length_us=below["windows"][-1]["start_us"] + LAST_START_US,
            below_x=below["x"], above_x=above["x"], below_hz=b["hz"], above_hz=a["hz"],
            below_low_hz=b["low_hz"], above_high_hz=a["high_hz"],
            # A run that closes from below reads at most the equilibrium frequency
            # in every window, and one from above at least that. These two are
            # the least and the most it can then be. No frequency fits all
            # the windows if the least exceeds the most.
            common_low_hz=max(hz_range(w)[0] for w in held_below),
            common_high_hz=min(hz_range(w)[1] for w in held_above),
            # The same for the plate: no equilibrium voltage is above every
            # reading from below and below every one from above if the plates
            # passed each other.
            common_low_node=max(w["node"] - node_error(w, vdd) for w in held_below),
            common_high_node=min(w["node"] + node_error(w, vdd) for w in held_above),
            below_spread_ppm=b["spread_ppm"], above_spread_ppm=a["spread_ppm"],
            below_node=b["node"], above_node=a["node"],
            below_node_rise_uv=rise * 1e6, below_node_error_uv=rise_error * 1e6,
            above_node_fall_uv=-fall * 1e6, above_node_error_uv=fall_error * 1e6,
            below_reversal=reversal(below, late_us, vdd), above_reversal=reversal(above, late_us, vdd),
            repeat_of_edge_window_ppm=repeat,
            # Under the one-slow-state model the two runs close on the steady
            # state from either side and never cross. These three compare the
            # means of the five end windows, against both ends of the interval.
            crossed_ppm=max(0.0, ppm(b["hz"] / a["hz"])),
            below_outside_raw_ppm=outside_ppm(b["hz"], raw),
            above_outside_raw_ppm=outside_ppm(a["hz"], raw),
            # The same for the worst single window from the bisection's own on.
            # The means hide these.
            windows=dict(
                from_us=late_us, crossed_ppm=max(0.0, max(crossings)[0]),
                crossed_at_us=max(crossings)[1] if max(crossings)[0] > 0 else None,
                below_outside_raw_ppm=worst_outside_ppm(held_below, raw),
                above_outside_raw_ppm=worst_outside_ppm(held_above, raw),
                below_outside_widened_ppm=worst_outside_ppm(held_below, widened),
                above_outside_widened_ppm=worst_outside_ppm(held_above, widened)),
            swing=swings(below, vdd) and swings(above, vdd))
        # A run from the upper edge whose node rises between any two windows was
        # below the equilibrium: the steady state is then at least as high as
        # that run, and unbounded above. Likewise for a run from the lower edge
        # that falls. A move the averages could have made up shows neither (None).
        reversals = hold["below_reversal"], hold["above_reversal"]
        unresolved = 0 in (steady.direction(rise, rise_error), steady.direction(fall, fall_error))
        hold["edges_bracket"] = False if any(r["node"] for r in reversals) else None if unresolved else True
        # Consistent: both edges moved towards each other, neither frequency
        # turned back, every window of both runs stayed inside the widened
        # interval, at either end of it, and one equilibrium fits them all, in
        # frequency and in plate voltage.
        inside = (hold["windows"]["below_outside_widened_ppm"] == 0
                  and hold["windows"]["above_outside_widened_ppm"] == 0)
        common = (hold["common_low_hz"] <= hold["common_high_hz"]
                  and hold["common_low_node"] - hold["common_high_node"] <= steady.DRIFT_FLOOR)
        turned = any(r["hz"] for r in reversals)
        hold["consistent"] = hold["edges_bracket"] if inside and common and not turned else False
    return out


def estimated_interval(point, low, high):
    return (point[low], point[high]) if point["swing"] else None


def released_interval(point):
    """Where the equilibrium can be after a settled release, if what is left is bounded."""
    release = point.get("release")
    if (not release or not release["settled"] or not release["swing"]
            or release.get("max_hz_per_v") is None):
        return None
    return release["equilibrium_hz"]


def held_interval(point):
    """Span of the held ends including crossing uncertainty, if they bracket."""
    hold = point.get("hold")
    if (not hold or not hold["consistent"] or hold["crossed_ppm"] or not hold["swing"]
            or "below_low_hz" not in hold or "above_high_hz" not in hold):
        return None
    return hold["below_low_hz"], hold["above_high_hz"]


def ordering(points, pairs):
    """Whether each independent measurement keeps the nearest-code order of the estimate.

    Only runs that swing through 10 and 90 % of the supply name a code, as in
    held_code.assess. Their frequencies stay in the comparison of each point.
    """
    table = []
    for corner, low_code, high_code in pairs:
        ids = [name_of(corner, code, 1.2, 25) for code in (low_code, high_code)]
        if not all(i in points and "raw_low_hz" in points[i] for i in ids):
            continue
        entry = dict(corner=corner, codes=[low_code, high_code])
        for label, pick in (("estimate_raw", lambda p: estimated_interval(p, "raw_low_hz", "raw_high_hz")),
                            ("estimate_widened", lambda p: estimated_interval(p, "low_hz", "high_hz")),
                            ("release", released_interval), ("hold", held_interval)):
            intervals = [pick(points[i]) for i in ids]
            if None in intervals:
                entry[label] = None
                continue
            candidates = h.nearest_candidates(dict(zip((low_code, high_code), intervals)))
            entry[label] = dict(
                distance_khz={str(code): [round(d / 1e3, 4) for d in h.target_distance(interval)]
                              for code, interval in zip((low_code, high_code), intervals)},
                nearest=candidates)
        table.append(entry)
    return table


def collect(work, core_sha256=None):
    """Every unit the request names: its measurements, or why it has none.

    The decks must hold the core with this hash, by default the committed one.
    """
    core_sha256 = core_sha256 or h.collector.sha(h.BASE_CORE.read_bytes())
    reported = h.reported_decks(work)
    request = json.loads((work / "request.json").read_text())
    plan = load_plan(work / PLAN)
    if [entry["id"] for entry in request["decks"]] != [name for name, _ in entries("", plan, names_only=True)]:
        raise ValueError("the request does not hold the units of its plan")
    lengths = {name_of(c, n, v, t): (rel, hold) for c, n, v, t, rel, hold in plan["points"]}
    found = dict(bisections={}, releases={}, holds={}, rows=[], not_run=[], failed={},
                 agreements={}, rounding={}, late_us={})
    for entry in request["decks"]:
        unit = entry["id"]
        kind, name = "", unit
        for prefix in ("rel-", "hold-"):
            if unit.startswith(prefix):
                kind, name = prefix[:-1], unit[len(prefix):]
        root = work / "out" / unit
        if not (root / "unit.json").exists():
            found["not_run"].append(unit)
            continue
        made = release_bench if kind == "rel" else h.deck
        _, _, vdd, _ = h.parse_id(name)
        try:
            deck = (work / entry["deck"]).read_bytes()
            digest = h.collector.sha(deck)
            h.check_campaign(unit, deck, made(h.CORE_MARK, *h.parse_id(name)), core_sha256, reported)
            appended = (release_block(vdd, lengths[name][0]) if kind == "rel" else
                        hold_block(vdd, lengths[name][1]) if kind else "")
            streams = h.unit_streams(root, unit, digest, appended)
        except (OSError, ValueError, KeyError) as error:
            # The reason must not depend on where the archive was unpacked.
            found["failed"][unit] = str(error).replace(str(work), ".")[:200]
            continue
        log = streams[0].decode(errors="replace")
        hashes = dict(deck_sha256=digest, stdout_sha256=h.collector.sha(streams[0]),
                      stderr_sha256=h.collector.sha(streams[1]))
        # A unit's data are kept only once all of it has been read and checked.
        try:
            if kind == "rel":
                run, = long_runs(log, window_starts(lengths[name][0]))
                if run["side"] != "release":
                    raise ValueError("expected a run from the release")
                found["releases"][name] = dict(run, unit=unit)
                continue
            text, long = deck.decode(), []
            row = dict(h.make_row(name, log, text), unit=unit, **hashes)
            runs = json.loads(row["evidence"])
            problems = steady.replay_problems(runs, text)
            if problems:
                # Keep the diagnostic, never the interval or its held runs.
                found["agreements"][unit] = problems
                raise ValueError("; ".join(problems))
            late_us = steady.window_starts(text)[1]
            if kind == "hold":
                row["bisection_deck_sha256"] = h.collector.sha(
                    bisection_part(text, vdd, lengths[name][1]).encode())
                long = long_runs(log, window_starts(lengths[name][1]))
                check_hold(runs, long, late_us)
            rounding = print_rounding_ppm(runs)
        except ValueError as error:
            found["failed"][unit] = str(error)
            continue
        if long:
            found["holds"][name] = [dict(run, unit=unit) for run in long]
        found["late_us"][unit] = late_us
        found["agreements"][unit], found["rounding"][unit] = problems, rounding
        found["rows"].append(row)
        found["bisections"].setdefault(name, []).append(row)
    return request, plan, found


def returned_runs(releases, holds):
    """Every long run that came back, by point. Either kind may be missing."""
    for name in sorted(set(releases) | set(holds)):
        if name in releases:
            yield releases[name]
        yield from holds.get(name, [])


def report(work, out, core_sha256=None):
    request, plan, found = collect(work, core_sha256)
    rows, bisections, releases, holds = (found[k] for k in ("rows", "bisections", "releases", "holds"))
    agreements, rounding = found["agreements"], found["rounding"]
    # Decks of two revisions read at different times, so each point keeps its
    # own. A hold unit precedes a plain unit of its point in every request.
    late_us = {name: found["late_us"][copies[0]["unit"]] for name, copies in bisections.items()}
    # Releases may precede their bisections in the request. Check each one
    # against that reading time before writing any of its data.
    for name, run in list(releases.items()):
        try:
            if name in late_us:
                late_window(run, late_us[name])
        except ValueError as error:
            found["failed"][run["unit"]] = str(error)
            del releases[name]

    out.mkdir(parents=True, exist_ok=True)
    fields = ("unit", "id", "deck_sha256", "bisection_deck_sha256", "stdout_sha256",
              "stderr_sha256", *h.FIELDS)
    with (out / "bisections.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n", restval="")
        writer.writeheader()
        # Every run of every bisection is in the archive's transcripts.
        writer.writerows(dict(row, evidence="") for row in rows)
    with (out / "long-runs.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("unit", "side", "x0", "window_start_us", "first_rise_s", "last_rise_s",
                         "hz_20_cycles", "node_avg_16_cycles_v"))
        for run in returned_runs(releases, holds):
            for w in run["windows"]:
                writer.writerow((run["unit"], run["side"], repr(run["x"]), f"{w['start_us']:g}",
                                 repr(w["first_rise"]), repr(w["last_rise"]), repr(w["hz"]), repr(w["node"])))
    with (out / "last-window-cycles.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("unit", "side", "cycle", "rise_s", "next_rise_s", "min_v", "max_v",
                         "min_at_s", "max_at_s", "swing"))
        for run in returned_runs(releases, holds):
            _, _, vdd, _ = h.parse_id(run["unit"].split("-", 1)[1])
            for i in range(WINDOW):
                writer.writerow((run["unit"], run["side"], i, repr(run["rises"][i]),
                                 repr(run["rises"][i + 1]), repr(run["lows"][i]), repr(run["highs"][i]),
                                 repr(run["low_times"][i]), repr(run["high_times"][i]),
                                 steady.cycle_swings(run, i, vdd)))

    points, repeats = {}, []
    for name in sorted(set(bisections) | set(releases)):
        _, _, vdd, _ = h.parse_id(name)
        copies = bisections.get(name, [])
        # A hold unit and a plain unit of one point run the same bisection text.
        if len(copies) > 1:
            evidence = {c["evidence"] for c in copies}
            repeats.append(dict(id=name, units=[c["unit"] for c in copies],
                                identical_runs=len(evidence) == 1))
        runs = json.loads(copies[0]["evidence"]) if copies else None
        points[name] = compare(name, vdd, runs, releases.get(name), holds.get(name),
                               [p for c in copies for p in agreements[c["unit"]]], late_us.get(name))
    released = [p for p in points.values() if "release" in p]
    settled = [p for p in released if p["release"]["settled"]]
    compared = [p["release"] for p in settled if "raw_low_hz" in p]
    held = [p for p in points.values() if "hold" in p]
    times = set(late_us.values())
    summary = dict(
        units=dict(requested=len(request["decks"]),
                   measured=len(rows) + len(releases), not_run=sorted(found["not_run"]),
                   failed=dict(sorted(found["failed"].items()))),
        allowance_ppm=steady.MARGIN * 1e6,
        # null if the points differ; each point has its own.
        bisection_reads_from_us=times.pop() if len(times) == 1 else None,
        settled_rule=dict(node_rate_uv_per_us=FLOOR_RATE * 1e6, tail_windows=TAIL_WINDOWS,
                          tail_spacing_us=TAIL_SPACING_US, confidence=0.95,
                          max_edge_excursion="VDD", require_bounded_net_move=True,
                          max_sample_step_s=steady.SAMPLE_STEP_S),
        release=dict(
            run=len(released), with_interval=sum("raw_low_hz" in p for p in released), settled=len(settled),
            settled_with_interval=len(compared),
            inconclusive=sorted(p["id"] for p in released if p["release"]["settled"] is None),
            worst_outside_raw_ppm=max((abs(r["outside_raw_ppm"]) for r in compared), default=None),
            worst_end_window_outside_raw_ppm=max(
                (abs(r["worst_end_window_outside_raw_ppm"]) for r in compared), default=None),
            worst_outside_widened_ppm=max((abs(r["outside_widened_ppm"]) for r in compared), default=None),
            worst_tail_spread_ppm=max((p["release"]["tail_spread_ppm"] for p in settled), default=None),
            worst_node_range_uv=max((p["release"]["node_range_uv"] for p in settled), default=None),
            inconsistent=sorted(p["id"] for p in released if p["release"]["consistent"] is False)),
        hold=dict(
            run=len(held),
            worst_crossed_ppm=max((p["hold"]["crossed_ppm"] for p in held), default=None),
            worst_outside_raw_ppm=max((abs(p["hold"][f"{side}_outside_raw_ppm"])
                                       for p in held for side in ("below", "above")), default=None),
            worst_window_crossed_ppm=max((p["hold"]["windows"]["crossed_ppm"] for p in held), default=None),
            worst_window_outside_raw_ppm=max((abs(p["hold"]["windows"][f"{side}_outside_raw_ppm"])
                                              for p in held for side in ("below", "above")), default=None),
            edges_do_not_bracket=sorted(p["id"] for p in held if p["hold"]["edges_bracket"] is False),
            direction_unresolved=sorted(p["id"] for p in held if p["hold"]["edges_bracket"] is None),
            worst_repeat_of_edge_window_ppm=max((p["hold"]["repeat_of_edge_window_ppm"] for p in held),
                                                default=None),
            inconsistent=sorted(p["id"] for p in held if p["hold"]["consistent"] is False)),
        deck_agreement=dict(units_checked=len(agreements),
                            disagreeing={unit: p for unit, p in sorted(agreements.items()) if p},
                            worst_print_rounding_ppm=max(rounding.values(), default=None)),
        repeated_bisections=repeats,
        ordering=ordering(points, plan["pairs"]),
        points=points,
    )
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: summary[k] for k in ("units", "release", "hold", "deck_agreement")}, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("decks")
    d.add_argument("plan", type=Path)
    d.add_argument("work", type=Path)
    d.add_argument("--core", type=Path, default=h.BASE_CORE)
    r = sub.add_parser("report")
    r.add_argument("work", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("--core", type=Path, default=h.BASE_CORE)
    args = parser.parse_args()
    if args.command == "decks":
        h.write_request(args.work, entries(args.core.read_text(), load_plan(args.plan)))
        (args.work / PLAN).write_bytes(args.plan.read_bytes())
    else:
        report(args.work, args.out, h.collector.sha(args.core.read_bytes()))
