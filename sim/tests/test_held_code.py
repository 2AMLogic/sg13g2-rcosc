"""Regression cases for the held-code calibration, transient collector and C5 grade."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
# Both the period-split and trim-bank benches have a script called analyze.py.
# Reproduce this CLI's import path without changing the rest of discovery.
with mock.patch.dict(sys.modules), mock.patch.object(sys, "path", [str(HERE / "held-code"), *sys.path]):
    sys.modules.pop("analyze", None)
    sys.modules.pop("make_requests", None)
    import held_code as h


def measured(hz=h.F_TARGET):
    dt = 1 / hz
    row = dict(delay_us=4, endtime=12e-6, early_rises=124, late_rises=61, idd=-90e-6)
    row.update({f"early{i}": 4.01e-6 + i * dt for i in (0, 10, 20)})
    row.update({f"rise{i}": 8.01e-6 + i * dt for i in range(21)})
    row.update(intervals(row))
    for i in range(20):
        row.update({f"lo{i}": 0.0, f"hi{i}": 1.32})
    return row


def intervals(row):
    return {f"dt{n}": row[f"{p}{i+10}"] - row[f"{p}{i}"]
            for n, (p, i) in enumerate(product(("early", "rise"), (0, 10)))}


def transcript(row, complete=True):
    header = "HELD_WINDOW {delay_us} {endtime} {early_rises} {late_rises}".format(**row)
    names = h.FIELDS if complete else h.COMPARED
    return "\n".join([header, *(f"{k} = {row[k]}" for k in names),
                      "HELD_DONE" if complete else ""]) + "\n"


class HeldCodeGrading(unittest.TestCase):
    def setUp(self):
        self.codes = dict.fromkeys(h.core.CORNERS, 61)
        row = measured()
        self.grid = [dict(row, id=h.point_id(c, 61, v, t))
                     for c, v, t in product(h.core.CORNERS, h.VDDS, h.TEMPS)]

    def test_requires_45_interior_codes_and_1080_unique_points(self):
        self.assertTrue(h.grade(self.grid, self.codes)["bounds"]["0.012"]["pass"])
        with self.assertRaisesRegex(ValueError, "45 joint corners"):
            h.grade(self.grid[:24], {h.core.CORNERS[0]: 61})
        for bad in (0, 255, True, 61.5, "61"):
            codes = self.codes.copy()
            codes[h.core.CORNERS[0]] = bad
            with self.assertRaisesRegex(ValueError, "interior"):
                h.grade(self.grid, codes)
        for bad_grid in (self.grid[:-1], [self.grid[0], *self.grid[:-1]]):
            with self.assertRaisesRegex(ValueError, "1080 distinct"):
                h.grade(bad_grid, self.codes)

    def test_weak_silent_unsettled_and_frequency_failures_count_once(self):
        # Both a weak cycle and an out-of-bound frequency at the same point.
        self.grid[0].update(measured(15e6), hi17=0.80)
        self.grid[24] = dict(id=self.grid[24]["id"], delay_us=64, endtime=132e-6,
                             early_rises=0, late_rises=0)
        self.grid[25] = dict(self.grid[24], id=self.grid[25]["id"], early_rises=8, late_rises=4)
        self.grid[48].update(delay_us=64, endtime=132e-6, early0=64.1e-6,
                             early10=64.8e-6, early20=65.5e-6,
                             rise0=128.1e-6, rise10=128.7e-6, rise20=129.3e-6)
        self.grid[48].update(intervals(self.grid[48]))
        self.grid[-1].update(measured(15.7e6))
        result = h.grade(self.grid, self.codes)
        wide, tight = (result["bounds"][s] for s in ("0.025", "0.012"))
        self.assertFalse(wide["pass"])
        self.assertEqual((wide["failing_points"], tight["failing_points"]), (4, 5))
        self.assertEqual((wide["corners_with_a_failure"], tight["corners_with_a_failure"]), (3, 4))
        self.assertEqual({p["reason"] for p in tight["failures"]},
                         {"swing_below_10_90", "no_oscillation", "insufficient_cycles", "unsettled", "frequency"})
        self.assertEqual(result["extremes"]["min"]["id"], self.grid[-1]["id"])
        silent = [dict(self.grid[24], id=r["id"]) for r in self.grid]
        result = h.grade(silent, self.codes)
        self.assertIsNone(result["extremes"])
        self.assertEqual(result["bounds"]["0.025"]["failing_points"], 1080)

    def test_rejects_nonfinite_disordered_and_out_of_window_data(self):
        for edits in (dict(rise1="nan"), dict(lo3="-inf"), dict(rise11=8.1e-6),
                      dict(early0=1e-7), dict(endtime=6e-6)):
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                h.assess(dict(measured(), **edits), 1.2)

    def test_selection_is_exhaustive_and_breaks_ties_by_code(self):
        # The two best codes deliberately violate a monotonic-bracket assumption.
        far, nearest = measured(15e6), measured()
        rows = [dict(nearest if n in (39, 201) else far, id=h.point_id(c, n, 1.2, 25))
                for c in h.core.CORNERS for n in reversed(range(256))]
        self.assertEqual(set(h.select_codes(rows).values()), {39})
        with self.assertRaisesRegex(ValueError, "11520 distinct"):
            h.select_codes(rows[1:])
        rows[0].update(nearest, hi3=0.7)
        with self.assertRaisesRegex(ValueError, "does not qualify"):
            h.select_codes(rows)


class HeldCodeCollector(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.w = Path(tmp.name)
        self.name = "tt-typ-typ-061-1.20-+025"
        self.unit = self.w / "out" / self.name
        self.unit.mkdir(parents=True)
        filename = self.name + ".spice"
        data = b"example\nforeach delay 4 8 16 32 64\n"
        for parent in (self.w, self.unit):
            (parent / filename).write_bytes(data)
        self.result = dict(id=self.name, status="pass", deck_sha256=h.collector.sha(data),
                           timed_out=False, exit_code=0, missing_outputs=[])
        self.write_unit(self.result)
        (self.w / "request.json").write_text(json.dumps({"decks": [{"id": self.name, "deck": filename}]}))
        (self.w / "report.json").write_text(json.dumps(dict(engine="ngspice", status="pass",
                                                             passed=1, unit_count=1, units=[self.result])))
        (self.unit / "stdout.bin").write_text(transcript(measured()))
        (self.unit / "stderr.bin").write_bytes(b"")
        self.csv = self.w / "rows.csv"

    def write_unit(self, result):
        (self.unit / "unit.json").write_text(json.dumps({"result": result}))

    def test_worker_status_diagnostics_and_executed_deck_are_mandatory(self):
        h.collect(self.w, self.csv)
        self.assertEqual(h.assess(h.read(self.csv)[0], 1.2), "settled")
        for edits in (dict(status="error"), dict(exit_code=1), dict(timed_out=True),
                      dict(missing_outputs=["out"]), dict(deck_sha256="stale")):
            self.write_unit(dict(self.result, **edits))
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                h.collect(self.w, self.csv)
        self.write_unit(self.result)
        (self.unit / "stderr.bin").write_text("Fatal: failed analysis\n")
        with self.assertRaisesRegex(ValueError, "diagnostic"):
            h.collect(self.w, self.csv)
        (self.unit / "stderr.bin").write_bytes(b"")
        executed = self.unit / (self.name + ".spice")
        executed.write_text("different")
        with self.assertRaisesRegex(ValueError, "deck hash mismatch"):
            h.collect(self.w, self.csv)
        executed.unlink()
        with self.assertRaises(FileNotFoundError):
            h.collect(self.w, self.csv)

    def test_rejects_truncated_nonfinite_and_prematurely_graded_runs(self):
        good = transcript(measured())
        first = measured()
        first["early20"] += 50e-9
        first.update(intervals(first))
        for log in (good.replace("HELD_DONE", ""), good + good,
                    good.replace("lo11 = 0.0", "lo11 = nan"), good.replace("rise7 =", "rise6 ="),
                    transcript(first), transcript(first, complete=False),
                    good.replace("dt2 =", "gone ="),
                    transcript(dict(measured(), dt2=measured()["dt2"] * 1.001)),
                    "HELD_WINDOW 4 1.2e-5 0 0\n"):
            with self.assertRaises(ValueError):
                h.read_windows(log)


    def test_longer_run_must_reach_its_requested_horizon_or_qualify(self):
        delays = h.settling.delay_schedule(128)
        log = "".join(f"HELD_WINDOW {d} {(2*d+4)*1e-6} 0 0\n" for d in delays)
        row = h.read_windows(log, delays)
        self.assertEqual(h.assess(row, 1.2), "no_oscillation")
        with self.assertRaises(ValueError):
            h.read_windows(log.rsplit("HELD_WINDOW ", 1)[0], delays)
        for invalid in (0, 32, 65):
            with self.assertRaises(ValueError):
                h.settling.delay_schedule(invalid)


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class NgspiceWindow(unittest.TestCase):
    def simulate(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "wave.spice"
            deck.write_text("window regression\nVdd vdd 0 1.2\n" + source +
                            "\nRload out 0 1k\n.control\n" + h.settling.measurements(1.2, "1n")
                            + "quit\n.endc\n.end\n")
            p = subprocess.run(["ngspice", "-b", deck.name], cwd=tmp, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            self.assertNotIn("error", p.stderr.lower(), p.stderr)
            return h.read_windows(p.stdout)

    def test_quiet_output_reaches_last_attempt_without_missing_measure_errors(self):
        row = self.simulate("Vsig out 0 0")
        self.assertEqual(h.assess(row, 1.2), "no_oscillation")
        self.assertEqual(row["delay_us"], h.settling.DELAYS_US[-1])

    def test_switch_to_a_new_period_forces_extension_and_checks_a_single_weak_cycle(self):
        # Earlier and later halves separately agree on the first attempt. Their
        # periods across the 7 us transition disagree. The later run has one
        # weak peak at 16.55 us inside the graded window.
        row = self.simulate("Va a 0 PULSE(0 1.2 1n 1n 1n 20n 50n)\n"
                            "Vb b 0 PULSE(0 1.2 5n 1n 1n 25n 60n)\n"
                            "Bsig out 0 V=(time < 7u ? v(a) : v(b)) * "
                            "(time > 16.53u && time < 16.60u ? 0.8 : 1)")
        self.assertEqual(row["delay_us"], 8)
        self.assertAlmostEqual(h.frequency(row) / 1e6, 1 / 0.06, places=7)
        self.assertEqual(h.assess(row, 1.2), "swing_below_10_90")


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class NgspiceCutoff(unittest.TestCase):
    def test_deck_and_collector_agree_on_both_sides_of_the_tolerance(self):
        # The period steps from 62.5 ns at 7 us, between the first two windows.
        # ngspice stores 625.01249 ns as 625.0125 ns, so the middle case is under
        # 20 ppm from the printed crossings and over it from the stored values.
        for period, delay in (("62.50124n", 4), ("62.501249n", 8), ("62.50126n", 8)):
            deck = ("cutoff\nVdd vdd 0 1.2\nRdd vdd 0 1k\n"
                    "Va a 0 PULSE(0 1.2 1n 1n 1n 20n 62.5n)\n"
                    f"Vb b 0 PULSE(0 1.2 5n 1n 1n 20n {period})\n"
                    "Bsig out 0 V=time < 7u ? v(a) : v(b)\nRout out 0 1k\n.control\n"
                    + h.settling.measurements(1.2, "0.1n", (4, 8)) + "quit\n.endc\n.end\n")
            with self.subTest(period=period), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "cut.spice").write_text(deck)
                p = subprocess.run(["ngspice", "-b", "cut.spice"], cwd=tmp, text=True,
                                   capture_output=True, check=True, timeout=600)
                row = h.read_windows(p.stdout, (4, 8))
                self.assertEqual((row["delay_us"], h.window_status(row)), (delay, "settled"))


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class NgspiceLateWindow(unittest.TestCase):
    def test_periodic_source_passes_late_in_a_long_transient(self):
        # ngspice stores a WHEN result to about seven digits. After 64 us that
        # rounding alone exceeds the settling tolerance.
        deck = ("late window\nVdd vdd 0 1.2\nRdd vdd 0 1k\n"
                "Vout out 0 PULSE(0 1.2 0 1n 1n 30.25n 62.5137n)\nRout out 0 1k\n.control\n"
                + h.settling.measurements(1.2, "0.1n", (64,)) + "quit\n.endc\n.end\n")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "late.spice").write_text(deck)
            p = subprocess.run(["ngspice", "-b", "late.spice"], cwd=tmp, text=True,
                               capture_output=True, check=True, timeout=600)
        self.assertIn("\nHELD_DONE\n", p.stdout, p.stdout[-2000:])
