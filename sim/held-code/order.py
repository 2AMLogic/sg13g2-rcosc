#!/usr/bin/env python3
"""Order two codes whose calibration intervals cannot say which is nearest 16 MHz.

`balance.py` charges each point 5 mV of plate voltage and 100 ppm for the solver.
That is wider than the lead of one code over the next at some corners. The
second start uses an offset estimated from the first run. Its mean plate can
still miss equilibrium by tens of mV. Charge for the measured distance as in
`balance.py`. A third tolerance level checks the solver allowance. The runs
that check the plate and correction allowances are written by `checks`:

    near   the oscillator started on either side of the computed equilibrium
    rel    the oscillator from its physical release, where the plate settles in time
    cell   one trim unit alone, started on either side of its computed equilibrium
"""

import argparse
import json
import lzma
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance as b

h, core = b.h, b.core
LEVELS = {"tight": (b.TIGHT, "0.05n"), "ultra": ("reltol=1e-6 abstol=1e-17 vntol=1e-10 chgtol=1e-19", "0.025n")}
SOLVER = 5e-6  # of frequency at `tight`; the record lists the change to `ultra` at every point
PLATE_V = 1e-3  # plate equilibrium from the static curve; see the `near` and `cell` runs
CELL_PERIOD = 62.5e-9  # s; drive of `balance.cell_deck`
CELL_COUPLING = 0.826 / 0.95  # ripple on the plate of a cell alone, over `nominal_ripple`'s


def level(text, name):
    """The loose deck with the named tolerances and largest step."""
    options, step = LEVELS[name]
    return h.signed(h.unsigned(b.tighten(text, step)).replace(b.TIGHT, options))


def start_target(corner, vdd, temp, curves, swing):
    return b.equilibrium(curves[corner[0], temp], b.nominal_ripple(vdd, swing))


def fine_deck(core_text, corner, code, vdd, temp, target, name="tight"):
    """Two starts of one code. The second aims for `target` using the first
    run's offset. Its label keeps the name of the usual kick."""
    text, kicked = b.deck(core_text, corner, [code], vdd, temp, target), f"let x = x + {b.KICK:g}\n"
    if text.count(kicked) != 1:
        raise ValueError("unexpected second start")
    return level(text.replace(kicked, f"let x = {target:.5f} - offset\n"), name)


def near_deck(core_text, corner, code, vdd, temp, target, side, stop, *, recorded=False):
    """A short run to learn the offset, then a long one whose plate starts `side` from `target`."""
    text = b.deck(core_text, corner, [code], vdd, temp, target)
    half, head = f"{vdd / 2:g}", text.partition(f"let x = x + {b.KICK:g}\n")[0]
    text = head + f"""let x = {target + side:.5f} - offset
alterparam x0 = $&x
reset
tran 0.1n {stop:g}u 0 0.1n
"""
    if not recorded:  # original checks-revised decks only measured the setup step
        text += b.crossing_step(half, "long_coarse") + "\n"
    for k, start in enumerate(b.release_windows(stop)):
        text += f"""meas tran a{k} WHEN v(out)={half} RISE=1 TD={start:g}u
meas tran b{k} WHEN v(out)={half} RISE={b.CYCLES + 1} TD={start:g}u
meas tran p{k} INTEG v(boff) FROM=$&a{k} TO=$&b{k}
"""
    return b.tighten(text + "echo BALANCE_DONE\n" + b.END)


def cell_deck(mos, temp, vdd, swing, want, stop, step=0.25, options=None):
    """`balance.cell_deck` with smaller steps, started so that its plate averages `want`.
    `options` replace its tolerances."""
    text = h.unsigned(b.cell_deck(mos, temp, vdd, swing, 0, stop))
    run = f"tran 1n {stop:g}u 0 1n uic\n"
    if text.count(run) != 1 or text.count(".ic v(boff)=0\n") != 1:
        raise ValueError("unexpected cell deck")
    text = text.replace(".ic v(boff)=0\n", f".param x0={want - 0.4 * vdd:.5f}\n.ic v(boff)={{x0}}\n")
    if options:
        usual = ".option reltol=1e-5 abstol=1e-18 vntol=1e-9 chgtol=1e-19\n"
        if text.count(usual) != 1:
            raise ValueError("unexpected cell tolerances")
        text = text.replace(usual, f".option {options}\n")
    period = CELL_PERIOD
    return h.signed(text.replace(run, f"""tran {step:g}n 2u 0 {step:g}n uic
meas tran first INTEG v(boff) FROM={15 * period:.9e} TO={31 * period:.9e}
let const.y = {2 * want - 0.4 * vdd:.6f} - first / {16 * period:g}
alterparam x0 = $&const.y
reset
tran {step:g}n {stop:g}u 0 {step:g}n uic
"""))


# ---- results ----

def fine_row(name, runs, curve, *, slope_share=b.SLOPE_SHARE, start=1):
    """Correct the targeted start. Use the full share unless independently qualified."""
    row = b.results(name, runs, curve)[0]  # also checks cycles, swing and slope
    near = b.corrected(runs[start], row["plate_eq"], *b.slope_range(*runs),
                       solver=SOLVER, plate_v=PLATE_V, slope_share=slope_share)
    return dict(id=row["id"], slope_share=slope_share, **near)


def near_row(below, above):
    """Interval between two long runs of one point, started on either side of equilibrium.

    The plate relaxes monotonically, so the settled frequency lies between the final
    windows. This uses neither the static curve nor the plate allowance.
    """
    ends = [run["windows"][-1] for run in (below, above)]
    if ends[0]["plate"] > ends[1]["plate"] + 2e-5:
        raise ValueError("the run from below ended above the other")
    u = max(b.crossing_hz(dict(f=e["f"], coarse=run["long_coarse"])) + SOLVER * e["f"]
            for e, run in zip(ends, (below, above)))
    low, high = sorted(e["f"] for e in ends)
    return dict(f_hz=(low + high) / 2, f_low=low - u, f_high=high + u, swing=True)


def refine(calibration, *measured):
    """Calibration intervals narrowed by finer measurements of the same points.

    A finer interval must overlap the earlier one: it can narrow it, never discard it.
    """
    out = dict(calibration)
    for rows in measured:
        for name, row in rows.items():
            low, high = b.overlap(name, out[name], row)
            out[name] = dict(f_low=low, f_hz=min(high, max(low, row["f_hz"])), f_high=high,
                             swing=out[name]["swing"] and row["swing"])
    return out


# ---- collection ----

def collect_fine(work, out):
    """Archive every returned fine deck, with each crossing and cycle extremum."""
    kept, missing = [], []
    for entry in json.loads((work / "request.json").read_text())["decks"]:
        try:
            log, deck_sha, out_sha = b.stream(work, entry["id"])
            vdd = b.parse_unit(entry["id"].split("-", 1)[1])[2]
            runs = [dict(b.rounded(r, True), swing=b.swings(r, vdd)) for r in b.read_unit(log)]
            kept.append(dict(unit=entry["id"], deck_sha256=deck_sha, stdout_sha256=out_sha, runs=runs))
        except (ValueError, KeyError, OSError) as error:
            missing.append(f"{entry['id']}: {error}")
    with lzma.open(out, "wt", preset=9) as stream:
        for row in kept:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(f"{out}: {len(kept)} units", *missing, sep="\n  missing ")


def fine_rows(units, core_text, codes, curves, swing, targets=None, *, shares=None):
    """{level: {point id: row}} of an archive, after checking each deck by digest."""
    found = {name: {} for name in LEVELS}
    for name, text in fine_entries(core_text, codes, curves, swing, targets):
        if name not in units:
            continue
        if h.collector.sha(text.encode()) != units[name]["deck_sha256"]:
            raise ValueError(f"{name}: ran another deck")
        tag, unit = name.split("-", 1)
        mos = unit.split("-")[0]
        row = fine_row(unit, units[name]["runs"], curves[mos, 25], slope_share=(shares or {}).get(mos, b.SLOPE_SHARE))
        found[tag][row["id"]] = row
    return found


def read_cell(log, curve, vdd=1.2, swing=0.25):
    """Plate averages over the run, and the equilibrium of one period of its waveform.

    The deck picks the printed cycle by counting samples, which makes it up to 4 ns
    short or long. `balance.read_cell` averages it as it is, and its equilibrium moves
    by up to 4 mV from run to run. The drive is known, so here the samples give the plate
    as a function of the drive, and that gives one exact period.
    """
    plates, _ = b.read_cell(log, curve)
    shape = b.nominal_ripple(vdd, swing)
    rows = re.findall(r"^\d+\s+(\S+)\s+(\S+)\s*$", log.partition("WAVE\n")[2].partition("WAVE_END")[0], re.M)
    plate = sorted((b.current(shape, float(t) / CELL_PERIOD % 1), float(v)) for t, v in rows)
    plate = [p for p, q in zip(plate, plate[1:]) if q[0] > p[0]] + plate[-1:]
    top = plate[-1][0]
    wave = [(k / 2000, b.current(plate, min(top, max(plate[0][0], b.current(shape, k / 2000))))) for k in range(2001)]
    average = b.mean(wave)
    return dict(plates=plates, equilibrium=b.equilibrium(curve, [(t, v - average) for t, v in wave]), cycle_mean=average)


def read_check(name, log, stop, curve=None):
    """One unit of the `checks` request: its windows, or for a cell its plate averages."""
    if name.startswith("cell-"):
        return read_cell(log, curve)
    out = dict(windows=b.read_release(log, stop))
    if name.startswith("near-"):
        # The setup run's 'coarse' belongs to a different transient.
        steps = re.findall(r"^long_coarse[ \t]*=[ \t]*(\S+)", log, re.M)
        if len(steps) != 1 or not 0 < float(steps[0]) <= 50e-12:
            raise ValueError(f"{name}: expected one valid long_coarse measurement")
        out["long_coarse"] = float(steps[0])
    return out


# ---- requests ----

def possible_codes(path):
    """Corners with more than one possible code, from a `select` file or a window file."""
    data = json.loads(path.read_text())
    table = data.get("codes", data)
    table = {tuple(c.split("-")): v["possible"] if isinstance(v, dict) else v for c, v in table.items()}
    return {corner: codes for corner, codes in table.items() if len(codes) > 1}


def fine_entries(core_text, codes, curves, swing, targets=None):
    """Both levels of every code. `targets` are plate voltages of an earlier pass (`second_pass`)."""
    for corner, possible in codes.items():
        target = (targets or {}).get(corner, start_target(corner, 1.2, 25, curves, swing))
        for code in possible:
            for name in LEVELS:
                yield (f"{name}-{b.unit_id(corner, [code], 1.2, 25)}",
                       fine_deck(core_text, corner, code, 1.2, 25, target, name))


def second_pass(rows, codes):
    """Corners the first pass left open, and the equilibrium it found there.

    A better target can reduce the correction. The second pass measures its
    own distance to equilibrium and includes the remaining uncertainty.
    """
    left, targets = {}, {}
    for corner, possible in codes.items():
        found = [rows[h.point_id(corner, code, 1.2, 25)] for code in possible]
        if len(h.nearest_candidates({c: (r["f_low"], r["f_high"]) for c, r in zip(possible, found)})) > 1:
            left[corner], targets[corner] = possible, found[0]["plate_eq"]
    return left, targets


# Corner, code, V, C, length in us. The lengths are close to what a fleet job may run.
# At ss below 105 C and anywhere near -40 C the plate needs longer than that to settle.
RELEASES = (
    (("ff", "wcs", "wcs"), 35, 1.08, 0, 170), (("ss", "wcs", "wcs"), 30, 1.08, 105, 120),
    (("sf", "typ", "typ"), 83, 1.32, 85, 90), (("ff", "wcs", "wcs"), 35, 1.08, 125, 20),
    (("fs", "bcs", "bcs"), 155, 1.08, 125, 20), (("ss", "wcs", "wcs"), 30, 1.08, 125, 60))
LONGER = (  # four of those stopped 2 to 8 mV above equilibrium
    (("ff", "wcs", "wcs"), 35, 1.08, 0, 245), (("ss", "wcs", "wcs"), 30, 1.08, 105, 190),
    (("sf", "typ", "typ"), 83, 1.32, 85, 150), (("ss", "wcs", "wcs"), 30, 1.08, 125, 110))
NOMINAL = (("tt", "typ", "typ"), 84, 1.20, 25, 350)  # about 90 min, so a local run of one deck
# The same, started on either side of the computed equilibrium, in mV. Where the plate
# settles in microseconds the short run misreads the offset by up to 16 mV, upwards.
NEAR = (
    (("ff", "typ", "bcs"), 112, 1.20, 25, 40, (-40, 10)), (("ff", "typ", "bcs"), 113, 1.20, 25, 40, (-40, 10)),
    (("tt", "typ", "typ"), 84, 1.20, 25, 60, (-10, 5)), (("fs", "bcs", "bcs"), 155, 1.20, 25, 60, (-20, 5)),
    (("ff", "wcs", "wcs"), 35, 1.08, -40, 80, (-5, 5)))
CELLS = (("tt", 25, 400, 5), ("ff", 25, 100, 20), ("ss", 25, 1000, 2), ("fs", 25, 150, 20), ("sf", 25, 600, 3),
         ("tt", -40, 1000, 3), ("ff", -40, 1000, 5), ("ss", -40, 1000, 5), ("fs", -40, 1000, 5), ("sf", -40, 1000, 5))

# At ss, -40 C the leakage is at the tolerance of those cells, so their drift is solver
# error. These two local runs resolve it. Each setting fails to converge from the other side.
COLD_SS = (("above", 5, "reltol=1e-6 abstol=1e-19 vntol=1e-9 chgtol=1e-20"),
           ("below", -5, "reltol=1e-6 abstol=1e-20 vntol=1e-9 chgtol=1e-20"))
PLATE_C = 3.7e-15  # F on one floating plate, from the settling time of the fs release


def near_target(corner, code, vdd, temp, grid):
    """The equilibrium the grid's own waveform gives at this point."""
    row = grid.get(h.point_id(corner, code, vdd, temp))
    if row is None:
        raise ValueError(f"no grid point for {h.point_id(corner, code, vdd, temp)}")
    return row["plate_eq"]


def release_entries(core_text, points):
    for corner, code, vdd, temp, stop in points:
        yield f"rel-{h.point_id(corner, code, vdd, temp)}", b.release_deck(core_text, corner, code, vdd, temp, stop)


def near_entries(core_text, grid, points, *, recorded=False):
    for corner, code, vdd, temp, stop, sides in points:
        target = near_target(corner, code, vdd, temp, grid)
        for tag, side in zip(("below", "above"), sides):
            yield (f"near-{tag}-{h.point_id(corner, code, vdd, temp)}",
                   near_deck(core_text, corner, code, vdd, temp, target, side * 1e-3, stop, recorded=recorded))


def check_entries(core_text, curves, swing, grid, *, recorded=False):
    yield from release_entries(core_text, RELEASES)
    yield from near_entries(core_text, grid, NEAR, recorded=recorded)
    ripple = [(t, v * CELL_COUPLING) for t, v in b.nominal_ripple(1.2, swing)]
    for mos, temp, stop, side in CELLS:
        target = b.equilibrium(curves[mos, temp], ripple)
        for tag, side in (("below", -side), ("above", side)):
            yield f"cell-{tag}-{mos}-{temp:+04d}", cell_deck(mos, temp, 1.2, swing, target + side * 1e-3, stop)


def cold_entries(curves, swing):
    target = b.equilibrium(curves["ss", -40], [(t, v * CELL_COUPLING) for t, v in b.nominal_ripple(1.2, swing)])
    for tag, side, options in COLD_SS:
        yield f"cell-{tag}-ss--040", cell_deck("ss", -40, 1.2, swing, target + side * 1e-3, 100, options=options)


def expected_drift(curve, offset, equilibrium, seconds, swing=0.25):
    """Plate movement (V) the static curve predicts for a cell `offset` from equilibrium."""
    ripple = [(t, v * CELL_COUPLING) for t, v in b.nominal_ripple(1.2, swing)]
    return b.mean([(t, b.current(curve, equilibrium + offset + v)) for t, v in ripple]) / PLATE_C * seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    for stage, names in (("fine", ("core", "codes", "leak", "work")), ("checks", ("core", "grid", "leak", "work")),
                         ("collect", ("work", "out"))):
        p = sub.add_parser(stage)
        for name in names:
            p.add_argument(name, type=Path)
        if stage != "collect":
            p.add_argument("--swing", type=float, required=True, help="comparator window about mid-supply, / VDD")
        if stage == "fine":
            p.add_argument("--after", type=Path, help="first pass, collected: repeat the corners it leaves open")
    a = parser.parse_args()
    if a.stage == "collect":
        return collect_fine(a.work, a.out)
    curves, text = b.load_curves(a.leak), a.core.read_text()
    if a.stage == "fine":
        codes, targets = possible_codes(a.codes), None
        if a.after:
            rows = fine_rows(b.load_runs(a.after), text, codes, curves, a.swing)
            codes, targets = second_pass(rows["tight"], codes)
        h.write_request(a.work, fine_entries(text, codes, curves, a.swing, targets))
    else:
        grid = b.points(b.load_runs(a.grid), curves)
        h.write_request(a.work, check_entries(text, curves, a.swing, grid), timeout=3400)
        h.write_request(a.work / "longer", release_entries(text, LONGER), timeout=3400)
        h.write_request(a.work / "nominal", release_entries(text, [NOMINAL]), timeout=7200)
        h.write_request(a.work / "cold-ss", cold_entries(curves, a.swing))


if __name__ == "__main__":
    main()
