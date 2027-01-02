"""Charge-balance measurement: plate equilibrium, interval, selection and grade."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sim/held-code"))
import balance as b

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


class Grade(unittest.TestCase):
    CODES = {("tt", "typ", "typ"): [90], ("ss", "wcs", "wcs"): [29, 30]}

    def rows(self, error=0.0, swing=True):
        return {b.h.point_id(c, n, v, t): dict(f_hz=16e6 * (1 + error), f_low=16e6 * (1 + error) - 2e3,
                                               f_high=16e6 * (1 + error) + 2e3, swing=swing)
                for c, codes in self.CODES.items() for n in codes for v in b.h.VDDS for t in b.h.TEMPS}

    def verdicts(self, rows):
        return [x["verdict"] for x in b.grade(rows, self.CODES)["bounds"].values()]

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


if __name__ == "__main__":
    unittest.main()
