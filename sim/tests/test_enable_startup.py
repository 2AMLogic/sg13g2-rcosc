"""Boundary cases for the 0006 waveform measurements."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# Each experiment has its own analyze.py. Load this CLI in its script context
# without replacing the core-period-split analyzer in the test process.
INTEGRATED = Path(__file__).resolve().parents[1] / "enable-startup" / "integrated"
with patch.dict(sys.modules), patch.object(sys, "path", [str(INTEGRATED), *sys.path]):
    sys.modules.pop("analyze", None)
    from record import bench, grade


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

    def test_ten_good_cycles_must_follow_the_end_of_startup(self):
        def settles(good_count):
            # Five slow cycles followed by a sequence with a settled 50 ns period.
            w = grade.Wave.__new__(grade.Wave)
            ticks = [0]
            values = [0]
            for length in [70] * 5 + [50] * good_count:
                start = ticks[-1] + 1
                ticks.extend((start, start + length // 2 - 1, start + length // 2,
                              start + length - 1))
                values.extend((1, 1, 0, 0))
            ticks.append(ticks[-1] + 1)
            values.append(1)
            w.t = [k * 1e-9 for k in ticks]
            w.sig = {"v(out)": values}
            return grade.segment(w, 1, 0, w.t[-1])["starts"]

        self.assertFalse(settles(10))
        self.assertTrue(settles(11))

    def test_phase_offsets_are_relative_to_each_restart(self):
        lengths = [b - (a + bench.rq.T_LOW) for a, b in zip(bench.SHORT, bench.SHORT[1:])]
        for elapsed, offset_ns in zip(lengths, (16, 32, 48)):
            self.assertAlmostEqual((elapsed - 1.5e-6) * 1e9, offset_ns)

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
