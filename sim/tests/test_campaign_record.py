"""Regression cases for the all-codes campaign record (#48)."""

import copy
import json
import subprocess
import sys
import unittest

from tests.test_held_code import HELD, load_held_script

RECORD = HELD / "records/20270102-093500-campaign"
replay = load_held_script(RECORD / "replay.py")
b = replay.b


def row(f, half=5e3):
    return dict(f_hz=f, f_low=f - half, f_high=f + half, swing=True)


class TrimChecks(unittest.TestCase):
    FULL, BARE = ("tt", "typ", "typ"), ("sf", "typ", "bcs")  # with and without a calibration
    CODES = {FULL: [84], BARE: [109]}
    A, B = (b.h.point_id(c, k[0], 1.2, 25) for c, k in CODES.items())

    def check(self, grid=None, repeats=None):
        return replay.check_trims({self.A: row(15.980e6)}, {self.A: row(15.981e6), self.B: row(16.016e6)} | (repeats or {}),
                                  {self.A: row(15.980e6), self.B: row(16.0155e6)} | (grid or {}), self.CODES)

    def test_agreeing_trim_points_are_counted_by_what_checked_them(self):
        self.assertEqual(self.check(), dict(repeats_against_calibration=1, grid_against_calibration=1,
                                            repeats_against_grid=[self.B], unchecked=[]))

    def test_grid_trim_point_must_agree_with_calibration_and_repeat(self):
        # 15.972 MHz agrees with the loose calibration alone, 15.996 MHz with neither.
        for f in (15.972e6, 15.996e6):
            with self.assertRaisesRegex(ValueError, f"{self.A.replace('+', '.')}: disjoint"):
                self.check(grid={self.A: row(f, 3.5e3)})

    def test_repeat_must_agree_with_calibration_or_with_the_grid_in_its_place(self):
        for name in (self.A, self.B):
            with self.assertRaisesRegex(ValueError, f"{name.replace('+', '.')}: disjoint"):
                self.check(repeats={name: row(16.05e6)})


class FleetReport(unittest.TestCase):
    PLANNED = [(("tt", "typ", "typ"), [84], vdd, 25) for vdd in b.h.VDDS]
    NAMES = [b.unit_id(*unit) for unit in PLANNED]
    UNITS = {n: dict(unit=n, deck_sha256="d" + n, stdout_sha256="o" + n) for n in NAMES[:2]}
    REPORT = dict(decks=3, units=[dict(id=n, deck_sha256="d" + n, stdout_sha256="o" + n, status="pass", exit_code=0,
                                       timed_out=False, diagnostics=[],
                                       worker_pdk=b.h.collector.WORKER_PDK["stamp_sha256"]) for n in NAMES[:2]])

    def test_missing_decks_are_named(self):
        self.assertEqual(replay.check_fleet("grid", self.REPORT, self.UNITS, self.PLANNED),
                         dict(decks=3, returned=2, missing=self.NAMES[2:]))

    def test_a_unit_needs_its_own_successful_result_on_the_pinned_pdk(self):
        for change in (dict(status="fail"), dict(exit_code=1), dict(timed_out=True), dict(diagnostics=["x"]),
                       dict(worker_pdk="0" * 64), dict(worker_pdk=None), dict(deck_sha256="x"),
                       dict(stdout_sha256="x"), dict(id=self.NAMES[2]), dict(id=self.NAMES[0])):
            report = copy.deepcopy(self.REPORT)
            report["units"][1].update(change)
            with self.subTest(change), self.assertRaises(ValueError):
                replay.check_fleet("grid", report, self.UNITS, self.PLANNED)

    def test_report_and_archive_hold_the_same_units(self):
        for report, units in ((dict(self.REPORT, units=self.REPORT["units"][:1]), self.UNITS),
                              (self.REPORT, {self.NAMES[0]: self.UNITS[self.NAMES[0]]}),
                              (dict(self.REPORT, decks=2), self.UNITS)):
            with self.assertRaises(ValueError):
                replay.check_fleet("grid", report, units, self.PLANNED)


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

    def test_fleet_results_cover_every_archived_unit(self):
        fleet = json.loads((RECORD / "summary.json").read_text())["revised"]["fleet"]
        self.assertEqual({k: (v["decks"], v["returned"], len(v["missing"])) for k, v in fleet.items()},
                         dict(calibration=(720, 672, 48), grid=(1488, 1488, 0), ties=(17, 17, 0)))
        self.assertTrue(all(name.startswith("sf-typ-") for name in fleet["calibration"]["missing"]))

    def test_tight_repeats_agree_with_the_calibration_and_do_not_resolve_a_pair(self):
        s = json.loads((RECORD / "summary.json").read_text())["revised"]
        self.assertEqual((s["repeats"]["points"], s["repeats"]["compared"]), (34, 34))
        checks = s["trim_checks"]
        self.assertEqual((checks["repeats_against_calibration"], checks["grid_against_calibration"]), (32, 58))
        self.assertEqual(checks["repeats_against_grid"], ["sf-typ-bcs-109-1.20-+025", "sf-typ-bcs-110-1.20-+025"])
        self.assertEqual(checks["unchecked"], ["sf-typ-typ-083-1.20-+025", "sf-typ-wcs-063-1.20-+025"])
        self.assertTrue(0 < s["repeats"]["ppm"]["min"] <= s["repeats"]["ppm"]["max"] < 100)


if __name__ == "__main__":
    unittest.main()
