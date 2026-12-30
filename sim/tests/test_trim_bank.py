"""The #5 trim bank: unit count, switches and the code-to-lines mapping."""

import contextlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
NETLIST = ROOT / "design/netlist/rcosc_trim.spice"
TRIM_RECORD = "records/20261230-091500-5405ba6"
NO_NGSPICE = "" if shutil.which("ngspice") else "ngspice not on PATH"


def load_design():
    spec = importlib.util.spec_from_file_location("gen_schematics", ROOT / "design/gen_schematics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TrimBank(unittest.TestCase):
    def test_block_counts(self):
        gen = load_design()
        self.assertEqual(gen.NCOARSE * gen.BLOCK + gen.NFINE, 511)
        self.assertEqual(gen.NCOARSE + gen.NFINE, 46)
        self.assertEqual(gen.BLOCK * gen.NCOARSE, 511 - gen.NFINE)

    def test_netlist_matches_the_block(self):
        gen = load_design()
        text = NETLIST.read_text()
        lines = text.splitlines()
        units = [l for l in lines if " cap_cmim " in l]
        switches = [l for l in lines if " sg13_lv_nmos " in l]
        self.assertEqual(len(units), 511)
        self.assertEqual(len(switches), 511)
        self.assertTrue(all(f"w={gen.UNIT} l={gen.UNIT}" in l for l in units))
        for k in range(gen.NCOARSE):
            for u in range(gen.BLOCK):
                self.assertEqual(sum(f" vc nc{k}_{u} " in l for l in units), 1)
                self.assertIn(f"XMNC{k}_{u} nc{k}_{u} tc{k} vss vss sg13_lv_nmos", text)
        for j in range(gen.NFINE):
            self.assertEqual(sum(f" vc nf{j} " in l for l in units), 1)
            self.assertIn(f"MNF{j} nf{j} tf{j} vss vss sg13_lv_nmos", text)

    def test_every_unit_is_the_same_cell(self):
        """One unit and one switch per trim node: a block step is 16 fine steps."""
        gen = load_design()
        drains = {}
        for l in NETLIST.read_text().splitlines():
            if " sg13_lv_nmos " in l:
                _, d, g, *_ = l.split()
                drains[d] = g
        self.assertEqual(len(drains), 511)
        self.assertTrue(all(g in {f"tc{k}" for k in range(gen.NCOARSE)}
                            | {f"tf{j}" for j in range(gen.NFINE)} for g in drains.values()))
        req = load_script("make_requests")
        # the cards each bench writes, against the netlist's switch drains
        ac = load_script("ac_step")
        for text in (req.allowances(), ac.deck("tt", "typ")):
            nodes = re.findall(r"^Cpn_\S+ xt\.(\S+) ", text, flags=re.M)
            self.assertEqual(sorted(nodes), sorted(drains))

    def test_unit_is_a_legal_mim(self):
        gen = load_design()
        side = float(gen.UNIT.rstrip("u"))
        self.assertGreaterEqual(side, 1.14)        # MIM minimum width
        self.assertGreaterEqual(side * side, 1.3)  # MIM minimum area, um2


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"sim/trim-bank/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def row(corner, code, f, vdd=1.2, sample=None):
    """A unit as klt reports it; `monte_carlo` is null outside a sampled run."""
    values = {"th_a": 1e-6, "th_b": 1e-6 + 20 / f, "tl_a": 1.1e-6, "tl_b": 1.1e-6 + 20 / f,
              "vc_min": 0.4, "vc_max": 0.8}
    return {"process": corner, "params": {"code": code, "vdd_val": vdd}, "status": "pass",
            "monte_carlo": None if sample is None else {"sample_index": sample},
            "measurements": [{"name": k, "value": v} for k, v in values.items()]}


class AcStep(unittest.TestCase):
    def setUp(self):
        self.ac = load_script("ac_step")

    def caps(self, odd_step=None, size=1.0):
        """Unit steps everywhere, except `size` for the step from `odd_step`."""
        return {n: n + ((size - 1) if odd_step is not None and n > odd_step else 0)
                for n in self.ac.CODES}

    def test_a_short_or_reversed_boundary_is_the_worst(self):
        for size in (0.5, -1.0):
            w = self.ac.grade(self.caps(79, size))["worst_boundary"]
            self.assertEqual(w["code"], 80)
            self.assertAlmostEqual(w["ratio"], size)
            self.assertAlmostEqual(w["deviation"], size - 1)

    def test_every_boundary_has_a_fine_step_on_each_side(self):
        for b in self.ac.BOUNDARIES:
            self.assertTrue({b - 2, b - 1, b, b + 1} <= set(self.ac.CODES))

    def test_deck_covers_every_mos_corner_at_the_stated_temperature(self):
        self.assertEqual(set(self.ac.MOS), {"tt", "ff", "ss", "fs", "sf"})
        self.assertIn("\n.temp 25\n", self.ac.deck("fs", "typ"))


class TrimGrader(unittest.TestCase):
    def setUp(self):
        self.an = load_script("analyze")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def put(self, rel, corners):
        path = self.work / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"corners": corners}))

    def test_reads_batch_set_members_and_both_kinds_of_row(self):
        self.put("sweep/report.json", [row("tt-typ-typ", 0, 16e6)])
        self.put("cal.report.json", [row("tt-typ-typ", 0, 16e6, sample=3)])
        self.assertIsNone(self.an.rows(self.an.load(self.work, "sweep"))[0]["mc"])
        self.assertEqual(self.an.rows(self.an.load(self.work, "cal"))[0]["mc"], 3)

    def test_full_refined_run_is_complete_and_a_zero_step_is_reported(self):
        corners = [row("tt-typ-typ", n, 20e6 - 1e4 * max(n, 1)) for n in range(256)]
        g = self.an.grade_sweep({"corners": corners})
        s = self.an.summarise(g, g)["tt-typ-typ"]
        self.assertTrue(s["complete"])
        self.assertFalse(s["monotone"])
        self.assertEqual(s["zero_steps"], [0])

    def test_worst_step_names_its_code_pair_and_the_tables_hold_every_code(self):
        corners = [row("tt-typ-typ", n, 20e6 - 1e4 * n - (3e4 if n >= 100 else 0)) for n in range(256)]
        g = self.an.grade_sweep({"corners": corners})
        self.assertEqual((g["tt-typ-typ"]["max_step_code"], g["tt-typ-typ"]["min_step_code"]), (99, 0))
        s = self.an.summarise(g, g)["tt-typ-typ"]
        self.assertEqual((s["max_step_code"], s["max_step_refined_code"]), (99, 99))
        t = self.an.tables(g, g)["tt-typ-typ"]
        self.assertEqual(sorted(int(n) for n in t["default"]["f_mhz"]), list(range(256)))
        self.assertEqual(len(t["default"]["steps_pct"]), 255)
        self.assertAlmostEqual(t["default"]["steps_pct"]["99"], 100 * 4e4 / 19.01e6)

    def sweep_report(self, rel, deck, codes, f=16e6, **kwargs):
        units = [{**row("tt-typ-typ", n, f, **kwargs), "temperature_c": 25} for n in codes]
        path = self.work / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"corners": units, "environment": {"netlist_sha256": deck}}))

    def decks(self, name):
        """(old-decoder deck, committed deck) hashes of one solver setting."""
        bench = {"sweep": "bench", "sweep_refined": "bench_refined"}[name]
        return (self.an.ULP_DECKS[("sweep", "sweep_refined").index(name)],
                self.an.sha(ROOT / f"sim/trim-bank/{bench}.spice"))

    def graded(self, name="sweep"):
        return self.an.grade_sweep(self.an.load_sweep(self.work, name))["tt-typ-typ"]["f"]

    def test_old_deck_units_at_the_ulp_codes_are_replaced_not_mixed(self):
        for name in ("sweep", "sweep_refined"):
            old, fixed = self.decks(name)
            self.sweep_report(f"{name}/report.json", old, range(9))
            self.assertEqual(sorted(self.graded(name)), [0, 1, 2, 4, 5, 8])
            self.sweep_report(f"{name}_ulp_fix/report.json", fixed, (3, 6, 7), 15e6)
            f = self.graded(name)
            self.assertEqual(sorted(f), list(range(9)))
            self.assertAlmostEqual(f[3], 15e6, delta=1)
            self.assertAlmostEqual(f[4], 16e6, delta=1)

    def test_a_wrong_deck_unit_or_duplicate_is_rejected(self):
        old, fixed = self.decks("sweep")
        other_solver = self.decks("sweep_refined")[1]
        fix = "sweep_ulp_fix/report.json"
        self.sweep_report("sweep/report.json", other_solver, range(9))
        with self.assertRaisesRegex(SystemExit, "another deck"):
            self.graded()
        self.sweep_report("sweep/report.json", old, range(9))
        for args, kwargs in (((other_solver, (3,)), {}), ((old, (3,)), {}), ((None, (3,)), {}),
                             ((fixed, (4,)), {}), ((fixed, (3,)), {"vdd": 1.08}),
                             ((fixed, (3, 3)), {})):
            with self.subTest(args=args, kwargs=kwargs):
                self.sweep_report(fix, *args, **kwargs)
                with self.assertRaises(SystemExit):
                    self.graded()
        (self.work / fix).unlink()
        for codes, kwargs in (((0, 0), {}), ((256,), {}), ((0,), {"vdd": 1.08})):
            with self.subTest(codes=codes, kwargs=kwargs):
                self.sweep_report("sweep/report.json", fixed, codes, **kwargs)
                with self.assertRaises(SystemExit):
                    self.graded()

    def test_a_rejected_regrade_leaves_no_earlier_results(self):
        outputs = [self.work / f"{n}.json" for n in
                   ("sweep_grades", "sweep_tables", "cal_predictions", "calibration", "mc_codes")]
        for path in outputs:
            path.write_text("earlier run")
        self.sweep_report("sweep/report.json", "unknown", range(9))
        with self.assertRaises(SystemExit):
            self.an.cmd_sweep(self.work)
        self.assertEqual([p for p in outputs if p.exists()], [])

    def test_refined_request_covers_every_code(self):
        def codes(name):
            req = json.loads((ROOT / f"sim/trim-bank/{name}.request.json").read_text())
            return [(u["process"]["name"], u["params"]["code"]) for u in req["corners"]["units"]]
        self.assertEqual(codes("sweep_refined"), codes("sweep"))

    def predictions(self):
        return [{"corner": [m, r, c], "codes": list(range(92, 109))}
                for m in self.an.MOS for r in self.an.PASSIVE for c in self.an.PASSIVE]

    def calibrate(self, skip=(), centre=100):
        pred = self.predictions()
        (self.work / "cal_predictions.json").write_text(json.dumps(pred))
        self.put("cal.report.json", [
            row("-".join(p["corner"]), n, 16e6 - 2e4 * (n - centre))
            for p in pred for n in p["codes"] if n not in skip])
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_cal(self.work)

    def test_calibration_needs_a_measured_bracket(self):
        for kwargs in ({"skip": (100,)}, {"centre": 120}):
            with self.assertRaises(SystemExit):
                self.calibrate(**kwargs)
            self.assertFalse((self.work / "calibration.json").exists())
            widened = json.loads((self.work / "cal_predictions.json").read_text())
            self.assertEqual(widened[0]["codes"], list(range(84, 117)))
        self.calibrate()
        cal = json.loads((self.work / "calibration.json").read_text())
        self.assertEqual({c["code"] for c in cal}, {100})

    def test_another_code_or_corner_is_not_published_as_held(self):
        expected = {("tt-typ-typ", 1.08): 107}
        self.an.held({"corners": [row("tt-typ-typ", 107, 16e6, vdd=1.08)]}, expected, "x")
        for bad in (row("tt-typ-typ", 91, 16e6, vdd=1.08), row("tt-typ-typ", 107, 16e6),
                    row("ff-bcs-bcs", 107, 16e6, vdd=1.08)):
            with self.assertRaises(SystemExit):
                self.an.held({"corners": [bad]}, expected, "x")

    def mc_campaign(self, inputs, mc_corner="tt-typ-typ"):
        codes = [126, 127, 128, 129]
        inputs.mkdir(exist_ok=True)
        (inputs / "mc_codes.json").write_text(json.dumps(codes))
        (inputs / "calibration.json").write_text(json.dumps([{"corner": ["tt", "typ", "typ"], "code": 123}]))
        for tag in self.an.SWITCH_MODES:
            for vdd in self.an.HOLD_VDDS:
                self.put(f"hold/supply_{tag}_{vdd:.2f}v/report.json", [row("tt-typ-typ", 123, 16e6, vdd=vdd)])
        for tag in self.an.MC_TAGS:
            for code in codes:
                samples = []
                # Different report order must still pair by sample index.
                order = range(30) if code % 2 == 0 else reversed(range(30))
                for sample in order:
                    unit = row(mc_corner, code, 16e6 - 3e4 * (code - codes[0]), sample=sample)
                    unit["monte_carlo"].update(seed=100 + sample, process_seed=10,
                                               mismatch_seed=200 + sample, seed_scope="shared")
                    probes = {"i_rp": -3e-5, "v_c1": 0.06, "v_c2": 0.4, "i_sw": -6e-5}
                    draw = 1 + sample * 0.001 if tag == "mismatch" else 1
                    code_noise = 1 + 1e-9 if code == 129 else 1
                    unit["measurements"].extend({"name": key, "value": value * draw * code_noise}
                                                for key, value in probes.items())
                    samples.append(unit)
                self.put(f"hold/mc_{tag}_{code}/report.json", samples)

    def test_mismatch_grade_uses_the_request_generator_reference_corner(self):
        with mock.patch("make_requests.TYP", ("ff", "typ", "typ")):
            analyzer = load_script("analyze")
        self.mc_campaign(self.work, mc_corner="ff-typ-typ")
        grade = analyzer.final_grades(self.work, self.work / "hold")
        self.assertEqual(grade["mismatch"]["pairing"]["status"], "verified")

    def test_final_grade_saves_cross_code_readings_and_their_measured_spread(self):
        self.mc_campaign(self.work)
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_final(self.work)
        data = json.loads((self.work / "final_grades.json").read_text())["mismatch"]
        self.assertEqual(data["pairing"]["status"], "verified")
        samples = data["per_sample"]["mismatch"]
        self.assertEqual([sample["sample"] for sample in samples], list(range(30)))
        spreads = []
        for sample in samples:
            k = sample["sample"]
            self.assertEqual(sample["seeds"], {"seed": 100 + k, "process_seed": 10, "mismatch_seed": 200 + k})
            readings = sample["probes_by_code"]
            self.assertEqual(set(readings), {"126", "127", "128", "129"})
            for key in self.an.MC_PROBES:
                values = [probes[key] for probes in readings.values()]
                spreads.append((max(values) - min(values)) / max(map(abs, values)))
        measured = data["pairing"]["max_relative_spread"]["mismatch"]
        self.assertEqual(measured, max(spreads))
        self.assertGreater(measured, 0)
        self.assertLess(measured, data["pairing"]["relative_tolerance"])

    def test_copied_nominal_control_cannot_verify_mismatch_draws(self):
        self.mc_campaign(self.work)
        hold = self.work / "hold"
        for code in range(126, 130):
            shutil.copyfile(hold / f"mc_control_{code}/report.json", hold / f"mc_mismatch_{code}/report.json")
        output = self.work / "final_grades.json"
        output.write_text("stale grade")
        with self.assertRaisesRegex(SystemExit, "indistinguishable"):
            self.an.cmd_final(self.work)
        self.assertFalse(output.exists())

    def test_two_mismatch_draws_within_probe_tolerance_are_ambiguous(self):
        self.mc_campaign(self.work)
        # The two signatures are distinct at the reference code. At code 129
        # draw 1 is close enough to both reference readings to match either.
        for code in range(126, 130):
            path = self.work / f"hold/mc_mismatch_{code}/report.json"
            report = json.loads(path.read_text())
            samples = {r["monte_carlo"]["sample_index"]: r for r in report["corners"]}
            nominal = {m["name"]: m["value"] for m in samples[0]["measurements"]}
            separation = (0.6 if code == 129 else 1.5) * self.an.MC_PROBE_TOLERANCE
            for m in samples[1]["measurements"]:
                if m["name"] in self.an.MC_PROBES:
                    m["value"] = nominal[m["name"]] * (1 + separation)
            path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, "sample 1, code 129: probes indistinguishable from sample 0"):
            self.an.cmd_final(self.work)
        self.assertFalse((self.work / "final_grades.json").exists())

    def test_pairing_rejects_conflicting_or_missing_per_code_seed_evidence(self):
        self.mc_campaign(self.work)
        path = self.work / "hold/mc_mismatch_129/report.json"
        original = path.read_bytes()
        for key in ("seed", "mismatch_seed", "process_seed"):
            for value in (999, None):
                with self.subTest(key=key, value=value):
                    report = json.loads(original)
                    mc = report["corners"][0]["monte_carlo"]
                    self.assertEqual(mc["sample_index"], 29)
                    if value is None:
                        del mc[key]
                    else:
                        mc[key] = value
                    path.write_text(json.dumps(report))
                    with self.assertRaisesRegex(SystemExit, f"mc_mismatch: sample 29, code 129: .*{key}"):
                        self.an.cmd_final(self.work)
                    self.assertFalse((self.work / "final_grades.json").exists())

    def test_mismatch_seed_reuse_cannot_count_as_another_draw(self):
        for field in ("seed", "mismatch_seed"):
            with self.subTest(field=field):
                self.mc_campaign(self.work)
                for code in range(126, 130):
                    path = self.work / f"hold/mc_mismatch_{code}/report.json"
                    report = json.loads(path.read_bytes())
                    seeds = {r["monte_carlo"]["sample_index"]: r["monte_carlo"] for r in report["corners"]}
                    seeds[1][field] = seeds[0][field]
                    path.write_text(json.dumps(report))
                with self.assertRaisesRegex(SystemExit, f"repeated {field}"):
                    self.an.cmd_final(self.work)
                self.assertFalse((self.work / "final_grades.json").exists())

    def test_final_grade_rejects_incomplete_or_unpaired_samples_before_writing(self):
        self.mc_campaign(self.work)
        report = "hold/mc_mismatch_129/report.json"
        original = (self.work / report).read_text()
        output = self.work / "final_grades.json"
        for defect, message in (("other draw", "sample 29: i_rp cross-code spread"),
                                ("missing probe", "sample 29, code 129: missing or invalid i_rp"),
                                ("duplicate index", "expected sample indices 0 to 29 once each"),
                                ("missing sample", "expected sample indices 0 to 29 once each")):
            with self.subTest(defect=defect):
                units = json.loads(original)["corners"]
                probe = next(m for m in units[0]["measurements"] if m["name"] == "i_rp")
                if defect == "other draw":
                    probe["value"] *= 2
                elif defect == "missing probe":
                    units[0]["measurements"].remove(probe)
                elif defect == "duplicate index":
                    units[0]["monte_carlo"]["sample_index"] = units[1]["monte_carlo"]["sample_index"]
                else:
                    units.pop()
                self.put(report, units)
                output.write_text("stale grade")
                with self.assertRaisesRegex(SystemExit, message):
                    self.an.cmd_final(self.work)
                self.assertFalse(output.exists())
        (self.work / "mc_codes.json").write_text("[126, 127, 128]")
        with self.assertRaisesRegex(SystemExit, "expected four consecutive trim codes"):
            self.an.cmd_final(self.work)
        self.assertFalse(output.exists())

    def record_campaign(self):
        with mock.patch.dict(sys.modules, analyze=self.an):
            collector = load_script(f"{TRIM_RECORD}/collect")
        inputs = self.work / "calm"
        self.mc_campaign(inputs)
        (inputs / "cal_predictions.json").write_text("[]")
        (inputs / "final_grades.json").write_text('"stale grade"')
        for name in ("cal", "cal_topup"):
            self.put(f"{name}.report.json", [row("tt-typ-typ", 123, 16e6)])
        default = "records/20261230-023500-ce744b2/provenance.json"
        original = json.loads((ROOT / "sim/trim-bank" / default).read_text())[0]
        stamp = original["worker_pdk"]
        diagnostics = original["worker_capture_diagnostics"]
        reported_jobs = [
            {"job_id": "executed", "worker_environment": {"capture": "ok", "pdk": stamp,
                                                           "diagnostics": diagnostics}},
            {"job_id": "image", "worker_environment": {"capture": "ok", "pdk": {**stamp, "models_staged": True,
                                                                                 "stamp_scope": "image"}}},
            {"job_id": "absent", "worker_pdk": stamp, "worker_environment": {"capture": "absent"}},
        ]
        requests = self.work / "requests"
        requests.mkdir()
        for name in ("sweep", "sweep_refined"):
            req_path = self.an.HERE / f"{name}.request.json"
            request = json.loads(req_path.read_bytes())
            deck = self.an.HERE / request["netlist"]
            shutil.copy(req_path, requests)
            shutil.copy(deck, requests)
            units = []
            for u in request["corners"]["units"]:
                code = u["params"]["code"]
                units.append({**row(u["process"]["name"], code, 20e6 - 3e4 * code),
                              "temperature_c": u["temperature_c"]})
            (self.work / f"{name}.report.json").write_text(json.dumps({
                "corners": units, "environment": {"netlist_sha256": self.an.sha(deck)}}))
        for path in (*self.work.glob("*.report.json"), *self.work.glob("hold/*/report.json")):
            name = path.parent.name if path.name == "report.json" else path.name.removesuffix(".report.json")
            report = json.loads(path.read_text())
            remote = reported_jobs[0] if name == "cal_topup" else {"fleet": reported_jobs}
            report.setdefault("environment", {})["remote"] = remote
            path.write_text(json.dumps(report))
            if name not in ("sweep", "sweep_refined"):
                (requests / f"{name}.request.json").write_text("{}")
        record = self.work / "record"
        record.mkdir()
        patch = mock.patch.object(collector.a, "HERE", requests)
        patch.start()
        self.addCleanup(patch.stop)
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_sweep(self.work)
        return collector, record, original

    def test_record_collector_uses_worker_captures_and_grades_raw_reports(self):
        collector, record, original = self.record_campaign()
        stamp = original["worker_pdk"]
        diagnostics = original["worker_capture_diagnostics"]
        collector.collect(self.work, record)
        prov = json.loads((record / "provenance.json").read_text())
        executed, image, absent = prov["sweep"]["jobs"]
        self.assertEqual(executed["worker_pdk"], {**stamp, "stamp_scope": "executed"})
        self.assertEqual(executed["worker_pdk_status"], "executed_stamp")
        self.assertEqual(executed["worker_capture_diagnostics"], diagnostics)
        self.assertEqual(image["worker_pdk"]["stamp_scope"], "image")
        self.assertEqual(image["worker_pdk_status"], "unverified")
        self.assertIsNone(absent["worker_pdk"])
        self.assertEqual(absent["worker_pdk_status"], "unverified")
        self.assertEqual(prov["cal_topup"]["jobs"], [executed])
        grade = json.loads((record / "final_grades.json").read_text())
        self.assertEqual(grade["mismatch"]["pairing"]["status"], "verified")
        before = {path.name: path.read_bytes() for path in record.iterdir()}
        path = self.work / "hold/mc_control_129/report.json"
        report = json.loads(path.read_text())
        report["corners"].pop()
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, "mc_control_129: expected sample indices"):
            collector.collect(self.work, record)
        self.assertEqual({path.name: path.read_bytes() for path in record.iterdir()}, before)

    def test_recollected_sweep_is_graded_from_the_report_being_hashed(self):
        collector, record, _ = self.record_campaign()
        corner = "tt-typ-typ"
        old = json.loads((self.work / "sweep_grades.json").read_text())
        self.assertTrue(old["main"][corner]["monotone"])

        path = self.work / "sweep.report.json"
        report = json.loads(path.read_bytes())
        for unit in report["corners"]:
            if unit["process"] == corner and unit["params"]["code"] == 128:
                unit["measurements"] = row(corner, 128, 17e6)["measurements"]
        path.write_text(json.dumps(report))
        collector.collect(self.work, record)

        provenance = json.loads((record / "provenance.json").read_bytes())
        self.assertEqual(provenance["sweep"]["report_sha256"], self.an.sha(path))
        archived = json.loads((record / "sweep_tables.json").read_bytes())[corner]
        self.assertAlmostEqual(archived["default"]["f_mhz"]["128"], 17)
        self.assertLess(archived["default"]["steps_pct"]["127"], 0)
        self.assertGreater(archived["refined"]["steps_pct"]["127"], 0)
        grade = json.loads((record / "sweep_grades.json").read_bytes())["main"][corner]
        self.assertTrue(grade["complete"])
        self.assertFalse(grade["monotone"])
        self.assertIn(127, grade["over_limit"])

    def test_decks(self):
        req = load_script("make_requests")
        ideal = req.deck(1.2, ideal=True)
        self.assertIn("tf14 rcosc_trim_ideal", ideal)
        self.assertIn(".subckt rcosc_trim_ideal", req.ideal_bank())
        self.assertNotIn("v(vdd)", req.ideal_bank())
        save = req.deck(1.2, mc=True).splitlines()[-1]
        self.assertIn("i(vrp) i(vsp)", save)


@unittest.skipIf(NO_NGSPICE, NO_NGSPICE)
class TrimDecoder(unittest.TestCase):
    def setUp(self):
        self.req = load_script("make_requests")

    def assert_thermometer(self, codes, circuit, change_code):
        coarse = [f"tc{k}" for k in range(self.req.NCOARSE)]
        fine = [f"tf{j}" for j in range(self.req.NFINE)]
        pins = coarse + fine
        deck = "\n".join([
            "* thermometer lines only", ".param vdd_val=1.2", *circuit,
            ".control", "set numdgt=12", f"foreach c {' '.join(map(str, codes))}",
            *change_code, "op", "echo code=$c", f"print {' '.join(pins)}",
            "end", "quit", ".endc", ".end", "",
        ])
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "decoder.cir"
            path.write_text(deck)
            run = subprocess.run(["ngspice", "-b", str(path)], cwd=td, capture_output=True, text=True, timeout=120)
        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 0, output[-2000:])
        blocks = dict(re.findall(r"^code=(\d+)\n(.*?)(?=^code=|\Z)", output, flags=re.M | re.S))
        self.assertEqual(sorted(map(int, blocks)), sorted(codes), output[-2000:])
        for code in codes:
            coarse_on, fine_on = divmod(code, self.req.BLOCK)
            on = set(coarse[:coarse_on] + fine[:fine_on])
            actual = {pin: float(voltage) for pin, voltage in
                      re.findall(r"^(t[cf]\d+)\s*=\s*(\S+)", blocks[str(code)], flags=re.M)}
            self.assertEqual(actual.keys(), set(pins), f"code {code}")
            for pin in pins:
                self.assertEqual(actual[pin], 1.2 if pin in on else 0, f"code {code}, {pin}")

    def test_the_thermometer_lines_survive_alterparam_s_ulp(self):
        """Whole-integer thresholds close an extra unit at codes 3, 6 and 7 in ngspice-47."""
        codes = [2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 31, 32, 127, 128, 255]
        circuit = [".param code=128", "Vdd vdd 0 {vdd_val}", self.req.thermometer()]
        self.assert_thermometer(codes, circuit, ["alterparam code=$c", "reset"])

    def test_the_ac_thermometer_lines_survive_code_voltage_error(self):
        ac = load_script("ac_step")
        circuit = [line for line in ac.deck("tt", "typ").splitlines()
                   if line.startswith(("Vcode ", "Btc", "Btf"))]
        # A positive error can close a fine switch early. A negative error
        # at a segment boundary can select the preceding coarse block.
        for offset in (-1e-4, 1e-4):
            with self.subTest(offset=offset):
                self.assert_thermometer(ac.CODES, circuit, [
                    f"let probe_code = $c {offset:+g}", "alter Vcode = $&probe_code",
                ])


if __name__ == "__main__":
    unittest.main()
