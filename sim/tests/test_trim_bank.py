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
    return {"process": corner, "temperature_c": 25, "params": {"code": code, "vdd_val": vdd}, "status": "pass",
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
        self.work = Path(tmp.name).resolve()  # TMPDIR may be a symlink
        self.req = load_script("make_requests")
        self.bench = self.work / "sim/trim-bank"
        self.bench.mkdir(parents=True)
        for path in (*self.an.HERE.glob("sweep*.request.json"), *self.an.HERE.glob("*.spice")):
            shutil.copy(path, self.bench)
        bank = self.work / "design/netlist"
        bank.mkdir(parents=True)
        shutil.copy(NETLIST, bank)
        self.an.HERE = self.req.HERE = self.bench

    def put(self, rel, corners):
        path = self.work / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"corners": corners}))

    def generate(self, phase, inputs):
        with mock.patch.object(sys, "argv", ["make_requests.py", phase, str(inputs)]):
            self.req.main()

    def put_job(self, name, units, *, held=False):
        request = json.loads((self.bench / f"{name}.request.json").read_bytes())
        netlist = request["netlist"]
        bank = "ideal_trim.spice" if netlist == "bench_ideal.spice" else self.req.BANK
        closure = [{"path": str((self.bench / f).resolve().relative_to(self.work)), "scope": "repo",
                    "sha256": self.an.sha(self.bench / f)} for f in (netlist, bank)]
        env = {"netlist_sha256": closure[0]["sha256"], "netlist_closure": closure}
        if "monte_carlo" in request:
            env["monte_carlo"] = request["monte_carlo"]
        path = self.work / (f"hold/{name}/report.json" if held else f"{name}.report.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"corners": units, "environment": env}))

    def test_fixture_works_under_a_symlinked_tmpdir(self):
        (self.work / "real").mkdir()
        (self.work / "link").symlink_to(self.work / "real", target_is_directory=True)
        fixture = TrimGrader()
        self.addCleanup(fixture.doCleanups)
        with mock.patch.object(tempfile, "tempdir", str(self.work / "link")):
            fixture.setUp()
        fixture.put_job("sweep", [])

    def test_frequency_uses_the_period_count_of_the_measured_crossings(self):
        bank = sys.modules["make_requests"]  # the module the grader imports from
        for rise_b in (bank.RISE_B, bank.RISE_B + 2):
            with self.subTest(rise_b=rise_b), mock.patch.object(bank, "RISE_B", rise_b):
                an = load_script("analyze")
                rise = {c["name"]: int(re.search(r"RISE=(\d+)", c["spice"]).group(1))
                        for c in bank.meas_cards(1.2) if c["name"].startswith(("th_", "tl_"))}
                meas = {name: n / 16e6 for name, n in rise.items()}
                self.assertAlmostEqual(an.freq({"m": meas}), 16e6, delta=1e-3)
                self.assertAlmostEqual(an.freq_low({"m": meas}), 16e6, delta=1e-3)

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
        self.generate("cal", self.work)
        self.put_job("cal", [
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

    def mc_campaign(self, inputs, mc_corner="tt-typ-typ", calibration=None):
        codes = [126, 127, 128, 129]
        inputs.mkdir(exist_ok=True)
        (inputs / "mc_codes.json").write_text(json.dumps(codes))
        calibration = calibration or [{"corner": mc_corner.split("-"), "code": 123}]
        (inputs / "calibration.json").write_text(json.dumps(calibration))
        with mock.patch.object(self.req, "TYP", tuple(mc_corner.split("-"))):
            self.generate("hold", inputs)
        for tag in self.an.SWITCH_MODES:
            for vdd in self.an.HOLD_VDDS:
                centre, slope = (16e6, 0.02) if tag == "real" else (18e6, 0.015)
                f = centre * (1 + slope * (vdd - 1.2))
                self.put_job(f"supply_{tag}_{vdd:.2f}v",
                             [row("-".join(c["corner"]), c["code"], f, vdd=vdd) for c in calibration], held=True)
        for tag in self.an.MC_TAGS:
            for code in codes:
                name = f"mc_{tag}_{code}"
                suffix = "_mismatch" if tag == "mismatch" else ""
                mos, res, cap = mc_corner.split("-")
                cards = (f".lib /pdk/cornerMOSlv.lib mos_{mos}{suffix}\n"
                         f".lib /pdk/cornerRES.lib res_{res}{suffix}\n"
                         f".lib /pdk/cornerCAP.lib cap_{cap}{suffix}\n")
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
                    deck = self.work / "hold" / name / str(sample) / "corner.cir"
                    deck.parent.mkdir(parents=True, exist_ok=True)
                    deck.write_text(cards)
                    unit["artifacts"] = {"deck": str(deck)}
                    samples.append(unit)
                self.put_job(name, samples, held=True)

    def test_mismatch_grade_uses_the_request_generator_reference_corner(self):
        with mock.patch("make_requests.TYP", ("ff", "typ", "typ")):
            analyzer = load_script("analyze")
        self.mc_campaign(self.work, mc_corner="ff-typ-typ")
        analyzer.HERE = self.bench
        with contextlib.redirect_stdout(io.StringIO()):
            analyzer.cmd_final(self.work)
        grade = json.loads((self.work / "final_grades.json").read_bytes())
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
        with self.assertRaisesRegex(SystemExit, "mc_mismatch_126: .*model sections"):
            self.an.cmd_final(self.work)
        self.assertFalse(output.exists())
        # Even a report pointing at mismatch decks needs distinct measured draws.
        for code in range(126, 130):
            path = hold / f"mc_mismatch_{code}/report.json"
            report = json.loads(path.read_bytes())
            for unit in report["corners"]:
                sample = unit["monte_carlo"]["sample_index"]
                unit["artifacts"]["deck"] = str(path.parent / str(sample) / "corner.cir")
            path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, "indistinguishable"):
            self.an.cmd_final(self.work)
        self.assertFalse(output.exists())

    def test_mismatch_reports_cannot_stand_in_for_the_nominal_control(self):
        self.mc_campaign(self.work)
        hold = self.work / "hold"
        for code in range(126, 130):
            shutil.copyfile(hold / f"mc_mismatch_{code}/report.json", hold / f"mc_control_{code}/report.json")
        with self.assertRaisesRegex(SystemExit, "mc_control_126: .*model sections"):
            self.an.cmd_final(self.work)
        # Even a report with no saved .lib evidence contradicts a nominal
        # control if its replica measurements vary between draws at fixed code.
        for code in range(126, 130):
            path = hold / f"mc_control_{code}/report.json"
            report = json.loads(path.read_bytes())
            for unit in report["corners"]:
                unit.pop("artifacts")
            path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, "mc_control_126: nominal i_rp varies across samples"):
            self.an.cmd_final(self.work)
        self.assertFalse((self.work / "final_grades.json").exists())

    def test_missing_per_sample_section_evidence_withholds_comparison(self):
        self.mc_campaign(self.work)
        path = self.work / "hold/mc_control_128/7/corner.cir"
        path.unlink()
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_final(self.work)
        grade = json.loads((self.work / "final_grades.json").read_bytes())["mismatch"]
        self.assertEqual(grade["model_sections"]["status"], "unverified")
        reports = grade["model_sections"]["reports"]
        self.assertEqual(reports["mc_control_128"]["missing_samples"], [7])
        deck = self.work / "hold/mc_control_128/8/corner.cir"
        self.assertEqual(reports["mc_control_128"]["deck_sha256_by_sample"]["8"], self.an.sha(deck))
        self.assertEqual(grade["pairing"]["status"], "unverified")
        for tag in self.an.MC_TAGS:
            self.assertNotIn("steps_over_limit_samples", grade[tag])
            self.assertNotIn("steps_reversed_samples", grade[tag])
            self.assertIn("same_index_steps_pct", grade["per_sample"][tag][0])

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
                (self.work / report).write_text(json.dumps({**json.loads(original), "corners": units}))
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
        archived = ROOT / "sim/trim-bank" / TRIM_RECORD
        self.mc_campaign(inputs, calibration=json.loads((archived / "calibration.json").read_bytes()))
        shutil.copy(archived / "cal_predictions.json", inputs)
        (inputs / "final_grades.json").write_text('"stale grade"')
        self.generate("cal", inputs)
        predictions = json.loads((inputs / "cal_predictions.json").read_bytes())
        measured = json.loads((archived / "cal_measured_mhz.json").read_bytes())
        initial, topup, extra_units = [], [], []
        for p in predictions:
            corner = "-".join(p["corner"])
            for code, mhz in measured[corner].items():
                n = int(code)
                if n in p["codes"]:
                    initial.append(row(corner, n, mhz * 1e6))
                else:
                    topup.append(row(corner, n, mhz * 1e6))
                    extra_units.append(self.req.unit(*p["corner"], n, 1.2))
        self.req.write("cal_topup", self.req.request("bench.spice", extra_units, 0.1e-9, self.req.meas_cards(1.2)))
        self.put_job("cal", initial)
        self.put_job("cal_topup", topup)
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
        for name in ("sweep", "sweep_refined"):
            req_path = self.an.HERE / f"{name}.request.json"
            request = json.loads(req_path.read_bytes())
            units = []
            for u in request["corners"]["units"]:
                code = u["params"]["code"]
                units.append({**row(u["process"]["name"], code, 20e6 - 3e4 * code),
                              "temperature_c": u["temperature_c"]})
            self.put_job(name, units)
        for path in (*self.work.glob("*.report.json"), *self.work.glob("hold/*/report.json")):
            name = path.parent.name if path.name == "report.json" else path.name.removesuffix(".report.json")
            report = json.loads(path.read_text())
            remote = reported_jobs[0] if name == "cal_topup" else {"fleet": reported_jobs}
            report.setdefault("environment", {})["remote"] = remote
            path.write_text(json.dumps(report))
        record = self.work / "record"
        record.mkdir()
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

    def test_recollected_calibration_selects_from_both_hashed_reports(self):
        collector, record, _ = self.record_campaign()
        collector.collect(self.work, record)
        before = {p.name: p.read_bytes() for p in record.iterdir()}
        grades = json.loads(before["calibration.json"])
        measured = json.loads(before["cal_measured_mhz.json"])
        self.assertEqual(len(grades), 45)
        self.assertEqual(sum(len(fs) for fs in measured.values()), 826)
        for grade in grades:
            fs = measured["-".join(grade["corner"])]
            best = grade["code"]
            self.assertEqual(best, int(min(fs, key=lambda n: abs(fs[n] - 16))))
            self.assertEqual([grade[k] for k in ("f_prev_mhz", "f_mhz", "f_next_mhz")],
                             [fs[str(n)] for n in (best - 1, best, best + 1)])
            self.assertGreaterEqual(grade["f_prev_mhz"], 16)
            self.assertLessEqual(grade["f_next_mhz"], 16)

        corner = "tt-typ-typ"
        path = self.work / "cal.report.json"
        report = json.loads(path.read_bytes())
        for unit in report["corners"]:
            if unit["process"] == corner:
                n = unit["params"]["code"]
                unit["measurements"] = row(corner, n, measured[corner][str(n)] * 1.002e6)["measurements"]
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, "ran code 123, calibration holds 124"):
            collector.collect(self.work, record)
        self.assertEqual({p.name: p.read_bytes() for p in record.iterdir()}, before)

        # Supply jobs rerun at the new code can now be compared. The saved
        # selection in calm/ still points to code 123.
        grades[0]["code"] = 124
        self.mc_campaign(self.work / "rerun", calibration=grades)
        collector.collect(self.work, record)
        cal = json.loads((record / "calibration.json").read_bytes())
        final = json.loads((record / "final_grades.json").read_bytes())
        self.assertEqual(final["calibration"], cal)
        self.assertEqual(final["supply"][0]["code"], cal[0]["code"])
        self.assertEqual(cal[0]["code"], 124)
        self.assertEqual(json.loads((self.work / "calm/calibration.json").read_bytes())[0]["code"], 123)
        self.assertAlmostEqual(cal[0]["f_mhz"], 16.00595, places=5)
        self.assertAlmostEqual(cal[0]["f_prev_mhz"], 16.04025, places=5)
        self.assertAlmostEqual(cal[0]["f_next_mhz"], measured[corner]["125"] * 1.002)
        prov = json.loads((record / "provenance.json").read_bytes())
        self.assertEqual(prov["cal"]["report_sha256"], self.an.sha(path))

    def test_cal_and_final_grade_the_separate_reports_in_the_run_directory(self):
        self.record_campaign()
        inputs = self.work / "calm"
        shutil.copy(inputs / "cal_predictions.json", self.work)
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_cal(self.work)
        selected = json.loads((self.work / "calibration.json").read_bytes())
        self.assertEqual(len(selected), 45)
        self.assertEqual(selected[0]["code"], 123)
        with contextlib.redirect_stdout(io.StringIO()):
            self.an.cmd_final(self.work)
        output = self.work / "final_grades.json"
        self.assertEqual(json.loads(output.read_bytes())["calibration"], selected)
        selected[0]["f_prev_mhz"] += 0.1
        (self.work / "calibration.json").write_text(json.dumps(selected))
        with self.assertRaisesRegex(SystemExit, "differs from the measured calibration"):
            self.an.cmd_final(self.work)
        self.assertFalse(output.exists())

    def test_failed_topup_bracket_cannot_reuse_previous_calibration(self):
        collector, record, _ = self.record_campaign()
        path = self.work / "cal_topup.report.json"
        report = json.loads(path.read_bytes())
        name = report["corners"][0]["process"]
        for unit in report["corners"]:
            if unit["process"] == name:
                unit["status"] = "error"
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(SystemExit, f"no measured calibration bracket.*{name}"):
            collector.collect(self.work, record)
        self.assertEqual(list(record.iterdir()), [])

    def test_copied_real_supply_reports_cannot_grade_as_ideal(self):
        collector, record, _ = self.record_campaign()
        hold = self.work / "hold"
        for vdd in self.an.HOLD_VDDS:
            real = hold / f"supply_real_{vdd:.2f}v/report.json"
            ideal = hold / f"supply_ideal_{vdd:.2f}v/report.json"
            shutil.copyfile(real, ideal)
        with self.assertRaisesRegex(SystemExit, "supply_ideal_1.08v: .*another deck"):
            collector.collect(self.work, record)
        self.assertEqual(list(record.iterdir()), [])

    def test_wrong_temperature_bank_and_mc_schedule_are_rejected(self):
        self.mc_campaign(self.work)
        for name, fault, message in (("supply_ideal_1.32v", "temperature", "operating conditions"),
                                     ("supply_real_1.20v", "bank", "netlist closure"),
                                     ("mc_control_129", "seed", "Monte Carlo settings")):
            with self.subTest(name=name):
                path = self.work / f"hold/{name}/report.json"
                raw = path.read_bytes()
                report = json.loads(raw)
                if fault == "temperature":
                    report["corners"][0]["temperature_c"] = 50
                elif fault == "bank":
                    report["environment"]["netlist_closure"][1]["sha256"] = self.an.sha(self.bench / "ideal_trim.spice")
                else:
                    report["environment"]["monte_carlo"]["seed"] += 1
                path.write_text(json.dumps(report))
                with self.assertRaisesRegex(SystemExit, message):
                    self.an.cmd_final(self.work)
                self.assertFalse((self.work / "final_grades.json").exists())
                path.write_bytes(raw)

    def test_decks(self):
        req = load_script("make_requests")
        ideal = req.deck(1.2, ideal=True)
        self.assertIn("tf14 rcosc_trim_ideal", ideal)
        self.assertIn(".subckt rcosc_trim_ideal", req.ideal_bank())
        self.assertNotIn("v(vdd)", req.ideal_bank())
        save = req.deck(1.2, mc=True).splitlines()[-1]
        self.assertIn("i(vrp) i(vsp)", save)


class IntegratedTrim(unittest.TestCase):
    def setUp(self):
        # The core-period-split bench also has a script named analyze.py.
        with mock.patch.dict(sys.modules, {"analyze": load_script("analyze")}):
            self.core = load_script("core_campaign")
            with mock.patch.dict(sys.modules, {"core_campaign": self.core}):
                self.collect = load_script("collect_core")
                with mock.patch.dict(sys.modules, {"collect_core": self.collect}):
                    self.grade = load_script("grade_core")

    def test_original_bank_has_an_interior_code_closer_than_either_endpoint(self):
        record = self.core.HERE / "records/20261230-131945-5c49ccb"
        selections = self.core.calibration(record)
        endpoints = self.core.frequencies(self.core.read_stage(record, "range"))
        corners = set(self.core.CORNERS)
        self.assertEqual({tuple(row["corner"]) for row in selections}, corners)
        self.assertEqual(endpoints.keys(), corners)

        for row in selections:
            corner = tuple(row["corner"])
            with self.subTest(corner=corner):
                self.assertIn(row["code"], range(1, 255))
                self.assertLessEqual(abs(row["residual_pct"]), 0.1005)
                self.assertEqual(endpoints[corner].keys(), {0, 255})
                for frequency in endpoints[corner].values():
                    self.assertGreaterEqual(abs(frequency / 16e6 - 1) * 100, 2.1609)

    def test_topup_and_calibration_share_the_measured_bracket_rule(self):
        pick = self.core.analyze.bracketed_code
        f = self.core.analyze.F_TARGET
        self.assertEqual(pick({9: f + 2, 10: f, 11: f - 2}), 10)
        self.assertEqual(pick({9: f + 2, 10: f + 1, 11: f - 1, 12: f - 2}), 10)  # tie: lower code
        self.assertEqual(pick({9: f, 10: f, 11: f - 2}), None)  # lower of the tie lacks code 8
        self.assertEqual(pick({9: f, 10: f - 1, 11: f - 2}), None)  # endpoint-only
        self.assertEqual(pick({10: f, 11: f - 2}), None)
        self.assertEqual(pick({9: f - 2, 10: f, 11: f + 2}), None)
        self.assertEqual(pick({}), None)

    def test_nominal_current_multiplicities_include_one_physical_copy(self):
        for code in range(self.core.CODES):
            text = self.core.nominal_bank(code, False)
            gains = {state: 1 + int(gain) for state, gain in
                     re.findall(r"^F(on|off) vc 0 Vs\w+ (\d+)$", text, re.M)}
            self.assertEqual((gains.get("on", 0), gains["off"]), (code, 511-code))

    def test_one_different_unit_disables_nominal_grouping(self):
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "bank.spice"
            changed.write_text(NETLIST.read_text().replace(f"w={load_design().UNIT}", "w=1.35u", 1))
            with mock.patch.object(self.core, "BANK", str(changed)):
                with self.assertRaisesRegex(ValueError, "identical"):
                    self.core.nominal_bank(127, False)


    def test_boundary_pair_refuses_a_new_draw_or_an_unchanged_control_line(self):
        rows = []
        for mode in ("control", "mismatch"):
            for seed in range(3):
                scale = 1.0 if mode == "control" else 1 + 0.001 * seed
                for code in (127, 128):
                    rows.append(dict(id=f"{mode}-{seed}", pair_code=str(code), stdout_sha256=f"{mode}-{seed}",
                                     tc7=1.2 if code == 128 else 0, tf14=1.2 if code == 127 else 0,
                                     i_rp=-3e-5 * scale, i_cp=-3e-9 * scale, i_sw=-1e-5 * scale,
                                     rise10=1e-6, rise30=2.25e-6 + (code - 127) * 2.5e-9))
        # Solver-level variation at a rail is still the intended logic state.
        rows[-1]["tc7"] -= 2e-12
        grade = self.grade.mismatch_grades(rows)
        self.assertEqual(grade["mismatch"]["samples"], 3)
        self.assertEqual(grade["control"]["step_pct"]["stddev"], 0)
        physical = [{**r, "c_model": -r["i_cp"] * 1e-6} for r in rows]
        physical[-1]["i_cp"] *= 1.000024
        # The stand-in binds its capacitor signature to its sampled PDK parameter.
        self.grade.mismatch_grades(physical, cap_probe="c_model")
        physical[-1]["c_model"] *= 1.000024
        with self.assertRaisesRegex(ValueError, "pairing failed"):
            self.grade.mismatch_grades(physical, cap_probe="c_model")
        for changed, message in (({"i_cp": -2e-9}, "pairing failed"),
                                 ({"tc7": 0}, "segment controls"),
                                 ({"stdout_sha256": "other"}, "different logs")):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, message):
                self.grade.mismatch_grades([*rows[:-1], {**rows[-1], **changed}])

    def test_standin_and_transistor_mismatch_decks_bind_their_own_sections_and_circuits(self):
        for standin in (False, True):
            for mismatch in (False, True):
                deck = self.core.mismatch_deck(123, mismatch, standin)
                suffix = "_mismatch" if mismatch else ""
                sections = [line.split()[-1] for line in deck.splitlines() if line.startswith(".lib ")]
                self.assertEqual(sections, [name + suffix for name in ("mos_tt", "res_typ", "cap_typ")])
                self.assertEqual(deck.count(" cap_cmim w={0} l={0} m=1".format(load_design().UNIT)), 512)  # bank and probe
                self.assertIn("setseed 123\nreset\nforeach code 127 128\nalter Vcode = $code", deck)
                self.assertEqual(deck.count("\nreset\n"), 1)
                self.assertEqual("Xcore vdd" in deck, not standin)
                self.assertEqual("Bdrv drv" in deck, standin)

    def test_duplicate_or_unordered_crossings_cannot_grade_a_frequency(self):
        log = "\n".join(f"{name} = {int(name[-2:]) * 1e-7}" for name in self.collect.EDGES)
        self.assertAlmostEqual(self.core.frequency(self.collect.measurements(log, self.collect.EDGES)), 10e6)
        for bad in (log + "\nrise30 = 3e-6", log.replace("rise20", "rise30"),
                    log.replace("fall10 = 1e-06", "fall10 = 0.1")):
            with self.assertRaises(ValueError):
                self.collect.measurements(bad, self.collect.EDGES)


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
