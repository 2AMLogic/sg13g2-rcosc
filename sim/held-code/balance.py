#!/usr/bin/env python3
"""Steady-state frequency from the charge balance of the floating trim plates.

A switched-off trim unit leaves its bottom plate floating. In steady state the
off switch must pass no net charge per cycle. That fixes the plate's mean
voltage, and the switch's static I(V) curve is enough to compute it. One short
transient started near that voltage then gives the frequency.

The transient cannot find the equilibrium by itself: its current tolerance
(1e-12 A) exceeds the plate's leakage when cold, so the drift seen there is
solver error. See the record 20270102-balance.
"""

import argparse
import json
import lzma
import re
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import held_code as h

core = h.core
START_US = 1.5
CYCLES = 20
FIRST_MHZ = 8  # below the slowest endpoint of the bank, 9.20 MHz
HELD_MHZ = 13  # a held point slower than this loses its last cycles and fails to collect
WAVE_KEEP = 4  # of the plate waveform's samples, at most 0.1 ns apart, one in this many
KICK = 0.03  # V; second start of the first and last code, for the frequency slope
SWEEP = (-1.0, 1.6, 0.005)
MOS = ("tt", "ff", "ss", "fs", "sf")
END = h.END


# ---- static curve of the off switch ----

def leak_id(mos, temp):
    return f"leak-{mos}-{temp:+04d}"


def leak_deck(mos, temp):
    _, switch = core.cell_models()
    start, stop, step = SWEEP
    return f"""* Off trim switch, {mos}, {temp} C
.temp {temp}
.option reltol=1e-6 abstol=1e-18 vntol=1e-9
{core.model_cards((mos, "typ", "typ"), False)}
Vq q 0 0
Xmq q 0 0 0 {switch}
.control
{h.preamble()}set numdgt=12
set width=200
set nobreak
dc Vq {start:g} {stop:g} {step:g}
print i(vq)
{END}"""


def read_curve(log):
    """(V, A) pairs; positive current charges the plate."""
    rows = re.findall(r"^\d+\s+(\S+)\s+(\S+)\s*$", log, re.MULTILINE)
    curve = [(float(v), float(i)) for v, i in rows]
    start, stop, step = SWEEP
    if len(curve) != round((stop - start) / step) + 1 or any(b[0] <= a[0] for a, b in zip(curve, curve[1:])):
        raise ValueError("incomplete leakage sweep")
    return curve


def current(curve, v):
    if not curve[0][0] <= v <= curve[-1][0]:
        raise ValueError(f"plate voltage {v:g} V is outside the leakage sweep")
    k = min(bisect_right(curve, (v,)), len(curve) - 1)
    (v0, i0), (v1, i1) = curve[k - 1], curve[k]
    return i0 + (i1 - i0) * (v - v0) / (v1 - v0)


def mean(wave):
    """Time average of [(t, v)] over its span."""
    area = sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(wave, wave[1:]))
    return area / (wave[-1][0] - wave[0][0])


def equilibrium(curve, ripple):
    """Mean plate voltage at which the switch passes no net charge. `ripple` has zero mean."""
    low, high = -0.6, 1.0
    for _ in range(40):
        x = (low + high) / 2
        if mean([(t, current(curve, v + x)) for t, v in ripple]) > 0:
            low = x
        else:
            high = x
    return (low + high) / 2


def nominal_ripple(vdd, swing):
    """RC charging between the two thresholds, as the plate sees it. Only used to
    choose where transients start; results use the simulated waveform."""
    from math import exp, log
    high, low = 0.5 + swing, 0.5 - swing
    tau = 1 / (2 * log(high / low))
    rise = [(k / 200, 1 - high * exp(-k / 200 / tau)) for k in range(101)]
    wave = rise + [(0.5 + t, 1 - v) for t, v in rise[1:]]
    return [(t, 0.95 * vdd * (v - 0.5)) for t, v in wave]


# ---- the oscillator ----

def unit_id(corner, codes, vdd, temp):
    return f"{'-'.join(corner)}-{codes[0]:03}x{len(codes):02}-{vdd:.2f}-{temp:+04d}"


def parse_unit(name):
    m = re.fullmatch(r"(\w+)-(\w+)-(\w+)-(\d+)x(\d+)-([\d.]+)-([+-]\d+)", name)
    if not m:
        raise ValueError(f"invalid unit {name!r}")
    return (m[1], m[2], m[3]), range(int(m[4]), int(m[4]) + int(m[5])), float(m[5 + 1]), int(m[7])


def bank():
    """The reduced bank of record 0010 with the unit counts as parameters.

    One cell of each kind is simulated and its current multiplied. At zero units
    the multiplier is -1 and cancels the cell.
    """
    cap, switch = core.cell_models()
    cards = []
    for tag, gate in (("off", "0"), ("on", "vdd")):
        cards += [f"Vs{tag} vc top{tag} 0", f"Xc{tag} top{tag} b{tag} {cap}",
                  f"Cp{tag} b{tag} 0 {core.CPAR_UNIT:.6g}", f"Xm{tag} b{tag} {gate} 0 0 {switch}",
                  f"F{tag} vc 0 Vs{tag} {{n{tag}-1}}"]
    return "\n".join(cards)


def one_run(vdd, label, dump):
    half = f"{vdd / 2:g}"
    meas = [f"meas tran r{i} WHEN v(out)={half} RISE={i + 1} TD={START_US}u" for i in range(CYCLES + 1)]
    meas += [f"meas tran {n}{i} {op} v(out) FROM=$&r{i} TO=$&r{i + 1}"
             for i in range(CYCLES) for n, op in (("lo", "MIN"), ("hi", "MAX"))]
    meas.append(f"meas tran plate INTEG v(boff) FROM=$&r0 TO=$&r{CYCLES}")
    wave = f"""let inside = (time ge r0) and (time le (r1 + 2e-10))
let n0 = floor(0.5 + mean(time lt r0) * length(time))
let n1 = n0 + floor(0.5 + mean(inside) * length(time)) - 1
let const.wt = time[$&n0,$&n1]
let const.wv = v(boff)[$&n0,$&n1]
set tranplot = $curplot
setplot const
set numdgt=8
echo WAVE
print wt wv
echo WAVE_END
set numdgt=12
unlet wt wv
setplot $tranplot
""" if dump else ""
    return f"""reset
tran 0.1n $&const.stop 0 0.1n
echo RUN {label} $&const.x
let last = length(time)-1
let prev = last-1
let above = v(out) >= {half}
let edge = above[1,last] gt above[0,prev]
let coarse = vecmax(edge * (time[1,last]-time[0,prev]))
print coarse
{chr(10).join(meas)}
let const.seen = plate / (r{CYCLES} - r0)
let const.stop = {START_US}u + {CYCLES + 2.5} * (r{CYCLES} - r0) / {CYCLES}
{wave}destroy $curplot
setplot const
let offset = seen - x
"""


def deck(core_text, corner, codes, vdd, temp, target, ctim=core.CTIM_LENGTH):
    """Every code of `codes`, each started so that the plate averages near `target`.

    The run length and the offset between the initial plate voltage and its
    average are taken from the run before. The first has room for FIRST_MHZ or HELD_MHZ.
    """
    counts = [core.bank_counts(code) for code in codes]
    text = h.bench(core_text, corner, codes[0], vdd, temp, ctim)
    old = core.nominal_bank(codes[0], False)
    if text.count(old) != 1:
        raise ValueError("bench has no reduced bank")
    text = text.replace(old, f".param noff={counts[0][False]} non={counts[0][True]} x0={target - 0.4 * vdd:.4f}\n{bank()}")
    text = text.replace(".ic v(vc)=0", ".ic v(vc)=0 v(boff)={x0}")
    text = text.replace(".save v(out) v(vc) i(vdd)", ".save v(out) v(boff)")
    runs = [(code, n, kick, k in (0, len(codes) - 1) and not kick)
            for k, (code, n) in enumerate(zip(codes, counts))
            for kick in ((0, KICK) if k in (0, len(codes) - 1) else (0,))]
    text += f"set numdgt=12\nset measureprec=12\nset width=200\nset nobreak\nlet offset = {0.4 * vdd:g}\n" \
            f"let x = 0\nlet seen = 0\nlet stop = {START_US + (CYCLES + 2) / (HELD_MHZ if len(codes) == 1 else FIRST_MHZ):.3f}u\n"
    for code, n, kick, dump in runs:
        text += f"""let x = {target + kick:.5f} - offset
alterparam noff = {n[False]}
alterparam non = {n[True]}
alterparam x0 = $&x
""" + one_run(vdd, f"{code} {kick:g}", dump)
    return h.signed(text + "echo BALANCE_DONE\n" + END)


def read_unit(log):
    body, done, _ = log.partition("BALANCE_DONE")
    if not done:
        raise ValueError("unfinished unit")
    runs = []
    for block in re.split(r"^RUN ", body, flags=re.MULTILINE)[1:]:
        head, text = block.split("\n", 1)
        code, kick, x = head.split()
        text, _, rest = text.partition("WAVE\n")
        found = dict(re.findall(r"^(\w+)\s+=\s+(\S+)", text, re.MULTILINE))
        times = dict(re.findall(r"^((?:lo|hi)\d+)\s+=\s+\S+\s+at=\s*(\S+)", text, re.MULTILINE))
        rises = [float(found[f"r{i}"]) for i in range(CYCLES + 1)]
        run = dict(code=int(code), kick=float(kick), x0=float(x), rises=rises, coarse=float(found["coarse"]),
                   lows=[float(found[f"lo{i}"]) for i in range(CYCLES)],
                   highs=[float(found[f"hi{i}"]) for i in range(CYCLES)],
                   low_times=[float(times[f"lo{i}"]) for i in range(CYCLES)],
                   high_times=[float(times[f"hi{i}"]) for i in range(CYCLES)],
                   plate=float(found["plate"]) / (rises[-1] - rises[0]))
        if rest:
            rows = re.findall(r"^\d+\s+(\S+)\s+(\S+)\s*$", rest.partition("WAVE_END")[0], re.MULTILINE)
            run["wave"] = [(float(t), float(v)) for t, v in rows[::WAVE_KEEP] + rows[-1:]]
        runs.append(run)
    return runs


# ---- results ----

# Allowances added to every interval. The record gives the comparisons behind them.
PLATE_V = 5e-3  # plate equilibrium from the static curve against long transients of the cell
SLOPE_SHARE = 0.2  # of the correction from the simulated plate voltage to equilibrium
SOLVER = 100e-6  # of frequency: these tolerances against ones ten times tighter
SETTLED_SLOPE = 0.03  # 1/V; above every measured relative slope
FIELDS = ("id", "f_hz", "f_low", "f_high", "swing", "f_raw", "plate", "plate_eq", "hz_per_v",
          "coarse_s", "unit", "deck_sha256", "stdout_sha256")


def between(a, b, code):
    """Linear in code between the two measured ends (code, value) of a unit."""
    return a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (code - a[0]) / (b[0] - a[0])


def swings(run, vdd):
    if "low_times" not in run:  # a calibration run of the archive, checked when it was collected
        return run["swing"] and run["lows"][0] <= 0.1 * vdd and run["highs"][0] >= 0.9 * vdd
    r = run["rises"]
    return all(r[i] < run["low_times"][i] < r[i + 1] and r[i] < run["high_times"][i] < r[i + 1]
               and run["lows"][i] <= 0.1 * vdd and run["highs"][i] >= 0.9 * vdd for i in range(CYCLES))


def results(name, runs, curve):
    """One row per code: the frequency moved to the plate's equilibrium, and its interval."""
    corner, codes, vdd, temp = parse_unit(name)
    ends = [codes[0], codes[-1]] if len(codes) > 1 else [codes[0]]
    wanted = [(c, k) for c in codes for k in ((0, KICK) if c in ends else (0,))]
    if [(r["code"], r["kick"]) for r in runs] != wanted:
        raise ValueError(f"{name}: runs do not cover the unit's codes")
    for r in runs:
        rises = r["rises"]
        cycle = (rises[-1] - rises[0]) / CYCLES
        if (any(abs((b - a) / cycle - 1) > 0.01 for a, b in zip(rises, rises[1:]))
                or not 0 <= rises[0] - START_US * 1e-6 <= 1.05 * cycle or not 0 <= r["coarse"] <= 1e-10):
            raise ValueError(f"{name}: irregular cycles at code {r['code']}")
        r["f"] = 1 / cycle
    plain = {r["code"]: r for r in runs if not r["kick"]}
    kicked = {r["code"]: r for r in runs if r["kick"]}
    slopes, levels = [], []
    for c in ends:
        a, b = plain[c], kicked[c]
        moved = b["plate"] - a["plate"]
        if moved > KICK / 10:
            slopes.append((c, (b["f"] - a["f"]) / moved))
        else:  # hot: both starts have settled before the window, and give no slope
            slopes.append((c, SETTLED_SLOPE * a["f"]))
        wave, cycle = a["wave"], 1 / a["f"]
        stop = wave[0][0] + cycle
        inside = [p for p in wave if p[0] < stop]
        after = wave[len(inside)]
        last = inside[-1]
        inside.append((stop, last[1] + (after[1] - last[1]) * (stop - last[0]) / (after[0] - last[0])))
        level = mean(inside)
        levels.append((c, equilibrium(curve, [(t, v - level) for t, v in inside])))
    rows = []
    for c in codes:
        r = plain[c]
        slope, plate_eq = between(slopes[0], slopes[-1], c), between(levels[0], levels[-1], c)
        shift = slope * (plate_eq - r["plate"])
        f = r["f"] + shift
        u = (2 * r["coarse"] * r["f"] / CYCLES + SOLVER) * f + abs(slope) * PLATE_V + SLOPE_SHARE * abs(shift)
        rows.append(dict(id=h.point_id(corner, c, vdd, temp), f_hz=f, f_low=f - u, f_high=f + u,
                         swing=swings(r, vdd), f_raw=r["f"], plate=r["plate"], plate_eq=plate_eq,
                         hz_per_v=slope, coarse_s=r["coarse"], unit=name))
    return rows


# ---- campaign ----

SWING = {"revised": 0.25, "baseline": 0.17}  # comparator window about mid-supply, for the starts
BLOCK = 16


def load_curves(work):
    """Leakage curves of a collected `leak` request, by (MOS corner, temperature)."""
    found = {}
    for mos in MOS:
        for temp in h.TEMPS:
            name = leak_id(mos, temp)
            found[mos, temp] = read_curve(stream(work, name)[0])
    return found


def stream(work, name):
    """Transcript of a completed fleet unit that ran the deck beside the request."""
    data = (work / f"{name}.spice").read_bytes()
    digest = h.collector.sha(data)
    out, _ = h.collector.checked_streams(work / "out" / name, name, digest, stamped=True,
                                         expected_title=data.decode().partition("\n")[0])
    return out.decode(errors="replace"), digest, h.collector.sha(out)


def entries(core_text, units, curves, swing):
    targets = {}
    for corner, codes, vdd, temp in units:
        key = corner[0], temp, vdd
        if key not in targets:
            targets[key] = equilibrium(curves[corner[0], temp], nominal_ripple(vdd, swing))
        target = targets[key]
        yield unit_id(corner, codes, vdd, temp), deck(core_text, corner, codes, vdd, temp, target)


def calibration_units():
    return [(corner, range(k, k + BLOCK), 1.2, 25) for corner in core.CORNERS for k in range(0, core.CODES, BLOCK)]


def grid_units(codes):
    """`codes` maps a corner to the codes that can be nearest there."""
    return [(corner, [code], vdd, temp) for corner, possible in codes.items() for code in possible
            for vdd in h.VDDS for temp in h.TEMPS]


# ---- qualification ----

TIGHT = "reltol=1e-5 abstol=1e-16 vntol=1e-9 chgtol=1e-18"


def tighten(text, step="0.05n"):
    """The same deck with tolerances below the plate's leakage and half the largest step."""
    loose = ".option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15"
    if text.count(loose) != 1 or "tran 0.1n " not in text:
        raise ValueError("unexpected solver settings")
    text = text.replace(loose, ".option " + TIGHT)
    return h.signed(h.unsigned(re.sub(r"^tran 0\.1n (\S+) 0 0\.1n$", rf"tran {step} \1 0 {step}", text, flags=re.M)))


def release_deck(core_text, corner, code, vdd, temp, stop):
    """From the physical release (v(vc)=0 only) with tight tolerances, read in windows."""
    half, starts = f"{vdd / 2:g}", release_windows(stop)
    text = h.bench(core_text, corner, code, vdd, temp, core.CTIM_LENGTH)
    text = text.replace(".save v(out) v(vc) i(vdd)", ".save v(out) v(boff)")
    text += f"set numdgt=12\nset measureprec=12\ntran 0.1n {stop:g}u 0 0.1n\n"
    for k, start in enumerate(starts):
        text += f"""meas tran a{k} WHEN v(out)={half} RISE=1 TD={start:g}u
meas tran b{k} WHEN v(out)={half} RISE={CYCLES + 1} TD={start:g}u
meas tran p{k} INTEG v(boff) FROM=$&a{k} TO=$&b{k}
"""
    return tighten(text + "echo BALANCE_DONE\n" + END, "0.1n")


def release_windows(stop):
    return [round(1.5 + (stop - 4.5) * k / 10, 3) for k in range(11)]


def read_release(log, stop):
    if "BALANCE_DONE" not in log:
        raise ValueError("unfinished release")
    got = dict(re.findall(r"^([abp]\d+)\s+=\s+(\S+)", log, re.MULTILINE))
    out = []
    for k in range(len(release_windows(stop))):
        a, b, p = (float(got[f"{n}{k}"]) for n in "abp")
        out.append(dict(t=a, f=CYCLES / (b - a), plate=p / (b - a)))
    return out


def cell_deck(mos, temp, vdd, swing, start, stop):
    """One off unit alone on an ideal periodic waveform, run to its own equilibrium.

    `start` is the plate's initial voltage in addition to the drive's.
    """
    cap, switch = core.cell_models()
    period, shape = 62.5e-9, nominal_ripple(vdd, swing)
    pwl = " ".join(f"{t * period:.6e} {v / 0.95 + vdd / 2:.7f}" for t, v in shape)
    marks = [round(stop * 1e-6 / period * k / 8) for k in range(8)] + [round(stop * 1e-6 / period) - 20]
    text = f"""* Off trim unit on a periodic drive, {mos}, {temp} C, {vdd:g} V, start {start:g} V
.temp {temp}
.option reltol=1e-5 abstol=1e-18 vntol=1e-9 chgtol=1e-19
{core.model_cards((mos, "typ", "typ"), False)}
Vc vc 0 PWL({pwl}) r=0
Xc vc boff {cap}
Cp boff 0 {core.CPAR_UNIT:.6g}
Xm boff 0 0 0 {switch}
.ic v(boff)={start:g}
.save v(boff)
.control
{h.preamble()}set numdgt=12
set measureprec=12
tran 1n {stop:g}u 0 1n uic
"""
    for k, n in enumerate(marks):
        text += f"meas tran p{k} INTEG v(boff) FROM={n * period:.9e} TO={(n + 16) * period:.9e}\n"
    text += f"""let n0 = floor(0.5 + mean(time lt {marks[-1] * period:.9e}) * length(time))
let n1 = floor(0.5 + mean(time le {(marks[-1] + 1) * period + 1e-12:.9e}) * length(time)) - 1
let const.wt = time[$&n0,$&n1]
let const.wv = v(boff)[$&n0,$&n1]
setplot const
echo WAVE
print wt wv
echo WAVE_END
echo BALANCE_DONE
{END}"""
    return h.signed(text)


def read_cell(log, curve):
    """Plate averages over the run, and the equilibrium the static curve gives for the final cycle."""
    if "BALANCE_DONE" not in log:
        raise ValueError("unfinished cell")
    text, _, rest = log.partition("WAVE\n")
    plates = [float(v) / (16 * 62.5e-9) for v in re.findall(r"^p\d+\s+=\s+(\S+)", text, re.MULTILINE)]
    wave = [(float(t), float(v)) for t, v in
            re.findall(r"^\d+\s+(\S+)\s+(\S+)\s*$", rest.partition("WAVE_END")[0], re.MULTILINE)]
    level = mean(wave)
    return plates, equilibrium(curve, [(t, v - level) for t, v in wave])


# ---- collected runs, selection and grade ----

def rounded(run, extrema):
    """What the archive keeps of a run. Results are computed from this, so they replay exactly."""
    kept = {k: run[k] for k in ("code", "kick", "x0")}
    kept.update(rises=[round(t, 16) for t in run["rises"]], coarse=round(run["coarse"], 15),
                plate=round(run["plate"], 7))
    for k in ("lows", "highs"):
        kept[k] = [round(v, 5) for v in run[k]]
    for k in ("low_times", "high_times"):
        kept[k] = [round(t, 13) for t in run[k]]
    if not extrema:  # calibration: whether each run swings, and its weakest cycle
        kept["lows"], kept["highs"] = [max(kept["lows"])], [min(kept["highs"])]
        del kept["low_times"], kept["high_times"]
    if "wave" in run:
        kept["wave"] = [(round(t, 13), round(v, 5)) for t, v in run["wave"]]
    return kept


def collect(work, out, extrema):
    """Parse every unit the fleet returned into one archive; report the missing ones."""
    request = json.loads((work / "request.json").read_text())
    report = json.loads((work / "report.json").read_text())
    passed = {u["id"] for u in report["units"] if u["status"] == "pass"}
    kept, missing = [], []
    for entry in request["decks"]:
        name = entry["id"]
        try:
            if name not in passed:
                raise ValueError("no passing unit in the fleet report")
            log, deck_sha, out_sha = stream(work, name)
            runs = read_unit(log)
            vdd = parse_unit(name)[2]
            kept.append(dict(unit=name, deck_sha256=deck_sha, stdout_sha256=out_sha,
                             runs=[dict(rounded(r, extrema), swing=swings(r, vdd)) for r in runs]))
        except (ValueError, KeyError, OSError) as error:
            missing.append(dict(unit=name, reason=str(error)))
    with lzma.open(out, "wt", preset=9) as stream_out:
        for row in kept:
            stream_out.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(f"{out}: {len(kept)} of {len(request['decks'])} units")
    for m in missing[:20]:
        print(f"  missing {m['unit']}: {m['reason']}")


def load_runs(*paths):
    """Collected units by name. A unit may come from only one file."""
    found = {}
    for path in paths:
        with lzma.open(path, "rt") as source:
            for line in source:
                row = json.loads(line)
                if row["unit"] in found:
                    raise ValueError(f"{row['unit']} was collected twice")
                found[row["unit"]] = row
    return found


def points(units, curves):
    """Point id -> result row, over collected units."""
    found = {}
    for name, unit in units.items():
        corner, _, _, temp = parse_unit(name)
        for row in results(name, unit["runs"], curves[corner[0], temp]):
            if row["id"] in found:
                raise ValueError(f"{row['id']} was measured twice")
            found[row["id"]] = row
    return found


def candidates(rows):
    """Codes that can be nearest the target, and the nearest one, for each corner.

    Needs all 256 codes of every corner. The lower code wins an exact tie.
    """
    nearest, possible = {}, {}
    for corner in core.CORNERS:
        table = {}
        for code in range(core.CODES):
            row = rows.get(h.point_id(corner, code, 1.2, 25))
            if row is None:
                raise ValueError(f"{'-'.join(corner)}: no calibration at code {code}")
            table[code] = (row["f_low"], row["f_high"]), abs(row["f_hz"] - h.F_TARGET), row["swing"]
        if not all(ok for _, _, ok in table.values()):
            raise ValueError(f"{'-'.join(corner)}: a calibration cycle lacks verified swing")
        nearest[corner] = min(table, key=lambda code: (table[code][1], code))
        possible[corner] = h.nearest_candidates({code: interval for code, (interval, _, _) in table.items()})
    return nearest, possible


def grade(rows, codes):
    """Both bounds over the 24 held points of every code in `codes` (corner -> codes)."""
    found, missing, weak = [], [], []
    for corner, possible in codes.items():
        for code in possible:
            for _, _, vdd, temp in h.grid_points({corner: code}):
                name = h.point_id(corner, code, vdd, temp)
                row = rows.get(name)
                if row is None:
                    missing.append(name)
                    continue
                if not row["swing"]:
                    weak.append(name)
                found.append(dict(id=name, corner="-".join(corner), code=code, vdd=vdd, temp=temp,
                                  error=row["f_hz"] / h.F_TARGET - 1,
                                  error_low=row["f_low"] / h.F_TARGET - 1,
                                  error_high=row["f_high"] / h.F_TARGET - 1))
    if not found:
        raise ValueError("no graded points")
    out = dict(points=len(found), missing=missing, swing_not_verified=weak,
               min=min(found, key=lambda p: p["error"]), max=max(found, key=lambda p: p["error"]),
               widest_interval_ppm=max((p["error_high"] - p["error_low"]) / 2 for p in found) * 1e6, bounds={})
    for bound in (0.025, 0.012):
        misses = [p["id"] for p in found if p["error_low"] > bound or p["error_high"] < -bound]
        unsure = [p["id"] for p in found if p["id"] not in misses
                  and (p["error_high"] > bound or p["error_low"] < -bound)]
        verdict = "FAIL" if misses or weak else "unresolved" if unsure or missing else "PASS"
        out["bounds"][f"{bound:g}"] = dict(verdict=verdict, misses=misses, straddling=unsure,
                                           corners_with_a_miss=len({h.parse_id(m)[0] for m in misses}))
    return out


def effects(rows, codes):
    """Largest supply, temperature and joint terms of the held-code error, in units of frequency.

    With e(V, T) the error of one code: supply is e(V, 25) - e(1.2, 25), temperature
    e(1.2, T) - e(1.2, 25), and the interaction is what their sum leaves of e(V, T).
    """
    terms = dict(calibration=[], supply=[], temperature=[], interaction=[])
    for corner, possible in codes.items():
        for code in possible:
            e = {(v, t): rows[h.point_id(corner, code, v, t)]["f_hz"] / h.F_TARGET - 1 for v in h.VDDS for t in h.TEMPS}
            rest = e[1.2, 25]
            where = "-".join(corner) + f"-{code:03}"
            terms["calibration"].append((rest, where, 1.2, 25))
            for (v, t), value in e.items():
                supply, warm = e[v, 25] - rest, e[1.2, t] - rest
                if t == 25:
                    terms["supply"].append((supply, where, v, t))
                if v == 1.2:
                    terms["temperature"].append((warm, where, v, t))
                terms["interaction"].append((value - rest - supply - warm, where, v, t))
    return {name: dict(min=min(values), max=max(values)) for name, values in terms.items()}


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=1) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    for stage, names in (("leak", ("work",)), ("calibrate", ("core", "leak", "work")),
                         ("ties", ("core", "codes", "leak", "work")), ("grid", ("core", "codes", "leak", "work")),
                         ("collect", ("work", "out")), ("select", ("leak", "calibration", "out")),
                         ("grade", ("leak", "grid", "codes", "out"))):
        p = sub.add_parser(stage)
        for name in names:
            p.add_argument(name, type=Path)
        if stage in ("calibrate", "ties", "grid"):
            p.add_argument("--swing", type=float, required=True, help="comparator window about mid-supply, / VDD")
        if stage == "collect":
            p.add_argument("--extrema", action="store_true", help="keep every cycle's extrema (the grid)")
        if stage == "select":
            p.add_argument("--ties", type=Path, help="tight repeats of the codes that could not be ordered")
    a = parser.parse_args()
    if a.stage == "leak":
        h.write_request(a.work, [(leak_id(m, t), h.signed(leak_deck(m, t))) for m in MOS for t in h.TEMPS], timeout=300)
    elif a.stage == "collect":
        collect(a.work, a.out, a.extrema)
    elif a.stage in ("calibrate", "ties", "grid"):
        curves, text = load_curves(a.leak), a.core.read_text()
        if a.stage == "calibrate":
            units = calibration_units()
        else:
            codes = read_codes(a.codes)
            units = (grid_units(codes) if a.stage == "grid" else
                     [(c, range(k[0], k[-1] + 1), 1.2, 25) for c, k in codes.items() if len(k) > 1])
        decks = entries(text, units, curves, a.swing)
        h.write_request(a.work, [(n, tighten(d)) for n, d in decks] if a.stage == "ties" else decks)
    elif a.stage == "select":
        curves = load_curves(a.leak)
        nearest, possible = candidates(points(load_runs(a.calibration), curves))
        if a.ties:
            repeats = points(load_runs(a.ties), curves)
            nearest, possible = break_ties(repeats, nearest, possible)
        for corner, codes in possible.items():
            if not all(1 <= c <= 254 for c in codes):
                raise ValueError(f"{'-'.join(corner)}: code at the end of the range")
        save(a.out, {"-".join(c): dict(nearest=nearest[c], possible=possible[c]) for c in possible})
        print(f"{sum(len(v) == 1 for v in possible.values())} of {len(possible)} corners have one nearest code")
    else:
        rows, codes = points(load_runs(a.grid), load_curves(a.leak)), read_codes(a.codes)
        out = grade(rows, codes)
        if not out["missing"]:
            out["effects"] = effects(rows, codes)
        save(a.out, out)
        print({k: v["verdict"] for k, v in out["bounds"].items()}, out["min"], out["max"])


def read_codes(path):
    return {tuple(k.split("-")): v["possible"] for k, v in json.loads(Path(path).read_text()).items()}


def break_ties(repeats, nearest, possible):
    """Order the remaining codes of a corner by their repeats with tight tolerances."""
    nearest, possible = dict(nearest), dict(possible)
    for corner, codes in possible.items():
        if len(codes) > 1:
            rows = {c: repeats[h.point_id(corner, c, 1.2, 25)] for c in codes}
            nearest[corner] = min(rows, key=lambda c: (abs(rows[c]["f_hz"] - h.F_TARGET), c))
            possible[corner] = h.nearest_candidates({c: (r["f_low"], r["f_high"]) for c, r in rows.items()})
    return nearest, possible


if __name__ == "__main__":
    main()
