"""Regression cases for the schematic held-code verdict and the baseline campaign (#48)."""

import json
import subprocess
import sys
import unittest

from tests.test_held_code import HELD, h, load_held_script
from tests.test_order import b, o

RECORD = HELD / "records/20270102-150000-verdict"
replay = load_held_script(RECORD / "replay.py", balance=b, held_code=h, order=o)


class Matched(unittest.TestCase):
    UNITS = {"a": dict(deck_sha256="d", stdout_sha256="o")}

    def report(self, **change):
        row = dict(id="a", deck_sha256="d", stdout_sha256="o", status="pass", exit_code=0, timed_out=False,
                   diagnostics=[], worker_pdk=replay.STAMP)
        return dict(decks=2, units=[dict(row, **change)])

    def test_missing_decks_are_named(self):
        self.assertEqual(replay.matched("x", self.report(), self.UNITS, ["a", "b"]), dict(decks=2, returned=1, missing=["b"], failed={}))

    def test_a_unit_needs_its_own_successful_result(self):
        for change in (dict(status="fail"), dict(exit_code=1), dict(timed_out=True), dict(diagnostics=["x"]), dict(id="b"),
                       dict(worker_pdk=None), dict(deck_sha256="x"), dict(stdout_sha256="x")):
            with self.subTest(change), self.assertRaises(ValueError):
                replay.matched("x", self.report(**change), self.UNITS, ["a", "b"])

    def test_only_a_run_declared_local_may_lack_the_worker_stamp(self):
        replay.matched("x", self.report(worker_pdk=None), self.UNITS, ["a", "b"], local=True)
        with self.assertRaises(ValueError):
            replay.matched("x", self.report(), self.UNITS, ["a", "b"], local=True)


class Record(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((RECORD / "summary.json").read_text())
        cls.new, cls.old = cls.summary["revised"], cls.summary["baseline"]

    def test_summary_replays(self):
        done = subprocess.run([sys.executable, str(RECORD / "replay.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_graded_core_is_the_committed_one(self):
        self.assertEqual((RECORD / "core-revised.spice").read_text(), (HELD.parents[1] / "design/rcosc_core.spice").read_text())

    def test_present_core_passes_the_target_and_fails_the_stretch(self):
        grid = self.new["grid"]
        self.assertEqual((grid["points"], grid["missing"], grid["swing_not_verified"], grid["pass_blocked_by"]), (1080, 0, 0, []))
        self.assertEqual({k: v["verdict"] for k, v in grid["bounds"].items()}, {"0.025": "PASS", "0.012": "FAIL"})
        self.assertEqual(len(grid["bounds"]["0.012"]["corners_failed"]), 28)
        self.assertEqual((grid["min"]["id"], grid["max"]["id"]), ("ff-wcs-wcs-035-1.08-+125", "fs-bcs-bcs-156-1.08-+125"))
        self.assertGreater(grid["lowest_edge"]["error_low"], -0.025)
        self.assertLess(grid["highest_edge"]["error_high"], 0.025)

    def test_one_interior_code_at_every_corner(self):
        self.assertEqual(len(self.new["codes"]), 45)
        for corner, row in self.new["codes"].items():
            self.assertEqual(len(row["codes"]), 1, corner)
            self.assertTrue(1 <= row["codes"][0] <= 254)
            self.assertLessEqual(set(row["codes"]), set(row["before"]))
            if "lead_ppm" in row:
                self.assertGreater(row["lead_ppm"], row["half_sum_ppm"], corner)

    def test_baseline_fails_the_target_at_every_corner(self):
        grid = self.old["grid"]
        self.assertEqual(grid["missing"], 0)
        self.assertEqual(grid["bounds"]["0.025"]["verdict"], "FAIL")
        self.assertEqual(len(grid["bounds"]["0.025"]["corners_failed"]), 45)

    def test_releases_agree_with_the_grid_within_the_solver_allowance(self):
        found = self.new["checks"]["releases"]
        self.assertEqual(len(found), 7)
        for point, r in found.items():
            self.assertLess(abs(r["moved_minus_grid_ppm"]), 100, point)
            self.assertTrue(r["moved_inside_grid_interval"], point)

    def test_cells_support_the_plate_allowance(self):
        cells = self.new["checks"]["cells"]
        self.assertEqual(len(cells), 10)
        for name in ("tt-+025", "ff-+025", "fs-+025", "sf-+025", "ss-+025", "ff--040"):
            for side in cells[name].values():
                self.assertLess(abs(side["last_mv"]), 1, name)
        for run in self.new["checks"]["cold_ss"].values():  # towards equilibrium, within a factor of two of the static curve's rate
            self.assertLess(run["moved_uv"] * run["first_mv"], 0)
            self.assertTrue(0.5 < run["moved_uv"] / run["expected_uv"] < 1.2)


if __name__ == "__main__":
    unittest.main()
