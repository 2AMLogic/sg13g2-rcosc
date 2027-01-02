"""Bound the steady-state frequency by bracketing the slow floating node.

Each switched-off trim unit leaves its bottom plate floating. Leakage moves that
node (`boff` in the reduced bank) to its equilibrium over tens of microseconds to
milliseconds, and the frequency moves with it. Instead of waiting, the deck tries
two initial voltages and bisects if they show opposite drift:

* a run whose node average falls started above equilibrium, one whose node average
  rises started below it;
* frequency increases with the node voltage, so the rising run reads at or below
  the steady-state frequency and the falling run at or above it.

The bisection estimates the interval without waiting for equilibrium and
widens it by MARGIN. It assumes the floating node is the only slow state.
When drift is below DRIFT_FLOOR, the interval remains unchanged and the
search continues on both sides of that initial voltage.

The deck compares two AVG readings, whose error can exceed that floor (see
edge_slip). The collector replays the deck's decisions, then uses only the runs
whose drift also exceeds that error. A wrong decision in the deck therefore
costs width, never the side of an edge.

The allowance is provisional pending independent validation at limiting points.
See the records for the independent transients run so far.
"""

import math
import re
from itertools import combinations, product
from typing import NamedTuple

WINDOW = 20
TOLERANCE = 1e-4  # relative width of the frequency interval
DRIFT_FLOOR = 2e-5  # V between the two averaging windows, 2.5 us apart
# Initial node voltages to test for a bracket before any bisection.
X_LOW, X_HIGH = -0.90, -0.10
MAX_RUNS = 15
# Numerical allowance added to both ends of the interval. A rising long transient
# read 27 ppm above the raw upper edge (record 20261231-210000-52577ec).
MARGIN = 1e-4
MIN_GAP = 2e-3  # V; stop once neither side of the unresolved zone is wider
# The node average still carries a faster start-up transient in a window from
# 1 us: it read 46 to 175 uV high there, which at -40 C put the whole bracket
# below the equilibrium (record 20270101-123000-qualify). Both windows start
# after it.
EARLY_US, LATE_US = 3.5, 6
# The slowest nominal endpoint in the same-bank screen was 9.20 MHz.
# Allow for all 21 rises regardless of phase down to 6 MHz in the late window.
STOP_US = 9.5
AVERAGED_CYCLES = 16
LEVELS = tuple(f"{level}{i}" for i in range(WINDOW) for level in ("lo", "hi"))
VALUES = ("early", "late", "period", *LEVELS)
# Vectors printed with seven significant digits can differ from the original
# measurements by half a unit in the last place, at most 0.5 ppm.
PRINT_TOLERANCE = 5.1e-7
# ngspice's AVG takes whole samples: from the last one before its start to the first
# one after its end. It prints that end, but the start as asked. The decks' largest
# time step bounds the part of the start that stays unseen.
SAMPLE_STEP_S = 1e-10
STEP = f"{SAMPLE_STEP_S * 1e9:g}n"
EDGE_SLIP_S = 1e-9  # largest slip a window may have and still be the one asked for
# A window opens at the first rise after its start, so within one cycle of it, and
# its average spans 16 cycles. Slack for a cycle that differs from the mean of the
# late window; the 1,959 archived runs need none for the start and 0.08 for the span.
TIMING_SLACK = 0.25


# The rule that ends the bisection after its two outer starts. Decks before record
# 20270101-123000-qualify gave up after a first run that did not rise.
STOP_RULE = "if (k = 1) and ((flo = 0) or (fhi = 0))"
LEGACY_STOP = "if ((k = 0) and (flo = 0)) or ((k = 1) and (fhi = 0))"


class Revision(NamedTuple):
    """Everything in which the control blocks run so far differ, apart from the supply."""
    early_us: float = EARLY_US
    late_us: float = LATE_US
    stop_us: float = STOP_US
    x_low: float = X_LOW
    max_runs: int = MAX_RUNS
    stop_rule: str = STOP_RULE


PRESENT = Revision()
# Every version whose units the collectors accept, newest first. Each reproduces
# its archived decks byte for byte. Spell out the values of a version that is
# replaced, because the defaults follow the constants above.
REVISIONS = (
    PRESENT,
    Revision(1, 3.5, 7, -0.9, 15, STOP_RULE),
    Revision(1, 3.5, 7, -0.9, 15, LEGACY_STOP),
    Revision(1, 3.5, 5, -0.9, 15, LEGACY_STOP),
    Revision(1, 3.5, 5, -0.6, 14, LEGACY_STOP),
)


def control(vdd, revision=PRESENT):
    """Nutmeg for the bisection. The deck defines .param x0 and uses it in .ic."""
    early_us, late_us, stop_us, x_low, max_runs, stop_rule = revision
    half = f"{vdd / 2:g}"
    last = AVERAGED_CYCLES + 1
    averages = "\n".join(
        f"""    meas tran {name}a WHEN v(out)={half} RISE=1 TD={start}u
    meas tran {name}b WHEN v(out)={half} RISE={last} TD={start}u
    meas tran {name} AVG v(boff) FROM=$&{name}a TO=$&{name}b"""
        for name, start in (("early", early_us), ("late", late_us))
    )
    cycles = [f"    meas tran r{i} WHEN v(out)={half} RISE={i+1} TD={late_us}u" for i in range(WINDOW + 1)]
    cycles += [
        f"    meas tran {name}{i} {op} v(out) FROM=$&r{i} TO=$&r{i+1}"
        for i in range(WINDOW) for name, op in (("lo", "MIN"), ("hi", "MAX"))
    ]
    cycle_cards = "\n".join(cycles)
    prints = "\n".join(f"    print {name}" for name in VALUES)
    return f"""set numdgt=15
set measureprec=15
let xlo = {x_low:g}
let xhi = {X_HIGH:g}
let flo = 0
let fhi = 0
let k = 0
let stop = 0
let dead = 0
let dlo = 0
let dhi = 0
while (k < {max_runs}) and (stop = 0)
  let x = (xlo + xhi) / 2
  if dead = 1
    if (dlo - xlo) > (xhi - dhi)
      let x = (xlo + dlo) / 2
    else
      let x = (dhi + xhi) / 2
    end
  end
  if k = 0
    let x = xlo
  end
  if k = 1
    let x = xhi
  end
  alterparam x0 = $&x
  reset
  tran {STEP} {stop_us}u 0 {STEP}
  let last = length(time)-1
  let prev = last-1
  let tprev = time[0,$&prev]
  let above = v(out) >= {half}
  let rising = above[1,$&last] gt above[0,$&prev]
  let count = floor(0.5 + mean(rising and (tprev ge {late_us}u)) * last)
  echo STEADY_RUN $&const.k $&const.x $&count
  if count ge {WINDOW + 1}
{averages}
    meas tran period TRIG v(out) VAL={half} RISE=1 TD={late_us}u TARG v(out) VAL={half} RISE={WINDOW+1} TD={late_us}u
{cycle_cards}
{prints}
    let const.drift = late - early
    let const.f = {WINDOW} / period
    if const.drift > {DRIFT_FLOOR:g}
      let const.xlo = const.x
      let const.flo = const.f
    end
    if const.drift < -{DRIFT_FLOOR:g}
      let const.xhi = const.x
      let const.fhi = const.f
    end
    if (const.drift <= {DRIFT_FLOOR:g}) and (const.drift >= -{DRIFT_FLOOR:g})
      if const.dead = 0
        let const.dlo = const.x
        let const.dhi = const.x
      end
      if const.x < const.dlo
        let const.dlo = const.x
      end
      if const.x > const.dhi
        let const.dhi = const.x
      end
      let const.dead = 1
    end
  else
    let const.stop = 1
  end
  destroy $curplot
  setplot const
  {stop_rule}
    let stop = 1
  end
  if (flo > 0) and (fhi > 0)
    if (fhi / flo - 1) <= {TOLERANCE:g}
      let stop = 1
    end
  end
  if dead = 1
    if ((dlo - xlo) <= {MIN_GAP:g}) and ((xhi - dhi) <= {MIN_GAP:g})
      let stop = 1
    end
  end
  let k = k + 1
end
echo STEADY_DONE
"""


def check_step(deck):
    """Refuse a deck unless all its transients have SAMPLE_STEP_S as their largest step.

    Every bound on a crossing or an average assumes that step. A matching hash
    shows which deck ran, not that the bounds hold for it.
    """
    cards = re.findall(r"^(?![ \t]*(?:\*|meas))(.*\btran\b.*)$", deck, re.MULTILINE | re.IGNORECASE)
    for card in cards:
        if not re.fullmatch(rf"tran {re.escape(STEP)} \S+ 0 {re.escape(STEP)}", card.strip()):
            raise ValueError(f"the error bounds need a largest step of {STEP}, not {card.strip()!r}")
    if not cards:
        raise ValueError("the deck has no transient")


def window_starts(deck):
    """Where this deck starts its early and its late window (us)."""
    starts = []
    for name in ("early", "late"):
        found = set(re.findall(rf"^\s*meas tran {name}a WHEN \S+ RISE=1 TD=(\S+)u$", deck, re.MULTILINE))
        if len(found) != 1:
            raise ValueError(f"expected one {name} window in the bisection deck")
        starts.append(float(found.pop()))
    return tuple(starts)


def on_time(start_us, first, last, cycle):
    """Whether a 16-cycle average from `first` to `last` (s) was taken where it was asked for.

    `meas` waits for the first rise after the start however long that takes. If the
    oscillation begins late, or pauses, windows with different starts can read the
    same cycles, and the node then appears not to move between them.
    """
    return (cycle > 0 and 0 <= first - start_us * 1e-6 <= (1 + TIMING_SLACK) * cycle
            and abs((last - first) / cycle - AVERAGED_CYCLES) <= TIMING_SLACK)


def edge_slip(text, name, first, end, *, printed=None):
    """Printed excess duration of an average as a fraction of its averaging time.

    Both edges have the same phase. With edge voltage e above the true mean,
    the bias in the average is e times the excess duration divided by the
    duration averaged. Up to SAMPLE_STEP_S more at the start is not printed.
    """
    hits = re.findall(rf"^{name}[ \t]*=[ \t]*(\S+)[ \t]+from=[ \t]*(\S+)[ \t]+to=[ \t]*(\S+)[ \t]*$",
                      text, re.MULTILINE)
    if len(hits) != 1:
        raise ValueError(f"expected the edges of exactly one measured average {name}")
    measured, *used = map(float, hits[0])
    if not math.isfinite(measured):
        raise ValueError(f"expected a finite measured {name}")
    if printed is not None and not math.isclose(printed, measured, rel_tol=PRINT_TOLERANCE):
        raise ValueError(f"printed {name} disagrees with its measurement")
    slips = [value - asked for value, asked in zip(used, (first, end))]
    if not first < end or not used[0] < used[1] or not all(abs(slip) <= EDGE_SLIP_S for slip in slips):
        raise ValueError(f"average {name} was taken over another window")
    return (slips[1] - slips[0]) / (used[1] - used[0])


def unseen_start(slip, duration, step):
    """Largest increase in slip when AVG starts up to one step early.

    For crossing interval T and printed duration D, slip is 1 - T/D.
    Extending D by a step changes both the excess and the denominator.
    """
    printed_duration = duration / (1 - slip)
    return (1 - slip) * step / (printed_duration + step)


def slip_between(slips, durations, steps=(SAMPLE_STEP_S, SAMPLE_STEP_S)):
    """Largest difference in slip between two averages, unseen starts included.

    Multiplied by the largest edge voltage it bounds the error of their
    difference. The plate is driven through its trim capacitor from a node
    inside the supply, so that voltage is at most VDD.
    """
    # Each unprinted start extends its average by between zero and one step.
    # With a common edge offset the two extensions enter with opposite signs.
    return abs(slips[1] - slips[0]) + max(map(unseen_start, slips, durations, steps))


def direction(change, error):
    """1 or -1 if the node average rose or fell by more than numerical error, else 0."""
    if abs(change) <= DRIFT_FLOOR + error:
        return 0
    return 1 if change > 0 else -1


def drift_direction(run, vdd):
    # Rows retained before the slip was read cannot establish a direction.
    return direction(run["late"] - run["early"], vdd * run.get("slip", math.inf))


def read_cycles(text, prefix, first, end, last, side):
    """Read the full-precision crossings and timed extrema of a 20-cycle window.

    ngspice rounds the limits passed to MIN and MAX through $&. Even a low
    measured just before a rise belongs to the preceding cycle. Keep the
    reported values and times so the swing check can use the exact crossings.
    """
    rises, extrema = {}, {}
    for index, value in re.findall(rf"^{prefix}r(\d+)\s*=\s*(\S+)$", text, re.MULTILINE):
        i, rise = int(index), float(value)
        if i in rises or not math.isfinite(rise):
            raise ValueError(f"expected one finite {prefix}r{i}")
        rises[i] = rise
    if sorted(rises) != list(range(WINDOW + 1)):
        raise ValueError(f"incomplete crossings of the {side} run")
    rises = [rises[i] for i in range(WINDOW + 1)]
    if (rises != sorted(set(rises)) or rises[0] != first or rises[AVERAGED_CYCLES] != end
            or rises[WINDOW] != last):
        raise ValueError(f"last-window crossings of the {side} run are not those of its frequency")

    pattern = rf"^{prefix}((?:lo|hi)\d+)\s*=\s*(\S+)\s+at=\s*(\S+)$"
    for name, value, at in re.findall(pattern, text, re.MULTILINE):
        value, at = float(value), float(at)
        if name in extrema or not math.isfinite(value) or not math.isfinite(at):
            raise ValueError(f"expected one finite timed {prefix}{name}")
        extrema[name] = (value, at)
    if set(extrema) != set(LEVELS):
        raise ValueError(f"incomplete timed extrema of the {side} run")
    cycles = dict(rises=rises)
    for key, level in (("low", "lo"), ("high", "hi")):
        values, times = zip(*(extrema[f"{level}{i}"] for i in range(WINDOW)))
        cycles[key + "s"], cycles[key + "_times"] = list(values), list(times)
    return cycles


def printed_values(text):
    """The deck's seven-digit vectors, distinct from the timed meas output."""
    printed = {}
    for name, value in re.findall(r"^(\w+)[ \t]*=[ \t]*(\S+)[ \t]*$", text, re.MULTILINE):
        if name not in VALUES:
            continue
        value = float(value)
        if name in printed or not math.isfinite(value):
            raise ValueError(f"expected one finite {name}")
        printed[name] = value
    for name in VALUES:
        if name not in printed:
            raise ValueError(f"expected one finite {name}")
    return printed


def read_runs(log, starts=(EARLY_US, LATE_US)):
    """Parse every attempted run, including windows with too few rises.

    `starts` are the windows of the deck that ran (window_starts). A run with a
    window taken at another time is marked `mistimed` and has no usable drift.
    """
    body, done, _ = log.partition("STEADY_DONE")
    if not done:
        raise ValueError("unfinished bisection")
    runs = []
    for block in re.split(r"^STEADY_RUN ", body, flags=re.MULTILINE)[1:]:
        header, text = block.split("\n", 1)
        k, x, count = header.split()
        if int(k) != len(runs):
            raise ValueError("out-of-sequence bisection run")
        run = dict(x=float(x), count=int(count))
        # A start that is not a number would pass every comparison of the replay.
        if not math.isfinite(run["x"]):
            raise ValueError(f"bisection run {k} has no finite start voltage")
        if run["count"] >= WINDOW + 1:
            printed = printed_values(text)
            run.update({name: printed[name] for name in ("early", "late", "period")})
            edges = []
            for name in ("earlya", "earlyb", "latea", "lateb"):
                hits = re.findall(rf"^{name}\s*=\s*(\S+)\s*$", text, re.MULTILINE)
                if len(hits) != 1 or not math.isfinite(float(hits[0])):
                    raise ValueError(f"expected one finite {name}")
                edges.append(float(hits[0]))
            if not all(on_time(start, *edges[2 * i:2 * i + 2], run["period"] / WINDOW)
                       for i, start in enumerate(starts)):
                run["mistimed"] = True
            # Replay needs the seven-digit vectors, but only after checking
            # both against the measurements whose times determine the error.
            slips = [edge_slip(text, name, *edges[i:i + 2], printed=printed[name])
                     for name, i in (("early", 0), ("late", 2))]
            run["slip"] = slip_between(slips, [edges[1] - edges[0], edges[3] - edges[2]])
            period = re.findall(r"^period\s+=\s+(\S+)\s+targ=\s*(\S+)\s+trig=\s*(\S+)$", text, re.MULTILINE)
            if len(period) != 1:
                raise ValueError("expected one measured period")
            measured, last, first = map(float, period[0])
            if (not measured > 0 or first != edges[2] or not math.isclose(last - first, measured)
                    or not math.isclose(measured, run["period"], rel_tol=PRINT_TOLERANCE)):
                raise ValueError("period does not match its crossings")
            run["measured_period"] = measured  # size the rounding without re-parsing the transcript
            cycles = read_cycles(text, "", first, edges[3], last, "bisection")
            # The printed vectors have only seven digits. Check the copies,
            # then retain the full-precision values beside their times.
            for i in range(WINDOW):
                for key, level in (("lows", "lo"), ("highs", "hi")):
                    if not math.isclose(printed[f"{level}{i}"], cycles[key][i], rel_tol=PRINT_TOLERANCE):
                        raise ValueError(f"printed {level}{i} disagrees with its measurement")
            run.update(cycles)
        runs.append(run)
    if not runs:
        raise ValueError("no bisection runs")
    return runs


def cycle_swings(run, i, vdd):
    first, last = run["rises"][i:i + 2]
    return (first < run["low_times"][i] < last and first < run["high_times"][i] < last
            and run["lows"][i] <= 0.1 * vdd and run["highs"][i] >= 0.9 * vdd)


def swings(runs, vdd):
    # Older retained rows lack timestamps and cannot establish in-cycle swing.
    return all(len(run.get("rises", ())) == WINDOW + 1
               and all(len(run.get(key, ())) == WINDOW for key in ("lows", "highs", "low_times", "high_times"))
               and all(cycle_swings(run, i, vdd) for i in range(WINDOW))
               for run in runs)


def bound(runs, vdd):
    """Recompute the interval from the printed values and check its assumptions.

    Returns status, the interval (Hz) when both sides were reached, and whether
    every cycle of the two bounding runs crossed 10 % and 90 % of the supply.
    A run whose averaging error could reverse its drift bounds neither side. The
    interval is then that of the last runs on each side that are not in doubt.
    """
    rising, falling = [], []
    for run in runs:
        if run["count"] == 0:
            return dict(status="no_oscillation")
        if run["count"] < WINDOW + 1:
            return dict(status="insufficient_cycles")
        if not run["period"] > 0:
            raise ValueError("invalid period")
        if run.get("mistimed"):
            return dict(status="mistimed_windows")
        side = drift_direction(run, vdd)
        if side:
            (rising if side > 0 else falling).append(run)
    if not rising or not falling:
        if not starts_met(runs):
            return dict(status="unbracketed")
        if runs[1]["period"] > runs[0]["period"] * (1 + TOLERANCE):
            raise ValueError("frequency order of the two starts is inverted")
        return dict(status="starts_met", swing=swings(runs, vdd))
    # Adjacent reversals can each fit the tolerance and still add up to a
    # contradiction. There are at most MAX_RUNS samples to compare.
    ordered = sorted(runs, key=lambda r: r["late"])
    for a, b in combinations(ordered, 2):
        if b["late"] - a["late"] > 1e-3 and b["period"] > a["period"] * (1 + TOLERANCE):
            raise ValueError("frequency is not monotone in the floating-node voltage")
    # All one-sided observations must admit a common equilibrium, even for
    # nodes within the 1 mV deadband of the monotonicity check. Node averages
    # closer than DRIFT_FLOOR are not ordered: hot, both sides reach the
    # equilibrium before the late window and then differ by microvolts either
    # way (record 20270101-123000-qualify).
    for below, above in product(rising, falling):
        if (below["late"] - above["late"] > DRIFT_FLOOR
                or above["period"] > below["period"] * (1 + TOLERANCE)):
            raise ValueError("bracket is inverted")
    low, high = rising[-1], falling[-1]
    f_low, f_high = sorted(WINDOW / run["period"] for run in (low, high))
    status = "converged" if f_high / f_low - 1 <= TOLERANCE else "too_wide"
    return dict(status=status, f_low=f_low * (1 - MARGIN), f_high=f_high * (1 + MARGIN),
                swing=swings((low, high), vdd), node_low=low["late"], node_high=high["late"],
                runs=len(runs))


def starts_met(runs):
    """Did the two outer starts end within the resolution of the plate average?

    Both can approach from the same side and still have a slow drift left.
    Agreement alone supplies neither a bracket nor a bound on that drift.
    """
    if len(runs) != 2 or (runs[0]["x"], runs[1]["x"]) != (X_LOW, X_HIGH):
        return False
    low, high = runs
    return (low["late"] - low["early"] >= -DRIFT_FLOOR
            and high["late"] - high["early"] <= DRIFT_FLOOR
            and abs(high["late"] - low["late"]) <= DRIFT_FLOOR)


def replay_bisection(runs, legacy=False, outer=(X_LOW, X_HIGH), limit=MAX_RUNS):
    """Repeat the deck's decisions on the collected runs.

    Mirrors the loop of control() statement for statement, on the values
    the collector read (read_runs), which are the deck's own vectors.
    Returns the start voltages the deck must use, one per run it must make, and
    whether its rules have stopped. While they have not, the last start is the
    one the next run must use.
    """
    (xlo, xhi), flo, fhi = outer, 0.0, 0.0
    dead, dlo, dhi = False, 0.0, 0.0
    starts = []
    for k in range(limit):
        x = (xlo + xhi) / 2
        if dead:
            lower, upper, excess = (xlo + dlo) / 2, (dhi + xhi) / 2, (dlo - xlo) - (xhi - dhi)
            x = lower if excess > 0 else upper
            # The last bit decides between equal gaps, and not always as it does here.
            if abs(excess) < 1e-9 and k < len(runs):
                x = min(lower, upper, key=lambda start: abs(start - runs[k]["x"]))
        if k < 2:
            x = (xlo, xhi)[k]
        starts.append(float(f"{x:g}"))  # `alterparam x0 = $&x` passes six digits
        if k >= len(runs):
            return starts, False
        run = runs[k]
        stop = run["count"] < WINDOW + 1
        if not stop:
            drift, f = run["late"] - run["early"], WINDOW / run["period"]
            if drift > DRIFT_FLOOR:
                xlo, flo = x, f
            elif drift < -DRIFT_FLOOR:
                xhi, fhi = x, f
            else:
                dlo, dhi = (x, x) if not dead else (min(dlo, x), max(dhi, x))
                dead = True
        if (k == 1 and (flo == 0 or fhi == 0)) or (legacy and k == 0 and flo == 0):
            stop = True
        if flo > 0 and fhi > 0 and fhi / flo - 1 <= TOLERANCE:
            stop = True
        if dead and dlo - xlo <= MIN_GAP and xhi - dhi <= MIN_GAP:
            stop = True
        if stop:
            break
    return starts, True


def replay_problems(runs, deck):
    """Check the starts and stop against the runs used for the frequency interval.

    The outer starts and the largest number of runs are the deck's own: the first
    pilot's decks began at -0.6 V and made at most 14.
    """
    rules = [re.findall(pattern, deck, re.MULTILINE) for pattern in
             (r"^let xlo = (\S+)$", r"^let xhi = (\S+)$", r"^while \(k < (\d+)\) and \(stop = 0\)$")]
    if [len(found) for found in rules] != [1, 1, 1]:
        raise ValueError("expected one pair of outer starts and one run limit in the bisection deck")
    low, high, limit = (float(found[0]) for found in rules)
    starts, stopped = replay_bisection(runs, LEGACY_STOP in deck, (low, high), int(limit))
    problems = []
    if not stopped:
        problems.append(f"the deck stopped after {len(runs)} runs; its rules continue at {starts[-1]:g} V")
    elif len(runs) != len(starts):
        problems.append(f"the deck made {len(runs)} runs; its rules stop after {len(starts)}")
    used = [run["x"] for run in runs[:len(starts)]]
    # A tie in the sixth digit may round either way; two starts are 5e-5 V apart or more.
    if not all(abs(a - b) <= 1.5e-6 for a, b in zip(used, starts)):
        problems.append(f"start voltages {used} differ from the replayed {starts}")
    return problems
