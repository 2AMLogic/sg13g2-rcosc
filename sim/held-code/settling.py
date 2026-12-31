"""Measure two separated windows and extend from the same .ic until periods agree."""

import math

# The two windows start after D and 2D us. Allow another 4 us for 21 rises.
DELAYS_US = (4, 8, 16, 32, 64)
TOLERANCE = 2e-5
WINDOW = 20
PROBES = ("early0", "early10", "early20", "rise0", "rise10", "rise20")
# The four ten-cycle intervals the settling decision is made from.
INTERVALS = ("dt0", "dt1", "dt2", "dt3")
RISES = tuple(f"rise{i}" for i in range(WINDOW + 1))
LEVELS = tuple(f"{level}{i}" for i in range(WINDOW) for level in ("lo", "hi"))


def delay_schedule(last):
    if last < DELAYS_US[-1] or last & (last - 1):
        raise ValueError("maximum delay must be a power of two of at least 64 us")
    return tuple(2**i for i in range(2, last.bit_length()))


def measurements(vdd, step, delays=DELAYS_US):
    """Nutmeg guards WHEN measures with counts so a silent circuit completes cleanly."""
    half = f"{vdd / 2:g}"
    probe_cards = []
    for prefix, delay in (("early", "first"), ("rise", "second")):
        for i in (0, 10, 20):
            probe_cards.append(
                f"meas tran {prefix}{i} WHEN v(out)={half} RISE={i+1} TD=$&{delay}"
            )
    cycle_cards = [
        f"meas tran rise{i} WHEN v(out)={half} RISE={i+1} TD=$&second"
        for i in range(1, WINDOW) if i != 10
    ]
    for i in range(WINDOW):
        for name, op in (("lo", "MIN"), ("hi", "MAX")):
            cycle_cards.append(
                f"meas tran {name}{i} {op} v(out) FROM=$&rise{i} TO=$&rise{i+1}"
            )
    # ngspice stores a meas result to about seven digits: 0.1 ns of rounding on
    # a crossing after 100 us, far more than the tolerance. A TRIG/TARG interval
    # is differenced before it is stored. The deck prints the stored values it
    # compares, so the collector decides from the same numbers.
    for name, prefix, delay, start in (("a", "early", "first", 0), ("b", "early", "first", 10),
                                       ("c", "rise", "second", 0), ("d", "rise", "second", 10)):
        probe_cards.append(
            f"meas tran {name} TRIG v(out) VAL={half} RISE={start+1} TD=$&{delay}"
            f" TARG v(out) VAL={half} RISE={start+11} TD=$&{delay}"
        )
    probe_cards += [f"let {key} = {name}" for key, name in zip(INTERVALS, "abcd")]
    probe_cards.append(f"print {' '.join(INTERVALS)}")
    probes = "\n".join(probe_cards)
    cycles = "\n".join(cycle_cards)
    # Scalar variables in 'const' survive the transient plot changes.
    return f"""set numdgt=15
set measureprec=15
foreach delay {' '.join(map(str, delays))}
  let first = $delay * 1u
  let second = 2 * first
  let horizon = second + 4u
  tran {step} $&horizon 0 {step}
  let last = length(time)-1
  let prev = last-1
  let tprev = time[0,$&prev]
  let above = v(out) >= {half}
  let rising = above[1,$&last] gt above[0,$&prev]
  let count1 = floor(0.5 + mean(rising and (tprev ge first)) * last)
  let count2 = floor(0.5 + mean(rising and (tprev ge second)) * last)
  let endtime = time[$&last]
  echo HELD_WINDOW $delay $&endtime $&count1 $&count2
  if (count1 ge 21) and (count2 ge 21)
    {probes}
    let shortest = min(min(a,b),min(c,d))
    let longest = max(max(a,b),max(c,d))
    if (early20 le rise0) and ((longest/shortest - 1) le {TOLERANCE:g})
      {cycles}
      meas tran idd AVG i(vdd) FROM=$&rise0 TO=$&rise20
      echo HELD_DONE
      break
    end
  end
  destroy $curplot
end
"""


def finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("non-finite held-code measurement")
    return value


def period_spread(row):
    e0, e1, e2, r0, r1, r2 = (finite(row[k]) for k in PROBES)
    if not (0 < e0 < e1 < e2 and 0 < r0 < r1 < r2):
        raise ValueError("invalid comparison windows")
    periods = tuple(finite(row[k]) for k in INTERVALS)
    for period, crossed in zip(periods, (e1 - e0, e2 - e1, r1 - r0, r2 - r1)):
        if not math.isclose(period, crossed, rel_tol=1e-6, abs_tol=1e-11):
            raise ValueError("comparison intervals disagree with the crossings")
    return max(periods) / min(periods) - 1
