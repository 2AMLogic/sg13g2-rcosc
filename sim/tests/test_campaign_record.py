"""Regression cases for the all-codes campaign record (#48)."""

import json
import subprocess
import sys
import unittest

from tests.test_held_code import HELD

RECORD = HELD / "records/20270102-093500-campaign"


class Record(unittest.TestCase):
    def test_summary_replays(self):
        done = subprocess.run([sys.executable, str(RECORD / "replay.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_every_candidate_of_the_window_is_held_on_the_fleet(self):
        s = json.loads((RECORD / "summary.json").read_text())["revised"]
        grid = s["grid"]
        self.assertEqual((grid["points"], grid["missing"], grid["swing_not_verified"]), (1488, 0, 0))
        self.assertEqual(len(s["held"]), 62)
        self.assertEqual(grid["bounds"]["0.025"]["verdict"], "unresolved")
        self.assertEqual((grid["bounds"]["0.025"]["misses"], grid["bounds"]["0.025"]["straddling"]), (0, 0))
        # Every point of every candidate is inside the target, uncertainty included.
        self.assertGreater(grid["lowest_edge"]["error_low"], -0.025)
        self.assertLess(grid["highest_edge"]["error_high"], 0.025)
        self.assertEqual(grid["min"]["id"], "ff-wcs-wcs-035-1.08-+125")
        self.assertEqual(grid["max"]["id"], "fs-bcs-bcs-155-1.08-+125")
        self.assertEqual(grid["bounds"]["0.012"]["verdict"], "FAIL")
        # ss/bcs/wcs code 97 was a local check before; its fleet points miss at both codes.
        self.assertIn("ss-bcs-wcs", grid["bounds"]["0.012"]["corners_failed"])

    def test_calibration_confirms_the_window_where_it_completed(self):
        s = json.loads((RECORD / "summary.json").read_text())["revised"]
        self.assertEqual((s["calibration_decks"], s["calibration"]["points"]), (672, 10752))
        self.assertEqual(len(s["nearest_over_all_codes"]), 42)
        self.assertEqual(s["calibration_incomplete"], ["sf-typ-typ", "sf-typ-bcs", "sf-typ-wcs"])
        self.assertTrue(s["calibration"]["swing"] and s["calibration"]["monotone"])
        self.assertTrue(s["window_confirmed"])
        self.assertEqual(len(s["open_after_calibration"]), 16)
        self.assertEqual(len(s["open_by_window"]), 17)
        window = json.loads((RECORD / "window-codes-revised.json").read_text())
        for corner, row in s["codes"].items():
            self.assertEqual(row["possible"], window[corner])
            self.assertIn(row["nearest"], row["possible"])
            self.assertTrue(1 <= row["nearest"] <= 254)

    def test_tight_repeats_agree_with_the_calibration_and_do_not_resolve_a_pair(self):
        s = json.loads((RECORD / "summary.json").read_text())["revised"]
        self.assertEqual((s["repeats"]["points"], s["repeats"]["compared"]), (34, 34))
        self.assertTrue(0 < s["repeats"]["ppm"]["min"] <= s["repeats"]["ppm"]["max"] < 100)


if __name__ == "__main__":
    unittest.main()
