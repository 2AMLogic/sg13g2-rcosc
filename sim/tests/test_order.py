"""Finer measurements that order two codes the calibration leaves open (#48)."""
import unittest

from tests.test_balance import FLAT, b, h, unit
from tests.test_held_code import HELD, load_held_script

o = load_held_script(HELD / "order.py", balance=b, held_code=h)
CORE = (HELD.parents[1] / "design/rcosc_core.spice").read_text()
CORNER = ("tt", "typ", "typ")
NAME = b.unit_id(CORNER, [84], 1.2, 25)


def row(f, half=5e3, **kw):
    return dict(f_hz=f, f_low=f - half, f_high=f + half, swing=True, **kw)


def long_run(f, plate, coarse=2e-12):
    return dict(windows=[dict(t=0, f=f + 99, plate=plate + 0.1), dict(t=1, f=f, plate=plate)], long_coarse=coarse)


class Fine(unittest.TestCase):
    def measured(self, plate=0.25, **kwargs):
        """Equilibrium is 0.2 V. The second start lies 30 mV below the first."""
        far, near = unit(NAME, lambda c: 16e6, plate=plate)
        near.update(plate=plate - b.KICK, rises=[b.START_US * 1e-6 + 1e-9 + k / (16e6 - 3e5 * b.KICK) for k in range(b.CYCLES + 1)])
        return o.fine_row(NAME, [far, near], FLAT, **kwargs)

    def test_frequency_is_moved_along_the_slope_to_equilibrium(self):
        for plate in (0.23, 0.25):
            self.assertAlmostEqual(self.measured(plate)["f_hz"], 16e6 + 3e5 * (0.2 - plate), delta=150)

    def test_correction_share_is_additional_to_slope_spread_on_both_sides(self):
        # Moving both starts leaves the measured slope and crossing errors fixed.
        # Remove the solver and slope-spread changes before testing the growth.
        for kwargs, share in (({}, 0.20), ({"slope_share": 0.07}, 0.07)):
            zero = self.measured(0.23, **kwargs)
            half = zero["f_high"] - zero["f_hz"]
            self.assertGreater(half, o.SOLVER * 16e6 + 3e5 * o.PLATE_V)
            for plate in (0.21, 0.25):
                with self.subTest(plate=plate, share=share):
                    r = self.measured(plate, **kwargs)
                    high = r["hz_per_v"] + r["hz_per_v_half"]
                    growth = o.SOLVER * (r["f_hz"] - zero["f_hz"]) + 0.02 * r["hz_per_v_half"]
                    for edge in ("f_low", "f_high"):
                        extra = abs(r[edge] - r["f_hz"]) - half - growth
                        self.assertAlmostEqual(extra, share * high * 0.02, places=4)

    def test_second_start_aims_at_equilibrium_with_the_named_settings(self):
        for name, (options, step) in o.LEVELS.items():
            deck = o.fine_deck(CORE, CORNER, 84, 1.2, 25, 0.19, name)
            self.assertIn(f".option {options}\n", deck)
            self.assertEqual(deck.count(f"\ntran {step} $&const.stop 0 {step}\n"), 2)
            self.assertEqual(deck.count("let x = 0.19000 - offset\n"), 2)
            self.assertEqual(deck, h.signed(deck))

    def test_second_pass_keeps_only_open_corners_and_starts_from_their_equilibrium(self):
        other = ("ff", "typ", "bcs")
        rows = {h.point_id(c, k, 1.2, 25): row(f, plate_eq=eq) for c, k, f, eq in (
            (CORNER, 83, 16.02e6, 0.19), (CORNER, 84, 15.995e6, 0.19), (other, 112, 16.019e6, 0.178), (other, 113, 15.981e6, 0.178))}
        self.assertEqual(o.second_pass(rows, {CORNER: [83, 84], other: [112, 113]}), ({other: [112, 113]}, {other: 0.178}))


class TwoSided(unittest.TestCase):
    def test_step_is_measured_again_after_the_long_transient(self):
        deck = o.near_deck(CORE, CORNER, 84, 1.2, 25, 0.19, -0.01, 40)
        setup, long = deck.split("tran 0.05n 40u 0 0.05n\n")
        self.assertIn("print coarse\n", setup)
        self.assertNotIn("long_coarse", setup)
        self.assertIn(b.crossing_step("0.6", "long_coarse"), long)
        self.assertEqual(deck, h.signed(deck))

    def test_setup_step_cannot_bound_the_last_window(self):
        windows = "".join(f"a{k} = 1e-6\nb{k} = 2.25e-6\np{k} = 2.5e-7\n"
                          for k in range(len(b.release_windows(40)))) + "BALANCE_DONE\n"

        def read(step):
            return o.read_check("near-below-test", "coarse = 1e-12\n" + step + windows, 40)

        for step in ("", "long_coarse = 0\n", "long_coarse = nan\n", "long_coarse = 6e-11\n",
                     "long_coarse = 2e-12\nlong_coarse = 3e-12\n"):
            with self.subTest(step=step), self.assertRaisesRegex(ValueError, "long_coarse"):
                read(step)
        got = o.near_row(read("long_coarse = 2e-12\n"), read("long_coarse = 9e-12\n"))
        half = b.crossing_hz(dict(f=16e6, coarse=9e-12)) + o.SOLVER * 16e6
        self.assertAlmostEqual(got["f_low"], 16e6 - half)
        self.assertAlmostEqual(got["f_high"], 16e6 + half)
        self.assertNotIn("long_coarse", o.read_check("rel-test", windows, 40))

    def test_interval_spans_both_ends_and_their_allowances(self):
        got = o.near_row(long_run(16e6, 0.1776), long_run(16.001e6, 0.1778))
        self.assertLess(got["f_low"], 16e6 - o.SOLVER * 16e6)
        self.assertGreater(got["f_high"], 16.001e6 + o.SOLVER * 16e6)
        self.assertLess(got["f_high"] - got["f_low"], 1e3 + 2 * 16e6 * (o.SOLVER + 5e-6))

    def test_runs_that_crossed_are_refused(self):
        with self.assertRaisesRegex(ValueError, "from below ended above"):
            o.near_row(long_run(16e6, 0.179), long_run(16e6, 0.177))


class Refine(unittest.TestCase):
    NAME = h.point_id(CORNER, 84, 1.2, 25)

    def test_a_finer_interval_narrows_and_keeps_the_rest(self):
        calibration = {self.NAME: row(16e6), "other": row(15e6)}
        got = o.refine(calibration, {self.NAME: row(16.001e6, 1e3)})
        self.assertEqual((got[self.NAME]["f_low"], got[self.NAME]["f_high"]), (16e6, 16.002e6))
        self.assertEqual(got["other"], calibration["other"])

    def test_a_disjoint_interval_is_refused(self):
        with self.assertRaisesRegex(ValueError, "disjoint"):
            o.refine({self.NAME: row(16e6)}, {self.NAME: row(16.02e6, 1e3)})


if __name__ == "__main__":
    unittest.main()
