"""Tests for sim/core-period-split: the log parser, the time-paired cycle
split, and the design/ build products (schematics, netlist) against their
generators."""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

SIM = Path(__file__).resolve().parent.parent
ROOT = SIM.parent
EXP = SIM / "core-period-split"
sys.path[:0] = [str(EXP), str(SIM)]

import analyze
import make_record
import ramp_campaign
import split_decks
from harness import testbench
from harness.corners import CORNERS, FAMILIES
from tests.test_pdk_wiring import NO_NGSPICE, NO_PDK, PDK, _fake_pdk


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NOMINAL = "extracted__tt_27c_1.20v"
FLEET_RUN = EXP / "klt" / "runs" / "20261228T213103Z-extracted"
LOCAL_RUN = EXP / "runs" / "20261228T235315Z-local-17ff"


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

    def test_residual_uses_the_signed_difference_from_the_four_cycle_mean(self):
        for shift, status in ((-800, "residual_exceeded"), (-80, "ok"),
                              (80, "ok"), (800, "residual_exceeded")):
            with self.subTest(shift_ps=shift):
                v = _full_cycles()
                v["t_rr12"] += shift * 1e-12
                row = analyze.result_row(NOMINAL, v, 8)
                self.assertAlmostEqual(row["residual_s"] * 1e12, shift / 4, places=6)
                self.assertEqual(row["status"], status)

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


class SplitDeckProvenance(unittest.TestCase):
    def setUp(self):
        self.deck = (FLEET_RUN / NOMINAL / (NOMINAL + ".spice")).read_text()
        self.source = hashlib.sha256(self.deck.encode()).hexdigest()
        self.trip = f"rcosc_trip {self.source}\nvtrip_h = 7.90000e-01\nvtrip_l = 4.10000e-01\n"
        self.tran = f"rcosc_tran {self.source} 0.79 0.41\n" + _log(_full_cycles())

    def test_split_decks_echo_the_source_and_the_used_thresholds(self):
        trip = split_decks.split_deck(self.deck, "trip")
        self.assertIn(f"echo rcosc_trip {self.source}", trip)
        self.assertNotIn("tran 0.05n", trip)
        self.assertNotIn("let vtrip_h", trip)
        tran = split_decks.split_deck(self.deck, "tran", self.trip)
        self.assertIn("set vth = 7.90000e-01", tran)
        self.assertIn("set vtl = 4.10000e-01", tran)
        self.assertIn(f"echo rcosc_tran {self.source} $vth $vtl", tran)
        self.assertNotIn("meas dc", tran)
        measurements = analyze.parse_log(self.trip + self.tran)
        self.assertEqual(analyze.result_row(NOMINAL, measurements, 8)["status"], "ok")

    def test_foreign_or_unmarked_trip_log_cannot_create_a_transient(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            trip_log, tran = folder / "trip.log", folder / "tran.spice"
            deck = folder / "deck.spice"
            for changed in (self.deck.replace("mos_tt", "mos_ff"),
                            self.deck.replace(".temp 27.0", ".temp 125.0"),
                            self.deck.replace("vdd_val=1.2", "vdd_val=1.32"),
                            self.deck.replace("l=78u", "l=70u")):
                with self.subTest(change=changed[:100]):
                    self.assertNotEqual(changed, self.deck)
                    deck.write_text(changed)
                    trip_log.write_text(self.trip)
                    rc = subprocess.run([sys.executable, str(EXP / "split_decks.py"), "tran",
                                         str(deck), str(tran), "--trip-log", str(trip_log)],
                                        capture_output=True, text=True)
                    self.assertNotEqual(rc.returncode, 0)
                    self.assertIn("same source deck", rc.stderr)
                    self.assertFalse(tran.exists())
        for bad in (self.trip.split("\n", 1)[1], self.trip + self.trip,
                    self.trip.replace("7.90000e-01", "0.79;quit")):
            with self.assertRaises(ValueError):
                split_decks.split_deck(self.deck, "tran", bad)

    def test_ramp_starts_from_zero_and_measures_only_the_settled_window(self):
        tran = split_decks.split_deck(self.deck, "tran", self.trip, ramp=True)
        self.assertRegex(tran, r"(?m)^Vdd vdd 0 PWL\(0 0 1e-07 \S+\)$")
        self.assertRegex(tran, r"(?m)^\s*tran 0\.05n 6\.5e-06 uic$")
        crossings = [l for l in tran.splitlines() if l.strip().startswith("meas tran t_")]
        self.assertEqual(len(crossings), 64)
        self.assertTrue(all(l.endswith(" td=5e-06") for l in crossings))
        self.assertIn("MAX v(cap) FROM=5e-06 TO=6.5e-06", tran)
        # The source hash still names the unsplit deck, so the pair check holds.
        self.assertIn(f"echo rcosc_tran {self.source} $vth $vtl", tran)
        with self.assertRaisesRegex(ValueError, "nothing matches"):
            split_decks.ramp_supply(tran)

    def test_mixed_logs_are_rejected_even_with_valid_crossings(self):
        for bad in (self.trip.replace(self.source, "f" * 64), self.trip.replace("7.90000", "7.80000"),
                    self.trip + self.trip, ""):
            with self.assertRaises(ValueError):
                analyze.parse_log(bad + self.tran)
        with self.assertRaises(ValueError):
            analyze.parse_log(self.trip)


class RecordCoverage(unittest.TestCase):
    """A record states what was collected out of what was asked for."""

    def test_an_uncollected_run_is_an_error(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            run.mkdir()
            (run / "batch-receipt.json").write_text(json.dumps({"deck_inputs": {NOMINAL: "0"}}))
            self.assertNotEqual(_make_record(run, record).returncode, 0)
            self.assertFalse(record.exists())

    def test_failed_unit_with_complete_stdout_is_excluded(self):
        for failure in ({"status": "error", "exit_code": 1}, {"status": "error"},
                        {"exit_code": 1}, {"timed_out": True}):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as td:
                run, record = Path(td) / "run", Path(td) / "record.md"
                shutil.copytree(FLEET_RUN / NOMINAL, run / NOMINAL)
                unit = run / NOMINAL / "unit.json"
                data = json.loads(unit.read_text())
                data["result"].update(failure)
                unit.write_text(json.dumps(data))
                rc = _make_record(run, record)
                self.assertEqual(rc.returncode, 0, rc.stderr)
                self.assertIn("0 of 1 points characterized", record.read_text())
                self.assertNotIn("| 16.0145 |", record.read_text())
                for key, value in failure.items():
                    self.assertIn(f"{key}={value}", record.read_text())

    def test_report_failure_overrides_complete_stdout_in_a_mixed_job(self):
        other = "extracted__ff_27c_1.20v"
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            for point in (NOMINAL, other):
                shutil.copytree(FLEET_RUN / point, run / point)
            report = json.loads((FLEET_RUN / "report.json").read_text())
            unit = next(u for u in report["units"] if u["id"] == NOMINAL)
            unit.update(status="error", exit_code=1)
            (run / "report.json").write_text(json.dumps(report))
            rc = _make_record(run, record)
            self.assertEqual(rc.returncode, 0, rc.stderr)
            text = record.read_text()
            self.assertIn("1 of 45 points characterized", text)
            self.assertIn(f"`{NOMINAL}` — status=error, exit_code=1", text)
            self.assertNotIn("| 16.0145 |", text)
            self.assertIn("| 17.2201 |", text)
            rc = subprocess.run([sys.executable, str(EXP / "analyze.py"), str(run)],
                                capture_output=True, text=True)
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn("exit_code=1", rc.stderr)
            self.assertNotIn("| 16.0145 |", rc.stdout)
            self.assertIn("| 17.2201 |", rc.stdout)

    def test_fleet_report_requires_the_pinned_executed_pdk(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            shutil.copytree(FLEET_RUN / NOMINAL, run / NOMINAL)
            for changes in ({"install": {"version": "0.4.0"}}, {"version": "0.4.0"},
                            {"stamp_text": "store:0.4.0"}, {"stamp_scope": "image"},
                            {"install": {}, "stamp_text": None}):
                with self.subTest(changes=changes):
                    report = json.loads((FLEET_RUN / "report.json").read_text())
                    report["environment"]["remote"]["worker_environment"]["pdk"].update(changes)
                    (run / "report.json").write_text(json.dumps(report))
                    rc = _make_record(run, record)
                    self.assertNotEqual(rc.returncode, 0)
                    self.assertIn("worker PDK", rc.stderr)
                    self.assertFalse(record.exists())

    def test_units_without_a_log_are_listed_as_not_collected(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            shutil.copytree(FLEET_RUN / NOMINAL, run / NOMINAL)
            shutil.copy(FLEET_RUN / "report.json", run)
            rc = _make_record(run, record)
            self.assertEqual(rc.returncode, 0, rc.stderr)
            text = record.read_text()
            self.assertIn("partial (1 of 45 points characterized; 0 not simulated; 44 not collected)", text)
            self.assertIn("`extracted__ff_27c_1.20v`", text.split("## Not collected")[1])
            self.assertIn("**Fleet job**: `klt-sim-e948476c6dd6`", text)
            self.assertIn("| 16.0145 |", text)

    def test_local_log_and_deck_cannot_be_credited_to_the_fleet(self):
        with tempfile.TemporaryDirectory() as td:
            record = Path(td) / "record.md"
            rc = _make_record(LOCAL_RUN, record, "--report", str(FLEET_RUN / "report.json"))
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn(f"deck hash mismatch for {NOMINAL}", rc.stderr)
            self.assertFalse(record.exists())

    def test_receipt_only_accepts_the_submitted_deck(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            run.mkdir()
            deck = run / (NOMINAL + ".spice")
            shutil.copy(FLEET_RUN / "batch-receipt.json", run)
            shutil.copy(FLEET_RUN / NOMINAL / deck.name, deck)
            shutil.copy(FLEET_RUN / NOMINAL / "stdout.bin", run / (NOMINAL + ".log"))
            rc = _make_record(run, record)
            self.assertEqual(rc.returncode, 0, rc.stderr)
            self.assertIn("1 of 45 points characterized", record.read_text())
            self.assertIn("worker PDK unverified", record.read_text())

            shutil.copy(LOCAL_RUN / deck.name, deck)
            wrong = Path(td) / "wrong.md"
            rc = _make_record(run, wrong)
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn(f"input hash mismatch for {NOMINAL}", rc.stderr)
            self.assertFalse(wrong.exists())

    def test_ambiguous_logs_or_decks_are_refused(self):
        with tempfile.TemporaryDirectory() as td:
            record = Path(td) / "record.md"
            rc = _make_record(EXP / "runs", record)
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn(f"multiple logs for {NOMINAL}", rc.stderr)
            self.assertFalse(record.exists())

            run = Path(td) / "run"
            shutil.copytree(LOCAL_RUN, run)
            (run / "decks").mkdir()
            shutil.copy(FLEET_RUN / NOMINAL / (NOMINAL + ".spice"), run / "decks")
            rc = _make_record(run, record)
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn(f"multiple decks for {NOMINAL}", rc.stderr)
            self.assertFalse(record.exists())

    def test_log_without_its_deck_cannot_be_published(self):
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            run.mkdir()
            shutil.copy(FLEET_RUN / NOMINAL / "stdout.bin", run / (NOMINAL + ".log"))
            rc = _make_record(run, record, "--report", str(FLEET_RUN / "report.json"))
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn(f"no deck for {NOMINAL}", rc.stderr)
            self.assertFalse(record.exists())

    def test_competing_writer_keeps_its_record(self):
        with tempfile.TemporaryDirectory() as td:
            record = Path(td) / "record.md"
            argv = ["make_record.py", str(LOCAL_RUN), str(record), "--title", "t", "--netlist-sha", "0"]
            real_open = Path.open

            def competitor_first(path, mode="r", *args, **kwargs):
                if path == record and mode in ("x", "w"):
                    with real_open(record, "x") as winner:
                        winner.write("other writer's complete record")
                return real_open(path, mode, *args, **kwargs)

            with mock.patch.object(sys, "argv", argv), mock.patch.object(Path, "open", competitor_first):
                with redirect_stderr(io.StringIO()) as err:
                    self.assertNotEqual(make_record.main(), 0)
            self.assertIn("refusing to overwrite", err.getvalue())
            self.assertEqual(record.read_text(), "other writer's complete record")

    def test_startup_split_is_flagged_in_analysis_and_record(self):
        point = "extracted__ff_125c_1.32v"
        with tempfile.TemporaryDirectory() as td:
            run, record = Path(td) / "run", Path(td) / "record.md"
            shutil.copytree(FLEET_RUN / point, run / point)
            result = Path(td) / "rows.json"
            rc = subprocess.run([sys.executable, str(EXP / "analyze.py"), str(run),
                                 "--cycle", "1", "--out", str(result)], capture_output=True, text=True)
            self.assertEqual(rc.returncode, 1, rc.stderr)
            row, = json.loads(result.read_text())["rows"]
            self.assertAlmostEqual(row["residual_s"] * 1e12, 1871.0, places=2)
            self.assertEqual(row["status"], "residual_exceeded")
            self.assertIn("residual_exceeded", rc.stdout)

            rc = _make_record(run, record, "--cycle", "1")
            self.assertEqual(rc.returncode, 0, rc.stderr)
            text = record.read_text()
            self.assertIn("0 of 1 points characterized; 1 outside the residual limit", text)
            self.assertIn("| 1871.00 |", text)
            self.assertIn("| residual_exceeded |", text)


class RampCampaignGrid(unittest.TestCase):
    def test_campaign_covers_the_builders_grid_in_the_historical_order(self):
        builder = _load("build_decks_grid", EXP / "build_decks.py")
        points = builder.parse_points(None, testbench.load(EXP / "testbench"), mock.Mock())
        self.assertEqual(sorted(ramp_campaign.POINTS), sorted(p.corner_id for p in points))
        self.assertEqual(ramp_campaign.POINTS,
                         [f"{c}_{t}c_{v}v" for c in ("ff", "fs", "tt", "sf", "ss")
                          for t in ("-40", "27", "125") for v in ("1.08", "1.20", "1.32")])
        self.assertEqual(ramp_campaign.FINE, ["ss_-40c_1.08v", "ss_27c_1.08v", "fs_-40c_1.08v", "fs_27c_1.08v"])

    def test_a_manifest_change_moves_the_grid_and_the_supply_table(self):
        tb = dataclasses.replace(testbench.load(EXP / "testbench"), temperatures_c=[85], supply_tolerance=0.05)
        grid = ramp_campaign.campaign_grid(tb)
        ids = {(p.corner.name, p.temp_c, p.vdd): p.corner_id for p in grid}
        with mock.patch.multiple(ramp_campaign, GRID=grid, _IDS=ids):
            table = ramp_campaign.share_table({p.corner_id: {"status": "missing"} for p in grid})
        self.assertIn("| period 1.14 V (ns) | period 1.26 V (ns) |", table[0])
        self.assertEqual(table[2], "| ff | 85 | unavailable | | | | | |")
        self.assertEqual(len(table), 2 + 5)


class DeckInputs(unittest.TestCase):
    def test_no_matching_points_writes_an_empty_request_without_the_dut(self):
        builder = _load("build_decks_empty", EXP / "build_decks.py")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            request = out / "request.json"
            pdk = _fake_pdk(root / "pdk")
            argv = ["build_decks.py", "--points", "tt/99/1.2",
                    "--out", str(out), "--request", str(request)]
            with mock.patch.object(builder, "DUT", root / "missing.spice"), \
                    mock.patch.object(builder.pdk_mod, "find_pdk", return_value=pdk), \
                    mock.patch.object(sys, "argv", argv):
                self.assertEqual(builder.main(), 0)
            self.assertEqual(json.loads(request.read_text())["decks"], [])
            self.assertEqual(list((out / "decks").rglob("*.spice")), [])

    def test_edits_during_a_build_do_not_reach_later_decks(self):
        builder = _load("build_decks_inputs", EXP / "build_decks.py")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bench, out, dut = root / "testbench", root / "out", root / "dut.spice"
            shutil.copytree(EXP / "testbench", bench)
            fragment = testbench.load(bench).netlist
            dut.write_bytes(builder.DUT.read_bytes())
            pdk = _fake_pdk(root / "pdk")
            compose = builder.runner.compose_deck

            def compose_then_edit(*args, **kwargs):
                deck = compose(*args, **kwargs)
                for path in (dut, fragment):
                    path.write_text(path.read_text() + "* edited mid-build\n")
                return deck

            argv = ["build_decks.py", "--points", "tt/27/1.2,ff/27/1.2", "--out", str(out)]
            with mock.patch.object(builder, "EXP", root), mock.patch.object(builder, "DUT", dut), \
                    mock.patch.object(builder.pdk_mod, "find_pdk", return_value=pdk), \
                    mock.patch.object(builder.runner, "compose_deck", compose_then_edit), \
                    mock.patch.object(sys, "argv", argv):
                self.assertEqual(builder.main(), 0)
            decks = sorted((out / "decks" / "base").glob("*.spice"))
            self.assertEqual(len(decks), 2)
            for deck in decks:
                self.assertNotIn("edited mid-build", deck.read_text())


class Testbench(unittest.TestCase):
    def test_builder_refuses_drift_before_writing_a_request_or_decks(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            pdk = _fake_pdk(root / "pdk", version="0.4.0")
            out = root / "out"
            rc = subprocess.run([sys.executable, str(EXP / "build_decks.py"), "--points", "tt/27/1.2",
                                 "--out", str(out), "--request", str(out / "request.json"), "--fleet-paths"],
                                env={**os.environ, "SG13G2_PDK_PATH": str(pdk.path)},
                                capture_output=True, text=True)
            self.assertNotEqual(rc.returncode, 0)
            self.assertIn("pinned 0.3.0, found 0.4.0", rc.stderr)
            self.assertFalse(out.exists())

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
            for name in ("rcosc_core.sch", "rcosc_core.sym", "rcosc_enabled.sch",
                         "rcosc_enabled.sym", "rcosc_bias.sym"):
                self.assertEqual((tmp / name).read_text(), (ROOT / "design" / name).read_text(), name)
            for cell in ("rcosc_core_bias", "rcosc_refdiv", "rcosc_cmp_n", "rcosc_cmp_p",
                         "rcosc_cmp_n_en", "rcosc_cmp_p_en"):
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
        self.assertIn("XXRt drv rtm 0 rppd w=0.5u l=46.5u", netlist)
        self.assertIn("XXRtc rtm cap 0 rsil w=0.5u l=37u", netlist)

    def test_core_and_enable_bias_have_distinct_subcircuits(self):
        core = (ROOT / "design" / "rcosc_core.spice").read_text()
        enable = (ROOT / "design" / "netlist" / "rcosc_bias.spice").read_text()
        names = [line.lower().split()[1] for line in (core + "\n" + enable).splitlines()
                 if line.lower().startswith(".subckt ")]
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("XB vdd vss nb nbp rcosc_core_bias", core)
        self.assertIn(".subckt rcosc_core_bias vdd vss nb nbp", core)
        self.assertIn(".subckt rcosc_bias vdd vss en eni enb pbias nbias", enable)

    @unittest.skipIf(PDK is None, NO_PDK)
    @unittest.skipIf(NO_NGSPICE, NO_NGSPICE)
    def test_trim_overrides_only_its_own_fixed_capacitor(self):
        # Inspect the actual PDK MIM values in two instances of the same core.
        models = [f'.lib "{PDK.lib_for(family)}" {section}'
                  for family, section in zip(FAMILIES, CORNERS["tt"].sections)]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "fixed-cap.spice"
            path.write_text("\n".join([
                "* Fixed timing capacitor at the nominal model temperature", ".temp 27", *models,
                (ROOT / "design/rcosc_core.spice").read_text(), "Vdd vdd 0 1.2",
                "Xbase vdd 0 a 0 rcosc_core", "Xtrim vdd 0 b 0 rcosc_core ctim_l=10.5u",
                ".control", *[f"pre_osdi {p}" for p in PDK.osdi_paths], "set num_threads=1", "op",
                "print @c.xbase.xxct.c1[capacitance] @c.xtrim.xxct.c1[capacitance]",
                "quit", ".endc", ".end", "",
            ]))
            run = subprocess.run(["ngspice", "-b", str(path)], cwd=td, capture_output=True,
                                 text=True, check=True, timeout=60)
        for name, length in (("base", 25.8), ("trim", 10.5)):
            actual = float(re.search(rf"@c\.x{name}\.xxct\.c1\[capacitance\] = (\S+)",
                                     run.stdout)[1])
            expected_ff = 1.5 * 25.8 * length + 0.04 * 2 * (25.8 + length)
            self.assertAlmostEqual(actual * 1e15, expected_ff, places=3)

    @unittest.skipIf(PDK is None, NO_PDK)
    @unittest.skipIf(NO_NGSPICE, NO_NGSPICE)
    def test_core_and_enable_bias_share_an_operating_point_in_either_order(self):
        core = (ROOT / "design" / "rcosc_core.spice").read_text()
        enable = (ROOT / "design" / "netlist" / "rcosc_bias.spice").read_text()
        models = [f'.lib "{PDK.lib_for(family)}" {section}'
                  for family, section in zip(FAMILIES, CORNERS["tt"].sections)]
        preload = [f"pre_osdi {path}" for path in PDK.osdi_paths]
        with tempfile.TemporaryDirectory() as td:
            deck = Path(td) / "op.spice"
            for blocks in ((core, enable), (enable, core)):
                deck.write_text("\n".join([
                    "* Core and enable bias", *models, *blocks,
                    "Vdd vdd 0 1.2", "Ven en 0 1.2",
                    "Xcore vdd 0 out cap rcosc_core",
                    "Xenable vdd 0 en eni enb pbias nbias rcosc_bias",
                    ".control", *preload, "op", "print v(xcore.nb) v(eni)", ".endc", ".end", "",
                ]))
                rc = subprocess.run(["ngspice", "-b", str(deck)], cwd=td, capture_output=True, text=True)
                self.assertEqual(rc.returncode, 0, rc.stderr)
                self.assertIn("v(xcore.nb) =", rc.stdout)
                self.assertIn("v(eni) =", rc.stdout)


if __name__ == "__main__":
    unittest.main()
