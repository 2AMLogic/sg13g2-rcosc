"""Regression cases for the held-code calibration, steady-state bisection and C5 grade."""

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


VDD = {"1.08": 1.08, "1.20": 1.2, "1.32": 1.32}


def run(hz=h.F_TARGET, x=-0.3, drift=0.0, count=24):
    """One bisection run whose node average ends at x + 0.45 and moves by drift."""
    values = dict(x=x, count=count, early=x + 0.45 - drift, late=x + 0.45, period=20 / hz)
    for i in range(20):
        values.update({f"lo{i}": 0.0, f"hi{i}": 1.32})
    return values


def bracket(hz=h.F_TARGET, half=2e-5):
    return [run(hz * (1 - half), -0.31, 1e-3), run(hz * (1 + half), -0.30, -1e-3)]


def row(name, runs):
    code, vdd = h.parse_id(name)[1:3]
    result = h.steady.bound(runs, vdd, h.has_floating_node(code))
    return dict(id=name, evidence=json.dumps(runs),
                **{k: result.get(k, "") for k in h.FIELDS if k != "evidence"})


def transcript(runs):
    text = ""
    for k, values in enumerate(runs):
        text += f"STEADY_RUN {k} {values['x']} {values['count']}\n"
        if values["count"] >= 21:
            text += "".join(f"{n} = {values[n]!r}\n" for n in h.steady.VALUES)
    return text + "STEADY_DONE\n"


class HeldCodeGrading(unittest.TestCase):
    def setUp(self):
        self.codes = dict.fromkeys(h.core.CORNERS, 61)
        self.grid = [row(h.point_id(c, 61, v, t), bracket())
                     for c, v, t in product(h.core.CORNERS, h.VDDS, h.TEMPS)]

    def change(self, index, runs):
        self.grid[index] = row(self.grid[index]["id"], runs)

    def test_requires_45_interior_codes_and_1080_unique_points(self):
        self.assertTrue(h.grade(self.grid, self.codes)["bounds"]["0.012"]["pass"])
        with self.assertRaisesRegex(ValueError, "45 joint corners"):
            h.grade(self.grid[:24], {h.core.CORNERS[0]: 61})
        for bad in (0, 255, True, 61.5, "61"):
            codes = dict(self.codes, **{})
            codes[h.core.CORNERS[0]] = bad
            with self.assertRaisesRegex(ValueError, "interior"):
                h.grade(self.grid, codes)
        for bad_grid in (self.grid[:-1], [self.grid[0], *self.grid[:-1]]):
            with self.assertRaisesRegex(ValueError, "1080 distinct"):
                h.grade(bad_grid, self.codes)

    def test_unqualified_straddling_and_missed_points_all_prevent_a_pass(self):
        weak = bracket(15e6)
        weak[0]["hi17"] = 0.80
        self.change(0, weak)
        self.change(24, [run(count=0)])
        self.change(25, [run(drift=0.0), run(drift=-1e-3)])
        self.change(48, bracket(h.F_TARGET * 0.975, 1e-4))  # straddles -2.5 %
        self.change(-1, bracket(15.7e6))
        result = h.grade(self.grid, self.codes)
        wide, tight = (result["bounds"][s] for s in ("0.025", "0.012"))
        self.assertEqual((wide["failing_points"], wide["measured_misses"]), (4, 0))
        self.assertEqual((tight["failing_points"], tight["measured_misses"]), (5, 2))
        self.assertEqual(sorted(p["reason"] for p in wide["failures"]),
                         ["interval_straddles_bound", "no_oscillation",
                          "swing_below_10_90", "unbracketed"])

    def test_rows_must_agree_with_their_retained_runs(self):
        bad = dict(self.grid[0], f_low=h.F_TARGET)
        with self.assertRaisesRegex(ValueError, "disagrees"):
            h.assess(bad)
        inverted = [run(16e6, -0.30, 1e-3), run(15.9e6, -0.31, -1e-3)]
        with self.assertRaises(ValueError):
            h.steady.bound(inverted, 1.2)

    def test_selection_is_exhaustive_and_refuses_an_undecided_code(self):
        rows = [row(h.point_id(c, n, 1.2, 25), bracket(h.F_TARGET + (n - 60.4) * 2e4, 0))
                if n < 255 else dict(id=h.point_id(c, n, 1.2, 25))
                for c, n in product(h.core.CORNERS, range(h.core.CODES))]
        last = [dict(run(19.9e6), first=20 / 19.9e6)]
        for item in rows:
            if h.parse_id(item["id"])[1] == 255:
                result = h.steady.bound(last, 1.2, False)
                item.update(evidence=json.dumps(last),
                            **{k: result.get(k, "") for k in h.FIELDS if k != "evidence"})
        self.assertEqual(set(h.select_codes(rows).values()), {60})
        with self.assertRaisesRegex(ValueError, "distinct"):
            h.select_codes(rows[:-1])
        for n in (60, 61):
            rows[n] = row(rows[n]["id"], bracket(h.F_TARGET + (n - 60.5) * 2e4, 2e-3))
        with self.assertRaisesRegex(ValueError, "not resolved"):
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
        data = b"example\n"
        for parent in (self.w, self.unit):
            (parent / filename).write_bytes(data)
        self.result = dict(id=self.name, status="pass", deck_sha256=h.collector.sha(data),
                           timed_out=False, exit_code=0, missing_outputs=[])
        self.write_unit(self.result)
        (self.w / "request.json").write_text(json.dumps({"decks": [{"id": self.name, "deck": filename}]}))
        (self.w / "report.json").write_text(json.dumps(dict(engine="ngspice", status="pass",
                                                             passed=1, unit_count=1, units=[self.result])))
        (self.unit / "stdout.bin").write_text(transcript(bracket()))
        (self.unit / "stderr.bin").write_bytes(b"")
        self.csv = self.w / "rows.csv"

    def write_unit(self, result):
        (self.unit / "unit.json").write_text(json.dumps({"result": result}))

    def test_worker_status_diagnostics_and_executed_deck_are_mandatory(self):
        h.collect(self.w, self.csv)
        self.assertEqual(h.assess(h.read(self.csv)[0])[0], "converged")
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

    def test_rejects_truncated_nonfinite_and_out_of_sequence_transcripts(self):
        good = transcript(bracket())
        for log in (good.replace("STEADY_DONE", ""), good.replace("lo11 = 0.0", "lo11 = nan", 1),
                    good.replace("late =", "gone =", 1), good.replace("STEADY_RUN 1", "STEADY_RUN 3"),
                    "STEADY_DONE\n"):
            with self.assertRaises(ValueError):
                h.make_row(self.name, log)


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class NgspiceBisection(unittest.TestCase):
    """An ideal oscillator whose frequency follows a slowly leaking node."""

    REST, START, F0 = -0.34, -0.6, 16e6

    def bisect(self, tau, gain):
        deck = ("slow node\nVdd vdd 0 1.2\nRdd vdd 0 1k\n"
                f".param x0={self.START}\n.ic v(boff)={{x0}} v(phase)=0\n"
                f"Vrest rest 0 {self.REST}\nCb boff 0 1p\nRb boff rest {tau / 1e-12:g}\n"
                f"Bph 0 phase I={self.F0:g}*(1+{gain}*v(boff))\nCph phase 0 1\n"
                "Bsig out 0 V=min(max(0.6+3*sin(6.283185307179586*v(phase)),0),1.2)\n"
                "Rout out 0 1k\n.control\n" + h.steady.control(1.2, "1n") + "quit\n.endc\n.end\n")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "slow.spice").write_text(deck)
            p = subprocess.run(["ngspice", "-b", "slow.spice"], cwd=tmp, text=True,
                               capture_output=True, check=True, timeout=600)
        runs = h.steady.read_runs(p.stdout)
        return runs, h.steady.bound(runs, 1.2)

    def test_two_agreeing_early_windows_are_not_the_steady_state(self):
        # tau = 10 ms: windows a few us apart agree far inside 20 ppm while the
        # node is still 0.25 V, or 2500 ppm, from its rest voltage.
        runs, result = self.bisect(10e-3, 0.01)
        steady = self.F0 * (1 + 0.01 * self.REST)
        release = 20 / runs[0]["period"]
        self.assertGreater(steady / release - 1, 2e-3)
        self.assertLessEqual(result["f_low"], steady * (1 + 2e-6))
        self.assertGreaterEqual(result["f_high"], steady * (1 - 2e-6))
        self.assertEqual(result["status"], "too_wide")

    def test_converges_and_refuses_a_drift_too_slow_to_resolve(self):
        _, result = self.bisect(100e-6, 0.02)
        self.assertEqual(result["status"], "converged")
        steady = self.F0 * (1 + 0.02 * self.REST)
        self.assertLessEqual(result["f_low"], steady * (1 + 2e-6))
        self.assertGreaterEqual(result["f_high"], steady * (1 - 2e-6))
        _, result = self.bisect(1.0, 0.01)
        self.assertEqual(result["status"], "unbracketed")
        self.assertNotIn("f_low", result)


if __name__ == "__main__":
    unittest.main()
