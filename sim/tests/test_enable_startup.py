"""Boundary cases for the 0006 waveform measurements."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Each experiment has its own analyze.py. Load this CLI in its script context
# without replacing the core-period-split analyzer in the test process.
INTEGRATED = Path(__file__).resolve().parents[1] / "enable-startup" / "integrated"
RECORD_MERGE = INTEGRATED.parent / "records/20261230-065500-0e121bc/merge.py"
with patch.dict(sys.modules), patch.object(sys, "path", [str(INTEGRATED), *sys.path]):
    sys.modules.pop("analyze", None)
    import record
    from record import bench, grade


class DutyReports(unittest.TestCase):
    def test_grid_keeps_valid_duty_when_one_window_is_truncated(self):
        path = grade.HERE / "records/20261228-234320-1e59c33/points.json"
        data = json.loads(path.read_text())
        points = data["points"]
        w = grade.Wave.__new__(grade.Wave)
        w.t = [k * 1e-8 for k in range(120, 220)]
        w.sig = {"v(out)": [int(k % 10 < 5) for k in range(len(w.t))]}
        points[0]["start"]["duty"] = grade.duty(w, 1, 2.1005e-6)
        report = grade.render(data, points, data["standby"])
        self.assertIn("Duty coverage incomplete (44 of 45 points)", report)
        self.assertIn("| incomplete | — |", report)
        valid = points[1]["start"]["duty"]
        self.assertIn(f"| {valid['min_pct']:.2f} | {valid['max_pct']:.2f} |", report)
        self.assertNotIn("Duty cycle over all points", report)

    def test_finestep_writes_both_reports_for_mixed_windows(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            markdown = work / "record.md"
            markdown.write_text("Original report\n")
            names = ["time", "i(vdd)", "v(out)"]
            names.extend(f"v({node})" for node in grade.rq.NODES if node != "out")
            for variant, start in (("trap", 0), ("gear", 120)):
                wave = work / f"{variant}.json"
                samples = []
                for k in range(start, 850):
                    out = 1.2 if k % 6 < 3 else 0
                    samples.append([k * 1e-8, 0, out, *([0] * (len(names) - 3))])
                wave.write_text(json.dumps({"variables": [{"name": n} for n in names],
                                            "points": samples}))
                corner = {"process": "ff-typ-typ", "temperature_c": 27,
                          "params": {"vdd_val": 1.2}, "status": "pass",
                          "artifacts": {"waveform": str(wave)}}
                (work / f"{variant}.report.json").write_text(json.dumps(
                    {"environment": {}, "corners": [corner]}))
            command = [sys.executable, str(grade.HERE / "grade_finestep.py"), tmp, tmp]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = work / "finestep.json"
            valid, truncated = json.loads(output.read_text())["rows"]
            self.assertGreater(valid["duty"]["cycles"], 0)
            self.assertEqual(truncated["duty"]["cycles"], 0)
            self.assertIsNone(truncated["duty"]["min_pct"])
            self.assertIsNone(truncated["duty"]["max_pct"])
            report = markdown.read_text()
            self.assertTrue(report.startswith("Original report\n"))
            self.assertIn("Duty coverage incomplete (1 of 6 points)", report)
            self.assertIn("Duty cycle over measured points only: 50.00 to 50.00 %", report)
            self.assertIn("| 50.00 | 50.00 |", report)
            self.assertIn("| incomplete | — |", report)
            retry = subprocess.run(command, capture_output=True, text=True)
            self.assertIn("append-only", retry.stderr)
            self.assertEqual(markdown.read_text(), report)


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

    def test_duty_requires_a_complete_window_and_at_least_one_cycle(self):
        for start, stop, oscillates in [(0, 90, True), (10, 100, True), (0, 100, False)]:
            with self.subTest(start=start, stop=stop, oscillates=oscillates):
                w = grade.Wave.__new__(grade.Wave)
                w.t = [k * 1e-8 for k in range(start, stop + 1)]
                w.sig = {"v(out)": [int(oscillates and k % 10 < 5) for k in range(len(w.t))]}
                result = grade.duty(w, 1, 1e-6)
                self.assertEqual(result["cycles"], 0)
                self.assertIsNone(result["min_pct"])
                self.assertIsNone(result["max_pct"])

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

    def test_spec_horizon_can_confirm_a_startup_at_the_deadline(self):
        spec = (INTEGRATED.parents[2] / "spec/target-spec.md").read_text()
        horizon = float(re.search(
            r"every enabled segment lasts at least ([\d.]+) µs", spec)[1]) * 1e-6

        def run(end):
            # Silent until the deadline less one cycle, then 16 MHz.
            step = 62.5e-9 / 50
            first = round(grade.STARTUP_LIMIT / step) - 100
            w = grade.Wave.__new__(grade.Wave)
            w.t = [k * step for k in range(int(end / step) + 1)]
            w.sig = {"v(out)": [int(k >= first and (k - first) % 50 < 25)
                                for k in range(len(w.t))]}
            return grade.segment(w, 1, 0, w.t[-1])

        self.assertFalse(run(2.0e-6)["starts"])
        graded = run(horizon)
        self.assertTrue(graded["pass"])
        self.assertLessEqual(graded["startup_ns"], 2000)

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


def osdi_digests(build):
    return {name: hashlib.sha256(f"{build}/{name}".encode()).hexdigest()
            for name in sorted(record.OSDI_NAMES)}


def model_inputs(prefix="", build="local-build"):
    """The report fields that digest the model files, as klt writes them."""
    def entries(pins):
        return [{"name": name, "sha256": digest} for name, digest in pins.items()]

    return {f"{prefix}models_lib_sha256": record.MODEL_LIB_SHA,
            f"{prefix}corner_section_libs": entries(record.SECTION_LIBS),
            f"{prefix}osdi_preload": entries(osdi_digests(build))}


class Collecting(unittest.TestCase):
    """Run collect() on one nominal corner with the klt report and deck layout."""

    def collect(self, *, name="standby_typ", edit=lambda deck: deck, supply_v=None,
                backend="local", version="0.3.0", worker="0.3.0", fleet=None, vout=1e-6,
                init="set num_threads=1\n", recorded=None, stride=None, keep_init=True,
                edit_env=lambda env: None):
        rq = bench.rq
        request = json.loads((record.HERE / f"{name}.request.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            lines = ["klt sim corner deck"]
            # A relocated copy of the pinned inputs is as good as the original.
            lines += [f".lib {work}/copy/{lib} {section}" for lib, section in
                      (("cornerMOSlv.lib", "mos_tt"), ("cornerRES.lib", "res_typ"),
                       ("cornerCAP.lib", "cap_typ"))]
            lines += [f".include {request['netlist']}", ".temp 27"]
            if name.startswith("standby"):
                lines.append(".options gmin=1e-15 abstol=1e-15")
            lines += [m["spice"] for m in request["measurements"]]
            lines += [".control", "alterparam vdd_val=1.2", "reset",
                      f"tran {request['analysis']['args']}", "quit", ".endc", ".end"]
            (work / "corner.cir").write_text(edit("\n".join(lines) + "\n"))
            if keep_init:
                (work / ".spiceinit").write_text(init)
            values = [{"name": f"idd_w{k}", "value": -1e-8} for k in range(rq.WINDOWS)]
            values += [{"name": f"vout_w{k}", "value": vout} for k in range(rq.WINDOWS)]
            env = {"netlist_closure": [{"sha256": grade.sha(record.DUT)},
                                       {"sha256": grade.sha(record.HERE / request["netlist"])}],
                   "backend": {"resolved": backend}, "engine": "ngspice",
                   "engine_version": "47", "ngspice_init": {"lines": recorded}}
            if backend == "batch":
                job = {"job_id": "worker-job", "worker_environment": {"pdk": {
                    "stamp_scope": "executed", "install": {"version": worker}}},
                    **model_inputs("runner_", "worker-build")}
                env["remote"] = {"fleet": fleet if fleet is not None else [job]}
            env.update(model_inputs())
            edit_env(env)
            corner = {"process": "tt-typ-typ", "temperature_c": 27,
                      "params": {"vdd_val": 1.2}, "supply_v": supply_v or {},
                      "status": "pass", "engine_exit_code": 0,
                      "artifacts": {"deck": str(work / "corner.cir"),
                                    "waveform": str(work / "wave.json")},
                      "measurements": values}
            if stride:
                corner["waveform_decimate"] = stride
            (work / f"{name}.report.json").write_text(json.dumps({
                "environment": env, "corners": [corner],
                "provenance": {"pdk": {"version": f"fetched:{version}"}, "klt_version": "x"}}))
            rows, runs, problems = record.collect(work)
        return rows[0]["pass"], [p for p in problems if "missing report" not in p], runs[name]

    def test_independent_osdi_builds_are_credited_and_recorded(self):
        for backend, job, build in (("local", "local", "local-build"),
                                    ("batch", "worker-job", "worker-build")):
            with self.subTest(backend=backend):
                passed, problems, run = self.collect(backend=backend)
                self.assertTrue(passed)
                self.assertEqual(problems, [])
                self.assertEqual(run["osdi_builds"], [{"job_id": job, "sha256": osdi_digests(build)}])

    def test_records_each_executed_fleet_build(self):
        worker = {"pdk": {"stamp_scope": "executed", "install": {"version": "0.3.0"}}}
        fleet = [{"job_id": build, "worker_environment": worker, **model_inputs("runner_", build)}
                 for build in ("first", "second")]
        passed, problems, run = self.collect(backend="batch", fleet=[fleet[0], None, fleet[1]])
        self.assertTrue(passed)
        self.assertEqual(problems, ["standby_typ: a never-launched shard reports no PDK"])
        self.assertEqual(run["osdi_builds"], [{"job_id": build, "sha256": osdi_digests(build)}
                                             for build in ("first", "second")])

    def test_an_added_include_or_card_is_rejected(self):
        for run in ("start", "ramp", "standby_typ"):
            for card, message in ((".include /tmp/probe.param", "includes"),
                                  (".inc /tmp/probe.param", "unexpected deck card"),
                                  (".param x=1", "unexpected deck card")):
                with self.subTest(run=run, card=card), self.assertRaisesRegex(ValueError, message):
                    self.collect(name=run, edit=lambda deck: deck.replace(".temp 27", card + "\n.temp 27"))
        with self.assertRaisesRegex(ValueError, "model library files"):
            self.collect(edit=lambda deck: deck.replace("cornerMOSlv.lib", "probe.lib"))

    def test_a_substituted_text_library_is_rejected_on_both_backends(self):
        for backend, prefix in (("local", ""), ("batch", "runner_")):
            wrong_sections = model_inputs()["corner_section_libs"]
            wrong_sections[0]["sha256"] = "0" * 64
            for field, wrong_digest in (("models_lib_sha256", "0" * 64),
                                        ("corner_section_libs", wrong_sections)):
                for value in (wrong_digest, None):
                    def alter(env):
                        target = env["remote"]["fleet"][0] if prefix else env
                        target[prefix + field] = value

                    with self.subTest(backend=backend, field=field, value=value), \
                            self.assertRaisesRegex(ValueError, "pinned"):
                        self.collect(backend=backend, edit_env=alter)

    def test_osdi_provenance_requires_the_expected_names_and_digests(self):
        entries = model_inputs()["osdi_preload"]
        for value in (None, entries[1:], [*entries, entries[0]],
                      [{**entries[0], "name": "other.osdi"}, *entries[1:]],
                      [{**entries[0], "sha256": "invalid"}, *entries[1:]]):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "one OSDI digest"):
                self.collect(edit_env=lambda env: env.update(osdi_preload=value))

    def test_standby_supply_override_must_agree_with_the_corner(self):
        def run(reported, actual):
            def override(deck):
                return deck.replace("reset\n", f"reset\nalter vdd={actual}\n")

            return self.collect(supply_v=reported, edit=override)

        # corners.supply_v={"vdd":[0.9]} leaves vdd_val at 1.2. Check both
        # sources of evidence independently as well as the actual klt pair.
        for reported, actual in (({"vdd": 0.9}, 0.9), ({}, 0.9), ({"vdd": 0.9}, 1.2)):
            with self.subTest(reported=reported, actual=actual), self.assertRaisesRegex(ValueError, "supply"):
                run(reported, actual)
        self.assertEqual(run({"vdd": 1.2}, 1.2)[:2], (True, []))

    def test_bias_departure_is_graded_only_from_an_unaided_operating_point(self):
        hints = "\n.nodeset v(xosc.pbias)=0.5\n.nodeset v(xosc.nbias)=0.5"
        for run in ("start", "ramp"):
            for before, after in ((".temp 27", ".temp 27" + hints),
                                  (".temp 27", ".temp 27\n.IC v(xosc.pbias)=0.5"),
                                  ("0 0.1n\nquit", "0 0.1n uic\nquit"),
                                  ("\nquit", "\n+ UIC\nquit")):
                with self.subTest(run=run, edit=after), self.assertRaisesRegex(ValueError, "unaided"):
                    self.collect(name=run, edit=lambda deck: deck.replace(before, after))

    def test_solver_overrides_of_the_transient_grids_are_rejected(self):
        # The first is options.ngspice_options as klt renders it; the second is
        # the card of a klt convergence retry.
        for run in ("start", "ramp"):
            for card in (".options method=trap abstol=1e-08",
                         ".options reltol=0.01 method=gear",
                         ".options method=gear\n.option abstol = 10n",
                         ".options abstol=1e-11\n+ vntol=1e-3",
                         ".options noopiter"):
                with self.subTest(run=run, card=card), self.assertRaisesRegex(ValueError, "solver option"):
                    self.collect(name=run, edit=lambda deck: deck.replace(".temp 27", ".temp 27\n" + card))
            with self.subTest(run=run, card="control"), self.assertRaisesRegex(ValueError, "solver option"):
                self.collect(name=run, edit=lambda deck: deck.replace("reset\n", "reset\noption method=trap\n"))

    def test_restating_the_bench_solver_settings_is_not_an_override(self):
        cards, _, _ = record.cards_of("title\n.options METHOD=Gear abstol=10p\n")
        bench_cards, _, _ = record.cards_of((record.HERE / "start.spice").read_text())
        self.assertLess(record.solver_options("deck", cards),
                        record.solver_options("bench", bench_cards))

    def test_request_cannot_change_the_solver_through_ngspice_init(self):
        for run in ("start", "ramp", "standby_typ"):
            with self.subTest(run=run), self.assertRaisesRegex(ValueError, "ngspice_init"):
                self.collect(name=run, init="set num_threads=1\nset reltol=0.1\n")

    def test_recorded_ngspice_init_is_checked_without_trusting_the_file(self):
        with self.assertRaisesRegex(ValueError, "ngspice_init"):
            self.collect(recorded=["set num_threads=1", "set reltol=0.1"])

    def test_a_run_without_its_spiceinit_is_not_credited(self):
        for run in ("start", "ramp", "standby_typ"):
            for recorded in (None, ["set num_threads=1"]):
                with self.subTest(run=run, recorded=recorded), \
                        self.assertRaisesRegex(ValueError, "no .spiceinit"):
                    self.collect(name=run, keep_init=False, recorded=recorded)

    def test_a_decimated_waveform_is_not_graded(self):
        for run in ("start", "ramp"):
            with self.subTest(run=run), self.assertRaisesRegex(ValueError, "decimated by 2"):
                self.collect(name=run, stride=2)

    def test_standby_option_order_does_not_change_the_grade(self):
        for options in ("abstol=1e-15 gmin=1e-15", "abstol=1.0e-15\n.option GMIN = 1f"):
            with self.subTest(options=options):
                result = self.collect(edit=lambda deck: deck.replace("gmin=1e-15 abstol=1e-15", options))
                self.assertEqual(result[:2], (True, []))

    def test_request_cannot_add_a_source_to_the_hashed_startup_bench(self):
        def drive_bias(deck):
            return deck.replace(".temp 27", "Vhint xosc.pbias 0 PWL(0 0.5 100n 1)\n.temp 27")

        with self.assertRaisesRegex(ValueError, "unexpected circuit element vhint"):
            self.collect(name="start", edit=drive_bias)

    def test_conflicting_standby_options_are_rejected_in_either_order(self):
        for options in (".option gmin=1e-12\n.options gmin=1e-15",
                        ".option gmin=1e-15\n.options gmin=1e-12"):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "solver options"):
                self.collect(edit=lambda deck: deck.replace(".options gmin=1e-15", options))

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
        passed, problems, _ = self.collect(vout=1.2)
        self.assertFalse(passed)
        self.assertTrue(problems)

    def test_unpinned_executed_pdk_is_not_credited(self):
        for case in ({"version": "0.4.0"},
                     {"backend": "batch", "version": "0.4.0", "worker": "0.4.0"},
                     {"backend": "batch", "worker": None},
                     {"backend": "batch", "fleet": [None]}):
            with self.subTest(**case):
                passed, problems, _ = self.collect(**case)
                self.assertFalse(passed)
                self.assertIn("PDK", problems[0])


class Merging(unittest.TestCase):
    """integrated/merge.py must reject a mismatched job with or without -O."""

    def merge(self, *flags, load="20f", dut=None, versions=("47", "47"),
              second_lib=None, wrapper=False):
        sha = grade.sha
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "work").mkdir()
            for name in ("start", "ramp"):
                deck = (record.HERE / f"{name}.spice").read_text()
                staged = deck.replace(bench.NETLIST, '"rcosc_enabled.spice"')
                staged = staged.replace("Cload out 0 20f", f"Cload out 0 {load}")
                jobs = []
                for k, version in enumerate(versions):
                    job = f"{name}{k}"
                    jobs.append(job)
                    (root / job).mkdir()
                    (root / job / "netlist.cir").write_text(staged)
                    closure = [{"sha256": hashlib.sha256(staged.encode()).hexdigest()},
                               {"sha256": dut or sha(record.DUT)}]
                    remote = {"job_id": job, **model_inputs("runner_", job)}
                    if k and second_lib:
                        remote["runner_models_lib_sha256"] = second_lib
                    (root / job / "rep.json").write_text(json.dumps({"corners": [{}], "environment": {
                        "netlist_closure": closure, "engine_version": version, "remote": remote}}))
                (root / f"{name}.jobs").write_text("\n".join(jobs))
            command, run = [str(INTEGRATED / "merge.py"), str(root)], {}
            if wrapper:  # the command in record 065500's notes, in a clean shell
                command = [str(RECORD_MERGE), str(INTEGRATED), str(root)]
                run = {"cwd": INTEGRATED,
                       "env": {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}}
            done = subprocess.run([sys.executable, *flags, *command],
                                  capture_output=True, text=True, **run)
            reports = {p.name: json.loads(p.read_text()) for p in (root / "work").iterdir()}
        return done, reports

    def test_matching_jobs_merge_under_the_committed_bench_hash(self):
        done, reports = self.merge()
        self.assertEqual(done.returncode, 0, done.stderr)
        report = reports["start.report.json"]
        self.assertEqual(len(report["corners"]), 2)
        self.assertEqual(report["environment"]["netlist_closure"][0]["sha256"],
                         grade.sha(record.HERE / "start.spice"))
        self.assertEqual(report["environment"]["remote"]["fleet"],
                         [{"job_id": job, **model_inputs("runner_", job)}
                          for job in ("start0", "start1")])

    def test_record_entry_point_merges_from_a_clean_shell(self):
        done, reports = self.merge(wrapper=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(sorted(reports), ["ramp.report.json", "start.report.json"])
        for report in reports.values():
            self.assertEqual(len(report["corners"]), 2)

    def test_mismatched_jobs_fail_in_both_interpreter_modes(self):
        for flags in ((), ("-O",)):
            for case, message in (({"load": "200f"}, "staged bench"),
                                  ({"dut": "0" * 64}, "closure"),
                                  ({"versions": ("47", "46")}, "engine version"),
                                  ({"second_lib": "0" * 64}, "MOS model library")):
                with self.subTest(flags=flags, **case):
                    done, reports = self.merge(*flags, **case)
                    self.assertNotEqual(done.returncode, 0)
                    self.assertIn(message, done.stderr)
                    self.assertEqual(reports, {})


if __name__ == "__main__":
    unittest.main()
