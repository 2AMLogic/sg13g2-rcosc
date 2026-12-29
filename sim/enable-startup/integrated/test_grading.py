"""Boundary cases for the 0006 waveform measurements."""
import unittest

from record import grade


class Grading(unittest.TestCase):
    def test_duty_counts_only_cycles_wholly_inside_the_window(self):
        w = grade.Wave.__new__(grade.Wave)
        w.t = [k * 1e-8 for k in range(130)]
        w.sig = {"v(out)": [int(k % 10 < 5) for k in range(130)]}
        # Crossings are half-way between samples. The first straddling rise
        # is at 195 ns, before the window starts at 199 ns.
        result = grade.duty(w, 1, 1.199e-6)
        self.assertEqual(result["cycles"], 9)
        for value in result["per_cycle_pct"]:
            self.assertAlmostEqual(value, 50)

    def test_partial_excursions_with_no_midpoint_crossing(self):
        values = [0, 0.2, 0, 0.3, 1, 0.8, 1, 0.2, 0]
        self.assertEqual(grade.partial_swings(values, 1, 0, len(values)), 2)

    def test_early_regular_cycles_with_a_late_stall_fail_the_ramp(self):
        w = grade.Wave.__new__(grade.Wave)
        w.t = [k * 5e-9 for k in range(2601)]
        w.sig = {"v(out)": [int(k < 2540 and k % 10 < 5) for k in range(2601)],
                 "v(pbias)": [0.7] * len(w.t), "v(nbias)": [0.4] * len(w.t)}
        self.assertFalse(grade.grade_ramp(w, 1)["oscillates"])


if __name__ == "__main__":
    unittest.main()
