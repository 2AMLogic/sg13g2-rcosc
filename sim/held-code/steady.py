"""Bound the steady-state frequency by bracketing the slow floating node.

Each switched-off trim unit leaves its bottom plate floating. Leakage moves that
node (`boff` in the reduced bank) to its equilibrium over tens of microseconds to
milliseconds, and the frequency moves with it. Instead of waiting, the deck starts
the node on both sides of the equilibrium and bisects:

* a run whose node average falls started above equilibrium, one whose node average
  rises started below it;
* frequency increases with the node voltage, so the rising run reads at or below
  the steady-state frequency and the falling run at or above it.

The result is an interval that does not require any transient to reach
equilibrium; it is widened by MARGIN. A run whose
drift is below DRIFT_FLOOR has no direction and never narrows the interval; the
search continues on both sides of it. The bisection rests on the floating node being the only slow state.

At the last code no unit is off and there is no such node. The deck then runs
once and accepts it only if the periods of its two windows agree.
See records for the longer independent transients that check this.
"""

import math
import re

WINDOW = 20
TOLERANCE = 1e-4  # relative width of the frequency interval
DRIFT_FLOOR = 2e-5  # V between the two averaging windows, 2.5 us apart
# Initial node voltages that straddle the equilibrium before any bisection.
X_LOW, X_HIGH = -0.90, -0.10
MAX_RUNS = 15
# Numerical allowance added to both ends of the interval. A rising long transient
# read 27 ppm above the raw upper edge (record 20261231-210000-52577ec).
MARGIN = 1e-4
MIN_GAP = 2e-3  # V; stop once neither side of the unresolved zone is wider
STOP_US = 5
EARLY_US, LATE_US = 1, 3.5
AVERAGED_CYCLES = 16
LEVELS = tuple(f"{level}{i}" for i in range(WINDOW) for level in ("lo", "hi"))
VALUES = ("early", "late", "period", *LEVELS)
STATUSES = ("converged", "too_wide", "unbracketed", "no_oscillation")


def control(vdd, step="0.1n", floating=True):
    """Nutmeg for the bisection. A floating deck defines .param x0 and uses it in .ic."""
    half = f"{vdd / 2:g}"
    last = AVERAGED_CYCLES + 1
    node = "boff" if floating else "vdd"
    averages = "\n".join(
        f"""    meas tran {name}a WHEN v(out)={half} RISE=1 TD={start}u
    meas tran {name}b WHEN v(out)={half} RISE={last} TD={start}u
    meas tran {name} AVG v({node}) FROM=$&{name}a TO=$&{name}b"""
        for name, start in (("early", EARLY_US), ("late", LATE_US))
    )
    cycles = [f"    meas tran r{i} WHEN v(out)={half} RISE={i+1} TD={LATE_US}u" for i in range(WINDOW + 1)]
    cycles += [
        f"    meas tran {name}{i} {op} v(out) FROM=$&r{i} TO=$&r{i+1}"
        for i in range(WINDOW) for name, op in (("lo", "MIN"), ("hi", "MAX"))
    ]
    cycle_cards = "\n".join(cycles)
    prints = "\n".join(f"    print {name}" for name in VALUES)
    if not floating:
        averages += (f"\n    meas tran first TRIG v(out) VAL={half} RISE=1 TD={EARLY_US}u"
                     f" TARG v(out) VAL={half} RISE={WINDOW+1} TD={EARLY_US}u")
        prints += "\n    print first"
    alter = "  alterparam x0 = $&x\n  reset" if floating else "  reset"
    runs = MAX_RUNS if floating else 1
    return f"""set numdgt=15
set measureprec=15
let xlo = {X_LOW:g}
let xhi = {X_HIGH:g}
let flo = 0
let fhi = 0
let k = 0
let stop = 0
let dead = 0
let dlo = 0
let dhi = 0
while (k < {runs}) and (stop = 0)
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
{alter}
  tran {step} {STOP_US}u 0 {step}
  let last = length(time)-1
  let prev = last-1
  let tprev = time[0,$&prev]
  let above = v(out) >= {half}
  let rising = above[1,$&last] gt above[0,$&prev]
  let count = floor(0.5 + mean(rising and (tprev ge {LATE_US}u)) * last)
  echo STEADY_RUN $&const.k $&const.x $&count
  if count ge {WINDOW + 1}
{averages}
    meas tran period TRIG v(out) VAL={half} RISE=1 TD={LATE_US}u TARG v(out) VAL={half} RISE={WINDOW+1} TD={LATE_US}u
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
  if ((k = 0) and (flo = 0)) or ((k = 1) and (fhi = 0))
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


def read_runs(log, floating=True):
    """Parse every attempted run; only a silent run may lack measurements."""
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
        if run["count"] >= WINDOW + 1:
            for name in VALUES if floating else (*VALUES, "first"):
                hits = re.findall(rf"^{name} = (\S+)$", text, re.MULTILINE)
                if len(hits) != 1 or not math.isfinite(float(hits[0])):
                    raise ValueError(f"expected one finite {name}")
                run[name] = float(hits[0])
        runs.append(run)
    if not runs:
        raise ValueError("no bisection runs")
    return runs


def swings(runs, vdd):
    return all(run[f"lo{i}"] <= 0.1 * vdd and run[f"hi{i}"] >= 0.9 * vdd
               for run in runs for i in range(WINDOW))


def bound(runs, vdd, floating=True):
    """Recompute the interval from the printed values and check its assumptions.

    Returns status, the interval (Hz) when both sides were reached, and whether
    every cycle of the two bounding runs crossed 10 % and 90 % of the supply.
    """
    if not floating:
        run, = runs
        if run["count"] < WINDOW + 1:
            return dict(status="no_oscillation")
        f_low, f_high = sorted(WINDOW / run[k] for k in ("first", "period"))
        status = "converged" if f_high / f_low - 1 <= TOLERANCE else "unbracketed"
        if status == "unbracketed":
            return dict(status=status)
        return dict(status=status, f_low=f_low * (1 - MARGIN), f_high=f_high * (1 + MARGIN),
                    swing=swings(runs, vdd), runs=1)
    low = high = None
    for run in runs:
        if run["count"] < WINDOW + 1:
            return dict(status="no_oscillation")
        if not run["period"] > 0:
            raise ValueError("invalid period")
        drift = run["late"] - run["early"]
        if drift > DRIFT_FLOOR:
            low = run
        elif drift < -DRIFT_FLOOR:
            high = run
    if low is None or high is None:
        return dict(status="unbracketed")
    # The bound rests on frequency rising with the node voltage.
    ordered = sorted(runs, key=lambda r: r["late"])
    for a, b in zip(ordered, ordered[1:]):
        if b["late"] - a["late"] > 1e-3 and b["period"] > a["period"] * (1 + TOLERANCE):
            raise ValueError("frequency is not monotone in the floating-node voltage")
    f_low, f_high = WINDOW / low["period"], WINDOW / high["period"]
    if low["late"] > high["late"] or f_low > f_high * (1 + TOLERANCE):
        raise ValueError("bracket is inverted")
    status = "converged" if f_high / f_low - 1 <= TOLERANCE else "too_wide"
    return dict(status=status, f_low=min(f_low, f_high) * (1 - MARGIN),
                f_high=max(f_low, f_high) * (1 + MARGIN), swing=swings((low, high), vdd),
                node_low=low["late"], node_high=high["late"], runs=len(runs))
