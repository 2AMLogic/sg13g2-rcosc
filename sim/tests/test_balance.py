"""Charge-balance measurement: plate equilibrium, interval, selection and grade."""
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_held_code import HELD, h, load_held_script

b = load_held_script(HELD / "balance.py", held_code=h)
RECORD = HELD / "records/20270102-070000-balance"

FLAT = [(k * 0.05 - 1, 1e-12 * (0.2 - (k * 0.05 - 1))) for k in range(53)]  # ohmic, zero at 0.2 V


def run(code, f, plate, kick=0.0, vdd=1.2, wave=False, low=0.0):
    rises = [b.START_US * 1e-6 + 1e-9 + k / f for k in range(b.CYCLES + 1)]
    out = dict(code=code, kick=kick, x0=0.0, rises=rises, coarse=5e-12, plate=plate,
               lows=[low] * b.CYCLES, highs=[vdd] * b.CYCLES,
               low_times=[t + 0.5 / f for t in rises[:-1]], high_times=[t + 0.2 / f for t in rises[:-1]])
    if wave:
        out["wave"] = [(rises[0] + k / f / 50, plate + 0.1 * math.sin(2 * math.pi * k / 50)) for k in range(53)]
    return out


def unit(name, freq, plate=0.25, slope=3e5, **kw):
    _, codes, _, _ = b.parse_unit(name)
    runs = []
    for c in codes:
        end = c in (codes[0], codes[-1])
        runs.append(run(c, freq(c), plate, wave=end, **kw))
        if end:
            runs.append(run(c, freq(c) + slope * b.KICK, plate + b.KICK, b.KICK, **kw))
    return runs


def calibration(f=lambda c: 16e6 - 3e4 * (c - 90)):
    return {h.point_id(corner, c, 1.2, 25): dict(f_hz=f(c), f_low=f(c) - 2e3, f_high=f(c) + 2e3, swing=True)
            for corner in b.core.CORNERS for c in range(b.core.CODES)}


class Plate(unittest.TestCase):
    def test_equilibrium_is_where_the_mean_current_vanishes(self):
        ripple = [(k / 50, 0.3 * math.sin(2 * math.pi * k / 50)) for k in range(51)]
        self.assertAlmostEqual(b.equilibrium(FLAT, ripple), 0.2, places=6)

    def test_a_diode_pulls_the_plate_up(self):
        # Extra inflow at the trough raises the equilibrium above the ohmic one.
        curve = [(v, i + 1e-10 * math.exp(-(v + 0.1) / 0.025) if v < 0.2 else i) for v, i in FLAT]
        ripple = [(k / 50, 0.3 * math.sin(2 * math.pi * k / 50)) for k in range(51)]
        self.assertGreater(b.equilibrium(curve, ripple), 0.25)

    def test_outside_the_sweep_is_refused(self):
        with self.assertRaises(ValueError):
            b.current(FLAT, 2.0)


class Results(unittest.TestCase):
    NAME = "tt-typ-typ-080x16-1.20-+025"

    def test_frequency_is_moved_to_the_equilibrium_plate(self):
        rows = b.results(self.NAME, unit(self.NAME, lambda c: 16e6 - 3e4 * (c - 88)), FLAT)
        self.assertEqual(len(rows), 16)
        row = rows[8]
        self.assertEqual(row["id"], "tt-typ-typ-088-1.20-+025")
        self.assertAlmostEqual(row["f_hz"], 16e6 - 3e5 * 0.05, delta=30)
        self.assertLess(row["f_low"], 16e6 - 3e5 * 0.05 - 3e5 * b.PLATE_V)
        self.assertTrue(row["swing"])

    def test_missing_code_and_irregular_cycles_are_refused(self):
        runs = unit(self.NAME, lambda c: 16e6)
        with self.assertRaises(ValueError):
            b.results(self.NAME, runs[:5] + runs[6:], FLAT)
        runs[4]["rises"][7] += 2e-9
        with self.assertRaises(ValueError):
            b.results(self.NAME, runs, FLAT)

    def single(self, f=(16e6, 16e6), plate=(0.25, 0.28), **kw):
        name = "tt-typ-typ-088x01-1.20-+025"
        runs = [run(88, f[0], plate[0], wave=True, **kw), run(88, f[1], plate[1], b.KICK, **kw)]
        return b.results(name, runs, FLAT)[0]

    def test_cancelled_kick_widens_the_interval(self):
        # Both plates are 50 mV above equilibrium and the pair says nothing about the slope.
        row = self.single(plate=(0.25, 0.25))
        for slope in (0.018, 0.17):
            self.assertLess(row["f_low"], 16e6 * (1 - slope * 0.05))
            self.assertGreater(row["f_high"], 16e6 * (1 - slope * 0.05))

    def test_reversed_kick_still_gives_the_slope(self):
        row = self.single(f=(16e6, 16e6 * (1 - 0.024 * 0.0028)), plate=(0.25, 0.2472))
        self.assertAlmostEqual(row["hz_per_v"] / 16e6, 0.024, places=4)
        self.assertGreater(row["hz_per_v_half"] / 16e6, 0.0017)

    def test_small_separation_uses_the_measured_slope(self):
        row = self.single(f=(16e6, 16e6 * (1 + 0.0752 * 0.0029)), plate=(0.2015, 0.2044))
        self.assertAlmostEqual(row["hz_per_v"] / 16e6, 0.0752, places=4)
        self.assertGreater(row["f_high"] - row["f_hz"], 16e6 * 0.0752 * b.PLATE_V)

    def test_settled_plate_gets_the_highest_slope(self):
        row = self.single(plate=(0.2001, 0.2001))
        self.assertGreater(row["f_high"] - row["f_hz"], 16e6 * 0.17 * b.PLATE_V)

    def test_impossible_slope_is_refused(self):
        with self.assertRaisesRegex(ValueError, "slope"):
            self.single(f=(16e6, 15.9e6))

    def test_both_crossing_allowances_reach_the_slope(self):
        a = dict(f=16e6, coarse=5e-12, plate=0.2)
        other = dict(f=16.024e6, coarse=12e-12, plate=0.23)
        low, high = b.slope_range(a, other)
        error = sum(2 * r["coarse"] * r["f"] ** 2 / b.CYCLES for r in (a, other))
        self.assertLessEqual(low, (24000 - error) / 0.03)
        self.assertGreaterEqual(high, (24000 + error) / 0.03)
        for step in (0.0, b.CYCLES / a["f"]):
            with self.assertRaisesRegex(ValueError, "crossing"):
                b.slope_range(a, dict(other, coarse=step))

    def test_equal_plates_must_agree_within_crossing_uncertainty(self):
        self.single(f=(16e6, 16e6 + 200), plate=(0.1843685, 0.1843685))
        with self.assertRaisesRegex(ValueError, "equal plate"):
            self.single(f=(16e6, 16e6 / 1.001), plate=(0.1843685, 0.1843685))

    def test_both_starts_must_swing_before_interpolating_or_grading(self):
        for name in (self.NAME, "tt-typ-typ-088x02-1.20-+025", "tt-typ-typ-088x01-1.20-+025"):
            for index in (0, 1, -1):
                for change in (dict(swing=False), dict(highs=[0.9] * b.CYCLES)):
                    runs = unit(name, lambda c: 16e6)
                    runs[index].update(change)
                    with self.subTest(unit=name, index=index), self.assertRaisesRegex(ValueError, "swing"):
                        b.results(name, runs, FLAT)

    def test_grid_requires_all_twenty_extrema_pairs_and_times(self):
        name = "tt-typ-typ-088x01-1.20-+025"
        for key in ("lows", "highs", "low_times", "high_times", "rises"):
            runs = unit(name, lambda c: 16e6)
            runs[1][key].pop()
            with self.subTest(key=key), self.assertRaises(ValueError):
                b.results(name, runs, FLAT)
        runs = unit(name, lambda c: 16e6)
        runs[1]["high_times"][3] = runs[1]["rises"][4]
        with self.assertRaisesRegex(ValueError, "swing"):
            b.results(name, runs, FLAT)
        compact = [dict(b.rounded(r, False), swing=True) for r in unit(name, lambda c: 16e6)]
        with self.assertRaisesRegex(ValueError, "swing"):
            b.results(name, compact, FLAT)

    def test_grid_collection_retains_every_cycle_by_default(self):
        name = "tt-typ-typ-088x01-1.20-+025"
        runs = unit(name, lambda c: 16e6)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(b, "stream", return_value=("", "d", "s")), \
                mock.patch.object(b, "read_unit", return_value=runs):
            path = Path(tmp) / "grid.jsonl.xz"
            (Path(tmp) / "request.json").write_text(json.dumps(dict(decks=[dict(id=name)])))
            b.collect(Path(tmp), path, extrema=False)
            b.results(name, b.load_runs(path)[name]["runs"], FLAT)

    def test_every_measurement_must_be_finite(self):
        name = "tt-typ-typ-088x01-1.20-+025"
        for key in ("plate", "coarse", "x0", "rises", "lows", "high_times", "wave"):
            for bad in (math.nan, math.inf):
                runs = [run(88, 16e6, 0.25, wave=True), run(88, 16e6, 0.28, b.KICK)]
                if key == "wave":
                    runs[0]["wave"][3] = (runs[0]["wave"][3][0], bad)
                elif isinstance(runs[0][key], list):
                    runs[0][key][3] = bad
                else:
                    runs[0][key] = bad
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    b.results(name, runs, FLAT)

    def test_failed_swing_survives_the_archive(self):
        raw = run(88, 16e6, 0.25, vdd=1.08, low=0.108004)
        self.assertFalse(b.swings(raw, 1.08))
        kept = dict(b.rounded(raw, extrema=True), swing=b.swings(raw, 1.08))
        self.assertEqual(kept["lows"][0], 0.108)
        self.assertFalse(b.swings(kept, 1.08))

    def test_weak_cycle_and_extremum_of_another_cycle_lose_swing(self):
        self.assertFalse(b.swings(run(1, 16e6, 0.2, low=0.13), 1.2))
        stray = run(1, 16e6, 0.2)
        stray["low_times"][3] = stray["rises"][3] - 1e-12
        self.assertFalse(b.swings(stray, 1.2))


class Selection(unittest.TestCase):
    def test_clear_winner_and_near_tie(self):
        nearest, possible = b.candidates(calibration(lambda c: 16e6 - 3e4 * (c - 90.1)))
        self.assertEqual((set(nearest.values()), possible[b.core.CORNERS[0]]), ({90}, [90]))
        nearest, possible = b.candidates(calibration(lambda c: 16e6 - 3e4 * (c - 90.52)))
        self.assertEqual((set(nearest.values()), possible[b.core.CORNERS[0]]), ({91}, [90, 91]))

    def test_every_code_is_needed(self):
        rows = calibration()
        rows.popitem()
        with self.assertRaises(ValueError):
            b.candidates(rows)

    def test_tight_repeats_must_agree_and_can_only_narrow_intervals(self):
        corner = b.core.CORNERS[0]
        a, other = [h.point_id(corner, c, 1.2, 25) for c in (90, 91)]
        original = calibration()
        original[other] = dict(f_hz=15.998e6, f_low=15.996e6, f_high=16e6, swing=True)
        self.assertEqual(b.candidates(original)[1][corner], [90, 91])
        good = dict(f_hz=16e6, f_low=16e6 - 9, f_high=16e6 + 9, swing=True)
        second = dict(f_hz=15.997e6, f_low=15.995e6, f_high=15.998e6, swing=True)
        _, possible, combined = b.selection(original, {a: good, other: second})
        self.assertEqual(possible[corner], [90])
        self.assertEqual(combined[other]["f_low"], original[other]["f_low"])
        self.assertEqual(combined[a], good)
        # This grid interval agrees with the loose run alone.
        grid = {a: dict(f_hz=16.001e6, f_low=16.0005e6, f_high=16.0015e6, swing=True)}
        b.check_trim(grid, possible, original)
        with self.assertRaisesRegex(ValueError, "disjoint"):
            b.check_trim(grid, possible, combined)
        for repeats in ({a: good}, {a: good, other: dict(second, swing=False)},
                        {a: good, other: dict(second, f_low=math.nan)},
                        {a: dict(second, f_high=15.9975e6), other: good}):
            with self.assertRaises(ValueError):
                b.selection(original, repeats)


class Grade(unittest.TestCase):
    CODES = {corner: [90] for corner in b.core.CORNERS}
    CAL = calibration()
    TIE = ("tt", "typ", "typ")

    def rows(self, error=0.0, swing=True, codes=None, **kw):
        """`kw` gives one code its own error, as c91=0.02."""
        rows = {}
        for c, possible in (codes or self.CODES).items():
            for n in possible:
                f = 16e6 * (1 + kw.get(f"c{n}", error))
                for v in h.VDDS:
                    for t in h.TEMPS:
                        name = h.point_id(c, n, v, t)
                        rows[name] = dict(id=name, f_hz=f, f_low=f - 2e3, f_high=f + 2e3, swing=swing)
                trim = h.point_id(c, n, 1.2, 25)
                rows[trim] = dict(id=trim, f_hz=16e6, f_low=16e6 - 2e3, f_high=16e6 + 2e3, swing=swing)
        return rows

    def verdicts(self, rows, codes=None, complete=True):
        out = b.grade(rows, codes or self.CODES, self.CAL if complete else None)
        return [x["verdict"] for x in out["bounds"].values()]

    def test_verdicts(self):
        self.assertEqual(self.verdicts(self.rows(0.01)), ["PASS", "PASS"])
        self.assertEqual(self.verdicts(self.rows(0.02)), ["PASS", "FAIL"])
        self.assertEqual(self.verdicts(self.rows(0.02499)), ["unresolved", "FAIL"])
        self.assertEqual(self.verdicts(self.rows(-0.03)), ["FAIL", "FAIL"])

    def test_missing_points_and_weak_swing_prevent_a_pass(self):
        rows = self.rows()
        rows.popitem()
        self.assertEqual(self.verdicts(rows), ["unresolved", "unresolved"])
        self.assertEqual(self.verdicts(self.rows(swing=False)), ["FAIL", "FAIL"])

    def test_disjoint_trim_point_is_rejected_even_inside_both_limits(self):
        rows = self.rows()
        name = h.point_id(self.TIE, 90, 1.2, 25)
        rows[name].update(f_hz=16.16e6, f_low=16.156e6, f_high=16.164e6)
        with self.assertRaisesRegex(ValueError, "disjoint"):
            self.verdicts(rows)
        rows[name].update(f_hz=16.004e6, f_low=16.002e6, f_high=16.006e6)
        self.assertEqual(self.verdicts(rows), ["PASS", "PASS"])

    def test_both_limits_include_exact_endpoints(self):
        rows = self.rows()
        name = h.point_id(self.TIE, 90, 1.2, 0)
        for bound, offset in (("0.025", 400000), ("0.012", 192000)):
            for sign in (-1, 1):
                edge = h.F_TARGET + sign * offset
                for start, end, expected in ((-8000, 0, "PASS"), (0, 8000, "unresolved"), (1, 8000, "FAIL")):
                    low, high = sorted((edge + sign * start, edge + sign * end))
                    rows[name].update(f_hz=(low + high) / 2, f_low=low, f_high=high)
                    with self.subTest(low=low, high=high):
                        self.assertEqual(b.screen(rows, self.TIE, 90)["bounds"][bound]["verdict"], expected)

    def test_only_a_complete_resolved_selection_can_pass(self):
        tie, end = dict(self.CODES), dict(self.CODES)
        tie[self.TIE], end[self.TIE] = [90, 91], [255]
        for codes in ({self.TIE: [90]}, {self.TIE: [90, 91]}, tie, end):
            with self.subTest(codes=codes.get(self.TIE), corners=len(codes)):
                self.assertEqual(self.verdicts(self.rows(codes=codes), codes, complete=False), ["unresolved"] * 2)
                with self.assertRaisesRegex(ValueError, "disagree"):
                    self.verdicts(self.rows(codes=codes), codes)
        self.assertEqual(self.verdicts(self.rows(), complete=False), ["unresolved"] * 2)
        self.assertEqual(b.screen(self.rows(), self.TIE, 90)["bounds"]["0.012"]["verdict"], "PASS")
        for codes, extra in ((tie, 91), (end, 255)):
            cal = self.CAL.copy()
            c90 = h.point_id(self.TIE, 90, 1.2, 25)
            cal[h.point_id(self.TIE, extra, 1.2, 25)] = cal[c90]
            if extra == 255:
                cal[c90] = cal[h.point_id(self.TIE, 89, 1.2, 25)]
            out = b.grade(self.rows(codes=codes), codes, cal)
            self.assertEqual([v["verdict"] for v in out["bounds"].values()], ["unresolved"] * 2)

    def test_a_corner_fails_only_if_every_possible_code_fails(self):
        codes = dict(self.CODES)
        codes[self.TIE] = [90, 91]
        rows = self.rows(codes=codes, c91=0.02)
        stretch = b.grade(rows, codes)["bounds"]["0.012"]
        self.assertEqual((stretch["verdict"], stretch["corners_failed"], stretch["corners_failed_at_some_codes"]),
                         ("unresolved", [], ["tt-typ-typ"]))
        unmeasured = {k: v for k, v in rows.items() if "-090-" not in k}
        self.assertEqual(b.grade(unmeasured, {self.TIE: [90, 91]})["bounds"]["0.012"]["verdict"], "unresolved")
        both = b.grade(self.rows(0.02, codes=codes), codes)["bounds"]["0.012"]
        self.assertEqual((both["verdict"], len(both["corners_failed"])), ("FAIL", 45))

    def test_invalid_intervals_are_refused(self):
        for change in (dict(f_hz=math.nan), dict(f_low=math.nan), dict(f_high=math.inf), dict(f_low=17e6)):
            rows = self.rows()
            next(iter(rows.values())).update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.verdicts(rows)


class Identity(unittest.TestCase):
    CORE = h.BASE_CORE.read_text()
    CURVES = {(mos, temp): FLAT for mos in b.MOS for temp in h.TEMPS}
    UNIT = (("tt", "typ", "typ"), [83], 1.2, 25)

    def collected(self, text=None, change=lambda d: d, **kw):
        return {name: dict(deck_sha256=h.collector.sha(change(deck).encode()))
                for name, deck in b.entries(text or self.CORE, [self.UNIT], self.CURVES, 0.25, **kw)}

    def test_second_start_is_a_kick_above_the_first(self):
        deck = next(b.entries(self.CORE, [self.UNIT], self.CURVES, 0.25))[1]
        starts = [line for line in deck.splitlines() if line.startswith("let x = ")]
        self.assertEqual(starts[-1], f"let x = x + {b.KICK:g}")
        self.assertEqual(len(starts), 3)

    def test_only_the_planned_deck_is_accepted(self):
        def check(units, planned=(self.UNIT,), **kw):
            return b.check_decks(units, planned, self.CORE, self.CURVES, 0.25, **kw)
        check(self.collected())
        check(self.collected(change=b.tighten), tight=True)
        check(self.collected(fixed_kick=False), fixed_kick=False)
        other = self.CORE + "* another core\n"
        for units in (self.collected(other), self.collected(change=b.tighten),
                      self.collected(fixed_kick=False), {n: dict(deck_sha256="0" * 64) for n in self.collected()}):
            with self.assertRaisesRegex(ValueError, "another deck"):
                check(units)
        with self.assertRaisesRegex(ValueError, "not a unit"):
            check(self.collected(), planned=())

    def test_reselect_from_evidence_and_refuse_another_circuit_or_edited_codes(self):
        same = b.identity(self.CORE, self.CURVES, 0.25)
        original = calibration()
        table, possible, _ = b.selection(original)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "codes.json"
            data = dict(identity=same, codes=table, calibration=b.evidence(original), repeats=None)
            b.save(path, data)
            self.assertEqual(b.read_codes(path, same), (possible, original))
            for other in (b.identity(self.CORE + "*\n", self.CURVES, 0.25), b.identity(self.CORE, self.CURVES, 0.17)):
                with self.assertRaises(ValueError):
                    b.read_codes(path, other)
            for edited in (dict(nearest=20, possible=[90]), dict(nearest=90, possible=[90, 91])):
                b.save(path, dict(data, codes={**table, "tt-typ-typ": edited}))
                with self.assertRaisesRegex(ValueError, "disagree"):
                    b.read_codes(path, same)
            data["calibration"].popitem()
            b.save(path, data)
            with self.assertRaisesRegex(ValueError, "no calibration"):
                b.read_codes(path, same)
            b.save(path, dict(identity=same, codes=table))
            with self.assertRaisesRegex(ValueError, "missing calibration"):
                b.read_codes(path, same)


class Record(unittest.TestCase):
    def test_summary_replays(self):
        replay = RECORD / "replay.py"
        done = subprocess.run([sys.executable, str(replay)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        summary = json.loads((RECORD / "summary.json").read_text())
        revised = summary["revised"]
        # The old fixed 5 ppm on the slope incorrectly ruled out code 97.
        self.assertEqual(revised["codes"]["ss-bcs-wcs"], dict(nearest=96, possible=[96, 97]))
        self.assertEqual(revised["grid"]["missing"], 24)
        self.assertNotIn("ss-bcs-wcs", revised["grid"]["bounds"]["0.012"]["corners_failed"])
        self.assertEqual(len(summary["local_supplement"]["points"]), 24)
        self.assertEqual(summary["local_supplement"]["bounds"]["0.012"]["verdict"], "FAIL")


if __name__ == "__main__":
    unittest.main()
