"""Tests for sim/core-period-split: the log parser, the time-paired cycle
split, and the design/ build products (schematics, netlist) against their
generators."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
ROOT = SIM.parent
EXP = SIM / "core-period-split"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


analyze = _load("cps_analyze", EXP / "analyze.py")

NOMINAL = "extracted__tt_27c_1.20v"
FLEET_RUN = EXP / "klt" / "runs" / "20261228T213103Z-extracted"


def _full_cycles() -> dict[str, float]:
    v = {}
    for k in range(1, 17):
        t0 = k * 60.0e-9
        v.update({f"t_rr{k}": t0, f"t_h{k}": t0 + 28e-9, f"t_rf{k}": t0 + 30e-9,
                  f"t_l{k}": t0 + 57e-9})
    v.update(vtrip_h=0.79, vtrip_l=0.41, iq_avg=-5.8e-5, vh_dc=0.8, vl_dc=0.4, nb_dc=0.28,
             vcap_max=0.81, vcap_min=0.39)
    return v


def _make_record(run: Path, record: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(EXP / "make_record.py"), str(run), str(record),
                           "--title", "t", "--netlist-sha", "0", *extra], capture_output=True, text=True)


def _log(values: dict[str, float]) -> str:
    return "\n".join(f"{k} = {v:.6e}" for k, v in values.items())


class ParseAndSplit(unittest.TestCase):
    def test_parse_reads_meas_lines_and_ignores_the_rest(self):
        text = "Note: something\n t_rr8               =  4.48061e-07\niq_avg              =  -5.88323e-05 from=1 to=2\n"
        d = analyze.parse_log(text)
        self.assertEqual(d["t_rr8"], 4.48061e-07)
        self.assertEqual(d["iq_avg"], -5.88323e-05)

    def test_split_telescopes_to_the_cycle_period(self):
        # cycle 8: rise 448.0, h 477.4, fall 479.5, l 510.0, next rise 511.0 (ns)
        v = {}
        for k in range(1, 13):
            v[f"t_rr{k}"] = (k - 1) * 63.0e-9 + 448.0e-9 - 7 * 63.0e-9
        for k in range(1, 13):
            v[f"t_rf{k}"] = v[f"t_rr{k}"] + 31.5e-9
            v[f"t_h{k}"] = v[f"t_rr{k}"] + 29.4e-9
        # an extra l crossing during start-up shifts every l index by one
        v["t_l1"] = 2.9e-9
        for k in range(2, 14):
            v[f"t_l{k}"] = v[f"t_rr{k - 1}"] + 62.0e-9
        v.update(vtrip_h=0.79, vtrip_l=0.41, iq_avg=-5.8e-5, vh_dc=0.8, vl_dc=0.4, nb_dc=0.28,
                 vcap_max=0.81, vcap_min=0.39)
        r = analyze.split(v, 8)
        self.assertAlmostEqual(r["period_cycle_s"], 63.0e-9, places=15)
        self.assertAlmostEqual(r["t_rc_s"], 29.4e-9 + 30.5e-9, places=15)
        self.assertAlmostEqual(r["t_delay_s"], 2.1e-9 + 1.0e-9, places=15)
        self.assertAlmostEqual(r["residual_s"], 0.0, places=18)
        self.assertAlmostEqual(r["period_s"], 63.0e-9, places=15)

    def test_split_reports_missing_events_as_none(self):
        v = {f"t_rr{k}": k * 1e-9 for k in range(1, 4)}
        r = analyze.split(v, 1)
        self.assertIsNone(r["period_s"])

    def test_split_rejects_a_crossing_borrowed_from_the_next_cycle(self):
        v = {}
        for k in range(1, 13):
            t0 = k * 60.0e-9
            v.update({f"t_rr{k}": t0, f"t_h{k}": t0 + 28e-9, f"t_rf{k}": t0 + 30e-9,
                      f"t_l{k}": t0 + 57e-9})
        v.update(vtrip_h=0.79, vtrip_l=0.41, iq_avg=-5.8e-5, vh_dc=0.8, vl_dc=0.4, nb_dc=0.28,
                 vcap_max=0.81, vcap_min=0.39)
        self.assertIsNotNone(analyze.split(v, 8)["period_s"])
        for name in ("t_h8", "t_rf8", "t_l8"):
            broken = {k: x for k, x in v.items() if k != name}
            self.assertIsNone(analyze.split(broken, 8)["t_rc_s"], name)

    def test_split_does_not_let_a_later_rise_fill_a_missing_one(self):
        v = _full_cycles()
        self.assertAlmostEqual(analyze.split(v, 8)["period_s"], 60.0e-9, places=15)
        for k in range(8, 13):
            broken = {n: x for n, x in v.items() if n != f"t_rr{k}"}
            self.assertIsNone(analyze.split(broken, 8)["period_s"], k)
        # a rise outside the window does not matter
        del v["t_rr2"]
        self.assertAlmostEqual(analyze.split(v, 8)["period_s"], 60.0e-9, places=15)

    def test_split_requires_every_cycle_of_the_averaging_window(self):
        for name in ("t_h11", "t_rf10", "t_l9"):
            broken = {n: x for n, x in _full_cycles().items() if n != name}
            self.assertIsNone(analyze.split(broken, 8)["period_s"], name)

    def test_find_logs_reads_klt_units_and_flat_logs_only(self):
        with tempfile.TemporaryDirectory() as td:
            run = Path(td)
            (run / "base__tt_27c_1.20v").mkdir()
            (run / "base__tt_27c_1.20v" / "stdout.bin").write_text(_log({"t_rr8": 1e-7}))
            (run / "base__tt_27c_1.20v" / "stderr.bin").write_text("")
            (run / "refined__ss_-40c_1.08v.log").write_text("")
            (run / "README.md").write_text("")
            ids = sorted(i for i, _ in analyze.find_logs(run))
            self.assertEqual(ids, ["base__tt_27c_1.20v", "refined__ss_-40c_1.08v"])


class RecordCoverage(unittest.TestCase):
    """A record states what was collected out of what was asked for."""

    def test_an_uncollected_run_is_an_error(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            run.mkdir()
            (run / "batch-receipt.json").write_text(json.dumps({"deck_inputs": {NOMINAL: "0"}}))
            self.assertNotEqual(_make_record(run, record).returncode, 0)
            self.assertFalse(record.exists())

    def test_units_without_a_log_are_listed_as_not_collected(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            (run / NOMINAL).mkdir(parents=True)
            shutil.copy(FLEET_RUN / NOMINAL / "stdout.bin", run / NOMINAL / "stdout.bin")
            rc = _make_record(run, record, "--report", str(FLEET_RUN / "report.json"))
            self.assertEqual(rc.returncode, 0, rc.stderr)
            text = record.read_text()
            self.assertIn("partial (1 of 45 points characterized; 0 not simulated; 44 not collected)", text)
            self.assertIn("`extracted__ff_27c_1.20v`", text.split("## Not collected")[1])


class Testbench(unittest.TestCase):
    def test_trip_points_are_exported_into_the_transient_plot(self):
        steps = json.loads((EXP / "testbench" / "tb.json").read_text())["analyses"]
        after = steps[steps.index("setplot tran1") + 1:]
        self.assertIn("let vtrip_h = $vth", after)
        self.assertIn("let vtrip_l = $vtl", after)


class TimingNodeExtraction(unittest.TestCase):
    def test_every_timing_node_device_reaches_cap(self):
        text = (ROOT / "layout" / "timing_node" / "extract" / "timing_node.spice").read_text()
        cards = [l.split() for l in text.splitlines() if l[:2] in ("M$", "C$", "X$")]
        legs = {n for c in cards for n in c[1:] if n.startswith("cap__t")}
        # two comparator gates, the MIM top plate, the resistor end
        self.assertEqual(legs, {"cap__t0", "cap__t1", "cap__t2", "cap__t3"})
        cap_card = next(c for c in cards if c[0].startswith("C$"))
        self.assertIn("cap__t2", cap_card[1:3])


class DesignBuildProducts(unittest.TestCase):
    """The committed sheets are what gen_rcosc.py writes from SIZING."""

    def test_schematics_match_the_generator(self):
        gen = _load("gen_rcosc", ROOT / "design" / "gen_rcosc.py")
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            gen.CELLS = tmp / "cells"
            gen.DESIGN = tmp
            gen.main()
            for name in ("rcosc_core.sch", "rcosc_core.sym"):
                self.assertEqual((tmp / name).read_text(), (ROOT / "design" / name).read_text(), name)
            for cell in ("rcosc_bias", "rcosc_refdiv", "rcosc_cmp_n", "rcosc_cmp_p"):
                for ext in (".sch", ".sym"):
                    self.assertEqual((tmp / "cells" / f"{cell}{ext}").read_text(),
                                     (ROOT / "design" / "cells" / f"{cell}{ext}").read_text(), cell + ext)

    def test_committed_netlist_is_up_to_date_when_klt_is_installed(self):
        if not shutil.which("klt"):
            self.skipTest("klt not on PATH")
        rc = subprocess.run([str(ROOT / "design" / "netlist.sh"), "--check"], capture_output=True, text=True)
        self.assertEqual(rc.returncode, 0, rc.stderr)

    def test_core_has_no_ideal_parts(self):
        netlist = (ROOT / "design" / "rcosc_core.spice").read_text()
        body = [l for l in netlist.splitlines() if l and not l.startswith("*") and not l.startswith(".")]
        for line in body:
            self.assertTrue(line.startswith(("X", ".subckt", ".ends")), line)
        self.assertNotIn(".control", netlist)
        self.assertIn("XXRt drv cap 0 rppd w=0.5u l=78u", netlist)


if __name__ == "__main__":
    unittest.main()
