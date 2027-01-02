"""Charge-balance measurement: plate equilibrium, interval, selection and grade."""
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_held_code import HELD, h, load_held_script

b = load_held_script(HELD / "balance.py", held_code=h)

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
    def rows(self, f):
        return {b.h.point_id(corner, c, 1.2, 25): dict(f_hz=f(c), f_low=f(c) - 2e3, f_high=f(c) + 2e3, swing=True)
                for corner in b.core.CORNERS for c in range(b.core.CODES)}

    def test_clear_winner_and_near_tie(self):
        nearest, possible = b.candidates(self.rows(lambda c: 16e6 - 3e4 * (c - 90.1)))
        self.assertEqual((set(nearest.values()), possible[b.core.CORNERS[0]]), ({90}, [90]))
        nearest, possible = b.candidates(self.rows(lambda c: 16e6 - 3e4 * (c - 90.52)))
        self.assertEqual((set(nearest.values()), possible[b.core.CORNERS[0]]), ({91}, [90, 91]))

    def test_every_code_is_needed(self):
        rows = self.rows(lambda c: 16e6 - 3e4 * (c - 90.1))
        rows.popitem()
        with self.assertRaises(ValueError):
            b.candidates(rows)


    def test_a_tie_is_not_broken_by_a_weak_or_missing_repeat(self):
        corner = b.core.CORNERS[0]
        good = dict(f_hz=16e6, f_low=16e6 - 9, f_high=16e6 + 9, swing=True)
        other = dict(f_hz=15.97e6, f_low=15.97e6 - 9, f_high=15.97e6 + 9, swing=True)
        names = [h.point_id(corner, c, 1.2, 25) for c in (90, 91)]
        args = {corner: 91}, {corner: [90, 91]}
        self.assertEqual(b.break_ties(dict(zip(names, (good, other))), *args), ({corner: 90}, {corner: [90]}))
        for repeats in ({names[0]: good}, {names[0]: good, names[1]: dict(other, swing=False)},
                        {names[0]: good, names[1]: dict(other, f_low=math.nan)}):
            with self.assertRaises(ValueError):
                b.break_ties(repeats, *args)


class Grade(unittest.TestCase):
    CODES = {corner: [90] for corner in b.core.CORNERS}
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
        return rows

    def verdicts(self, rows, codes=None, complete=True):
        return [x["verdict"] for x in b.grade(rows, codes or self.CODES, complete)["bounds"].values()]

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

    def test_only_a_complete_resolved_selection_can_pass(self):
        tie, end = dict(self.CODES), dict(self.CODES)
        tie[self.TIE], end[self.TIE] = [90, 91], [255]
        for codes in ({self.TIE: [90]}, {self.TIE: [90, 91]}, tie, end):
            with self.subTest(codes=codes.get(self.TIE), corners=len(codes)):
                self.assertEqual(self.verdicts(self.rows(codes=codes), codes), ["unresolved"] * 2)
        self.assertEqual(self.verdicts(self.rows(), complete=False), ["unresolved"] * 2)
        self.assertEqual(b.screen(self.rows(), self.TIE, 90)["bounds"]["0.012"]["verdict"], "PASS")

    def test_a_corner_fails_only_if_every_possible_code_fails(self):
        codes = dict(self.CODES)
        codes[self.TIE] = [90, 91]
        rows = self.rows(codes=codes, c91=0.02)
        stretch = b.grade(rows, codes, True)["bounds"]["0.012"]
        self.assertEqual((stretch["verdict"], stretch["corners_failed"], stretch["corners_failed_at_some_codes"]),
                         ("unresolved", [], ["tt-typ-typ"]))
        unmeasured = {k: v for k, v in rows.items() if "-090-" not in k}
        self.assertEqual(b.grade(unmeasured, {self.TIE: [90, 91]}, True)["bounds"]["0.012"]["verdict"], "unresolved")
        both = b.grade(self.rows(0.02, codes=codes), codes, True)["bounds"]["0.012"]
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

    def test_codes_of_another_circuit_are_refused(self):
        same = b.identity(self.CORE, self.CURVES, 0.25)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "codes.json"
            path.write_text(json.dumps(dict(identity=same, codes={"tt-typ-typ": dict(nearest=83, possible=[83])})))
            self.assertEqual(b.read_codes(path, same), {("tt", "typ", "typ"): [83]})
            for other in (b.identity(self.CORE + "*\n", self.CURVES, 0.25), b.identity(self.CORE, self.CURVES, 0.17)):
                with self.assertRaises(ValueError):
                    b.read_codes(path, other)


class Record(unittest.TestCase):
    def test_summary_replays(self):
        replay = HELD / "records/20270102-070000-balance/replay.py"
        done = subprocess.run([sys.executable, str(replay)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
