"""Boundary cases for the 0006 waveform measurements."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Each experiment has its own analyze.py. Load this CLI in its script context
# without replacing the core-period-split analyzer in the test process.
INTEGRATED = Path(__file__).resolve().parents[1] / "enable-startup" / "integrated"
with patch.dict(sys.modules), patch.object(sys, "path", [str(INTEGRATED), *sys.path]):
    sys.modules.pop("analyze", None)
    import record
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

    def test_a_late_stall_with_enable_high_fails_the_segment(self):
        def run(last_high):
            w = grade.Wave.__new__(grade.Wave)
            w.t = [k * 1e-9 for k in range(2001)]
            w.sig = {"v(out)": [int(k < last_high and k % 60 >= 30) for k in range(2001)]}
            return grade.segment(w, 1, 0, w.t[-1])

        self.assertTrue(run(2001)["pass"])
        stalled = run(1650)  # over six periods without a rising edge
        self.assertFalse(stalled["starts"])
        self.assertFalse(stalled["pass"])


class Collecting(unittest.TestCase):
    """collect() on a synthetic standby_typ report and executed corner deck."""

    def collect(self, *, edit=lambda deck: deck, backend="local", version="0.3.0",
                worker="0.3.0", fleet=None, vout=1e-6):
        rq = bench.rq
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            lines = [f".lib x {s}" for s in ("mos_tt", "res_typ", "cap_typ")]
            lines += [".temp 27", ".options gmin=1e-15 abstol=1e-15",
                      *[m["spice"] for m in rq.standby_windows()],
                      "alterparam vdd_val=1.2", f"tran {rq.STANDBY_ANALYSIS}"]
            (work / "corner.cir").write_text(edit("\n".join(lines) + "\n"))
            values = [{"name": f"idd_w{k}", "value": -1e-8} for k in range(rq.WINDOWS)]
            values += [{"name": f"vout_w{k}", "value": vout} for k in range(rq.WINDOWS)]
            env = {"netlist_closure": [{"sha256": grade.sha(record.DUT)},
                                       {"sha256": grade.sha(record.HERE / "standby.spice")}],
                   "backend": {"resolved": backend}, "engine": "ngspice",
                   "engine_version": "47"}
            if backend == "batch":
                job = {"worker_environment": {"pdk": {"stamp_scope": "executed",
                                                      "install": {"version": worker}}}}
                env["remote"] = {"fleet": fleet if fleet is not None else [job]}
            corner = {"process": "tt-typ-typ", "temperature_c": 27,
                      "params": {"vdd_val": 1.2}, "status": "pass", "engine_exit_code": 0,
                      "artifacts": {"deck": str(work / "corner.cir")},
                      "measurements": values}
            (work / "standby_typ.report.json").write_text(json.dumps({
                "environment": env, "corners": [corner],
                "provenance": {"pdk": {"version": f"fetched:{version}"}, "klt_version": "x"}}))
            rows, _, problems = record.collect(work)
        return rows[0]["pass"], [p for p in problems if "missing report" not in p]

    def test_pinned_standby_run_is_credited_on_both_backends(self):
        for backend in ("local", "batch"):
            self.assertEqual(self.collect(backend=backend), (True, []))

    def test_shortened_run_with_active_mode_windows_is_rejected(self):
        def shorten(deck):
            deck = deck.replace(bench.rq.STANDBY_ANALYSIS, "1n 9e-07 0 0.5u")
            return "\n".join(line.split(" from=")[0] + " from=6e-07 to=8e-07"
                             if line.startswith(".meas") else line
                             for line in deck.splitlines())

        with self.assertRaisesRegex(ValueError, "tran lines differ"):
            self.collect(edit=shorten)

    def test_each_standby_setting_is_checked(self):
        for old, new in (("from=0.000101101", "from=6e-07"),
                         ("abstol=1e-15", "abstol=1e-12"),
                         (".temp 27", ".temp 27\n.options reltol=0.1"),
                         ("vdd_val=1.2", "vdd_val=1.08")):
            with self.subTest(new=new), self.assertRaisesRegex(ValueError, "record 0006"):
                self.collect(edit=lambda deck: deck.replace(old, new, 1))

    def test_record_0006_standby_windows(self):
        self.assertEqual((bench.rq.WINDOWS, bench.rq.WINDOW), (9, 100e-6))
        self.assertEqual(bench.rq.standby_windows()[0]["spice"].split()[-2:],
                         ["from=0.000101101", "to=0.000201101"])

    def test_output_high_in_a_settled_window_fails(self):
        passed, problems = self.collect(vout=1.2)
        self.assertFalse(passed)
        self.assertTrue(problems)

    def test_unpinned_executed_pdk_is_not_credited(self):
        for case in ({"version": "0.4.0"},
                     {"backend": "batch", "version": "0.4.0", "worker": "0.4.0"},
                     {"backend": "batch", "worker": None},
                     {"backend": "batch", "fleet": [None]}):
            with self.subTest(**case):
                passed, problems = self.collect(**case)
                self.assertFalse(passed)
                self.assertIn("PDK", problems[0])


if __name__ == "__main__":
    unittest.main()
