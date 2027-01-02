"""Regression cases for the schematic held-code verdict and the baseline campaign (#48)."""

import contextlib
import io
import json
import lzma
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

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

    def test_repeated_id_cannot_hide_a_failed_result_or_another_deck(self):
        report = self.report()
        report["units"].insert(0, dict(report["units"][0], status="fail"))
        with self.assertRaisesRegex(ValueError, "repeats"):
            replay.matched("x", report, self.UNITS, ["a", "b"])
        with self.assertRaisesRegex(ValueError, "repeats"):
            replay.matched("x", dict(self.report(), failed={"a": "fail"}), self.UNITS, ["a", "b"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fine.jsonl.xz"
            with lzma.open(path, "wt") as stream:
                for digest in ("other", "d"):
                    stream.write(json.dumps(dict(unit="a", deck_sha256=digest, runs=[])) + "\n")
            with self.assertRaisesRegex(ValueError, "twice"):
                replay.fine_results(path, "", {}, {}, 0.25, self.report())

    def test_a_unit_needs_its_own_successful_result(self):
        for change in (dict(status="fail"), dict(exit_code=1), dict(timed_out=True), dict(diagnostics=["x"]), dict(id="b"),
                       dict(worker_pdk=None), dict(deck_sha256="x"), dict(stdout_sha256="x")):
            with self.subTest(change), self.assertRaises(ValueError):
                replay.matched("x", self.report(**change), self.UNITS, ["a", "b"])

    def test_only_a_run_declared_local_may_lack_the_worker_stamp(self):
        replay.matched("x", self.report(worker_pdk=None), self.UNITS, ["a", "b"], local=True)
        with self.assertRaises(ValueError):
            replay.matched("x", self.report(), self.UNITS, ["a", "b"], local=True)


class CorrectionChecks(unittest.TestCase):
    def setUp(self):
        self.pairs = {p: dict(below=dict(first_mv=-4, last_mv=-0.4, last_hz=16e6 - 55),
                              above=dict(first_mv=8, last_mv=-0.2, last_hz=16e6 + 20)) for p in replay.NEAR_IDS}
        self.rows = {level: {p: dict(f_raw=16e6 + 1000, f_hz=16e6, slope_share=0.07)
                             for p in replay.NEAR_IDS} for level in o.LEVELS}

    def test_worst_raw_end_must_fit_with_headroom_at_both_tolerances(self):
        point = replay.NEAR_IDS[-1]
        got = replay.check_corrections(self.pairs, self.rows, self.rows)
        self.assertEqual(got[point], {"first": 0.055, "second": 0.055})
        self.rows["ultra"][point]["f_hz"] += 2
        with self.assertRaisesRegex(ValueError, "correction allowance"):
            replay.check_corrections(self.pairs, self.rows, self.rows)

    def test_no_reduction_without_converging_runs_from_both_sides(self):
        pair = self.pairs[replay.NEAR_IDS[0]]
        for change in ({"last_mv": 1.1}, {"first_mv": -2}, {"first_mv": 0.25, "last_mv": 0.5}):
            with self.subTest(change), self.assertRaisesRegex(ValueError, "two-sided"):
                pair["above"] = dict(last_hz=16e6, last_mv=0, first_mv=2) | change
                replay.check_corrections(self.pairs, self.rows, self.rows)
        del pair["above"]
        with self.assertRaisesRegex(ValueError, "two-sided"):
            replay.check_corrections(self.pairs, self.rows, self.rows)

    def test_original_fleet_transcript_has_windows_but_no_long_step(self):
        name = "near-below-ff-typ-bcs-113-1.20-+025"
        with tarfile.open(RECORD / "checks-revised.tar.xz") as archive:
            log = archive.extractfile(f"out/{name}/stdout.bin").read().decode()
        self.assertEqual(len(b.read_release(log, 40)), 11)
        self.assertIn("coarse =", log)
        with self.assertRaisesRegex(ValueError, "long_coarse"):
            o.read_check(name, log, 40)


class Record(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads((RECORD / "summary.json").read_text())
        cls.new, cls.old = cls.summary["revised"], cls.summary["baseline"]

    def test_summary_replays(self):
        done = subprocess.run([sys.executable, str(RECORD / "replay.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_published_tables_match_the_replayed_intervals(self):
        tables = load_held_script(RECORD / "tables.py")
        record = (RECORD / "record.md").read_text()
        for render in (tables.corner_table, tables.order_table, tables.timing_table, tables.terms_table):
            with self.subTest(table=render.__name__), contextlib.redirect_stdout(io.StringIO()) as output:
                render(self.summary)
                self.assertIn(output.getvalue().strip(), record)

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
        for core in (self.new, self.old):
            self.assertEqual(len(core["codes"]), 45)
            self.assertEqual(len(core["grid"]["held"]), 45)
            for corner, row in core["codes"].items():
                self.assertEqual(row["codes"], [core["nearest"][corner]], corner)
                code = core["nearest"][corner]
                self.assertTrue(1 <= code <= 254)
                self.assertIn(code, row["before"])
                self.assertIn(f"{corner}-{code:03}", core["grid"]["held"])
                if "lead_ppm" in row:
                    self.assertGreater(row["lead_ppm"], row["half_sum_ppm"], corner)

    def test_baseline_fails_the_target_at_every_corner(self):
        grid = self.old["grid"]
        self.assertEqual((grid["points"], grid["missing"], grid["swing_not_verified"], grid["pass_blocked_by"]), (1080, 0, 0, []))
        self.assertEqual((grid["min"]["id"], grid["max"]["id"]), ("ff-wcs-typ-086-1.08--040", "ff-wcs-bcs-112-1.32-+125"))
        for grade in grid["bounds"].values():
            self.assertEqual(grade["verdict"], "FAIL")
            self.assertEqual(len(grade["corners_failed"]), 45)
        repeats = {c for c, row in self.old["codes"].items() if "retarget" in row.get("fine", {})}
        self.assertEqual(repeats, {"tt-typ-bcs", "tt-bcs-bcs", "ff-typ-bcs", "ff-bcs-typ",
                                   "ff-wcs-bcs", "fs-typ-wcs", "fs-wcs-bcs", "sf-typ-typ"})
        self.assertEqual(self.old["solver"]["retarget"]["points"], 16)

    def test_long_run_steps_set_the_two_sided_intervals(self):
        for core, corner, codes in ((self.new, "ff-typ-bcs", [112, 113]), (self.old, "tt-bcs-bcs", [160, 161])):
            distances = {}
            for code in codes:
                point = f"{corner}-{code:03}-1.20-+025"
                pair = core["checks"]["timing"][point]
                row = core["two_sided"][point]
                allowance = max(b.crossing_hz(dict(f=r["last_hz"], coarse=r["long_step_ps"] * 1e-12))
                                + o.SOLVER * r["last_hz"] for r in pair.values())
                low, high = sorted(r["last_hz"] for r in pair.values())
                self.assertAlmostEqual(row["f_low"], low - allowance)
                self.assertAlmostEqual(row["f_high"], high + allowance)
                distances[code] = h.target_distance((row["f_low"], row["f_high"]))
            self.assertLess(distances[codes[0]][1], distances[codes[1]][0])
            self.assertEqual(core["nearest"][corner], codes[0])

    def test_only_the_validated_mos_corners_use_the_measured_share(self):
        self.assertEqual(set(self.new["two_sided"]), {"ff-typ-bcs-112-1.20-+025", "ff-typ-bcs-113-1.20-+025"})
        self.assertEqual(set(self.new["checks"]["correction_ratios"]), set(replay.NEAR_IDS))
        for core in (self.new, self.old):
            for corner, row in core["codes"].items():
                if len(row["before"]) == 1:
                    continue
                expected = 0.07 if core is self.new and corner.startswith(("ff-", "fs-")) else 0.20
                for run in row["fine"].values():
                    self.assertEqual(run["slope_share"], expected, corner)
                    self.assertEqual(len(run["offset_mv"]), 2)
                    self.assertEqual(len(run["correction_ppm"]), 2)

    def test_local_starts_check_the_sensitive_pairs_with_negligible_correction(self):
        checks = self.new["checks"]["offset"]
        for mos, codes, winner in (("ff", [127, 128], 128), ("fs", [124, 125], 125)):
            intervals = {}
            pair = self.new["codes"][f"{mos}-bcs-typ"]["fine"]["first"]
            for code, correction in zip(codes, pair["correction_ppm"]):
                r = checks[f"{mos}-bcs-typ-{code}-1.20-+025"]
                self.assertLess(abs(r["offset_mv"]), 0.04)
                self.assertLess(abs(r["correction_ppm"]), 1)
                self.assertLess(abs(r["fleet_minus_raw_ppm"] / correction), 0.07)
                intervals[code] = r["f_low"], r["f_high"]
            self.assertEqual(h.nearest_candidates(intervals), [winner])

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
