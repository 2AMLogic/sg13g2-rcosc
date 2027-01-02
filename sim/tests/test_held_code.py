"""Regression cases for the held-code calibration, steady-state bisection and C5 grade."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest import mock

HELD = Path(__file__).resolve().parents[1] / "held-code"


def load_held_script(path, **dependencies):
    """Load one CLI by filename, keeping its imports and path changes local."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    script = importlib.util.module_from_spec(spec)
    search_path = sys.path.copy()
    with mock.patch.dict(sys.modules, dependencies):
        try:
            spec.loader.exec_module(script)
        finally:
            sys.path[:] = search_path
    return script


# Both the period-split and trim-bank benches import an analyze.py by name.
# Resolve the trim-bank chain once, then share it with the record scripts.
trim = {}
for name in ("make_requests", "analyze", "core_campaign", "collect_core"):
    trim[name] = load_held_script(HELD.parent / f"trim-bank/{name}.py", **trim)
steady = load_held_script(HELD / "steady.py")
h = load_held_script(HELD / "held_code.py", steady=steady, **trim)
pilot = load_held_script(HELD / "records/20261231-210000-52577ec/pilot.py", held_code=h)
attribution = load_held_script(HELD / "attribution.py", held_code=h)


VDD = {"1.08": 1.08, "1.20": 1.2, "1.32": 1.32}


def run(hz=h.F_TARGET, x=-0.3, drift=0.0, count=24):
    """One bisection run whose node average ends at x + 0.45 and moves by drift."""
    first = h.steady.LATE_US * 1e-6 + 0.5 / hz
    return dict(x=x, count=count, early=x + 0.45 - drift, late=x + 0.45, period=20 / hz,
                slip=h.steady.SAMPLE_STEP_S * hz / 16,
                rises=[first + i / hz for i in range(21)],
                lows=[0.0] * 20, highs=[1.32] * 20,
                low_times=[first + (i + 0.75) / hz for i in range(20)],
                high_times=[first + (i + 0.25) / hz for i in range(20)])


def bracket(hz=h.F_TARGET, half=2e-5):
    return [run(hz * (1 - half), -0.31, 1e-3), run(hz * (1 + half), -0.30, -1e-3)]


def row(name, runs):
    vdd = h.parse_id(name)[2]
    result = h.steady.bound(runs, vdd)
    return dict(id=name, evidence=json.dumps(runs),
                **{k: result.get(k, "") for k in h.FIELDS if k != "evidence"})


def transcript(runs):
    """What a deck of the present steady.py prints for these runs, half a cycle into each window."""
    text = ""
    for k, values in enumerate(runs):
        text += f"STEADY_RUN {k} {values['x']} {values['count']}\n"
        if values["count"] >= 21:
            cycle = values["period"] / 20
            for name, start in (("early", h.steady.EARLY_US), ("late", h.steady.LATE_US)):
                first = start * 1e-6 + cycle / 2
                last = first + 16 * cycle
                text += (f"{name}a  =  {first!r}\n{name}b  =  {last!r}\n"
                         f"{name}  =  {values[name]!r} from=  {first!r} to=  {last!r}\n")
            text += f"period  =  {values['period']!r} targ=  {first + 20 * cycle!r} trig=  {first!r}\n"
            for i in range(21):
                text += f"r{i}  =  {first + i * cycle!r}\n"
            printed = dict(values)
            for i in range(20):
                for level, key in (("lo", "low"), ("hi", "high")):
                    value = printed[f"{level}{i}"] = values[key + "s"][i]
                    text += f"{level}{i}  =  {value!r} at=  {values[key + '_times'][i]!r}\n"
            text += "".join(f"{n} = {printed[n]!r}\n" for n in h.steady.VALUES)
    return text + "STEADY_DONE\n"


def stand_in(title, vdd):
    """A unit's deck as far as the collectors read it: its title and control block."""
    return f"{title}\n.control\n{h.preamble()}{h.steady.control(vdd)}{h.END}"


def started(deck, vdd, temp):
    """What ngspice prints for the circuit and the conditions of an analysis."""
    return (f"Circuit: {deck.partition(chr(10))[0].lower()}\n"
            f"Doing analysis at TEMP = {temp:.6f} and TNOM = 27.000000\n"
            f"Node                                  Voltage\n----                                  -------\n"
            f"vdd                                       {vdd:g}\n")


TITLE = "* Held-code point tt/typ/typ, code 61, 1.2 V, 25 C"
DECK = h.signed(stand_in(TITLE, 1.2))
CIRCUIT = started(DECK, 1.2, 25)


class HistoricalAttribution(unittest.TestCase):
    def test_substitutions_require_the_original_timing_resistor(self):
        core = h.BASE_CORE.read_text()
        for edit in (attribution.ideal_resistor, attribution.step_window):
            with self.subTest(edit=edit.__name__), self.assertRaisesRegex(ValueError, "single.*rppd"):
                edit(core)

    def test_original_resistor_is_idealized_or_shortened(self):
        baseline = """XXRt drv cap 0 rppd w=0.5u l=78u m=1 b=0
XXR1 vdd vh 0 rhigh w=0.5u l=88u m=1 b=0
XXR2 vh vl 0 rhigh w=0.5u l=88u m=1 b=0
XXR3 vl vss 0 rhigh w=0.5u l=88u m=1 b=0
"""
        self.assertEqual(attribution.ideal_resistor(baseline).splitlines()[0], "Rt drv cap 39.74k")
        self.assertEqual(attribution.step_window(baseline).splitlines()[0],
                         "XXRt drv cap 0 rppd w=0.5u l=50u m=1 b=0")


class HeldCodeGrading(unittest.TestCase):
    def setUp(self):
        self.codes = dict.fromkeys(h.core.CORNERS, 61)
        self.grid = [row(h.point_id(c, 61, v, t), bracket())
                     for c, v, t in product(h.core.CORNERS, h.VDDS, h.TEMPS)]

    def change(self, index, runs):
        self.grid[index] = row(self.grid[index]["id"], runs)

    def test_requires_45_interior_codes_and_1080_unique_points(self):
        result = h.grade(self.grid, self.codes)
        self.assertEqual(result["bounded_points"], 1080)
        for outcome in result["bounds"].values():
            self.assertFalse(outcome["pass"])
            self.assertEqual(outcome["status"], "provisional")
            self.assertEqual(outcome["failing_points"], 0)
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
        weak[0]["highs"][17] = 0.80
        self.change(0, weak)
        self.change(24, [run(count=0)])
        self.change(25, [run(drift=0.0), run(drift=-1e-3)])
        self.change(26, [run(count=16)])
        self.change(48, bracket(h.F_TARGET * 0.975, 1e-4))  # straddles -2.5 %
        self.change(-1, bracket(15.7e6))
        result = h.grade(self.grid, self.codes)
        wide, tight = (result["bounds"][s] for s in ("0.025", "0.012"))
        self.assertEqual((wide["failing_points"], wide["provisional_misses"]), (5, 0))
        self.assertEqual((tight["failing_points"], tight["provisional_misses"]), (6, 2))
        self.assertEqual(sorted(p["reason"] for p in wide["failures"]),
                         ["insufficient_cycles", "interval_straddles_bound", "no_oscillation",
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
                for c, n in product(h.core.CORNERS, range(h.core.CODES))]
        self.assertEqual(set(h.select_codes(rows).values()), {60})
        with self.assertRaisesRegex(ValueError, "distinct"):
            h.select_codes(rows[:-1])
        for n in (60, 61):
            rows[n] = row(rows[n]["id"], bracket(h.F_TARGET))
        with self.assertRaisesRegex(ValueError, "not resolved"):
            h.select_codes(rows)

    def test_tie_rule_applies_at_exact_and_touching_distances(self):
        f = h.F_TARGET
        self.assertEqual(h.nearest_candidates({60: (f, f), 61: (f, f)}), [60])
        self.assertEqual(h.nearest_candidates({60: (f + 1, f + 2), 61: (f + 2, f + 3)}), [60])
        self.assertEqual(h.nearest_candidates({60: (f + 2, f + 3), 61: (f + 1, f + 2)}), [60, 61])


class PilotReport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.corner = ("ss", "wcs", "typ")
        self.name = "revised"
        self.grid = [row(h.point_id(*p), bracket()) for p in h.grid_points({self.corner: 48})]
        self.write_stage("grid", self.grid)
        self.cal = [row(h.point_id(self.corner, code, 1.2, 25), bracket(h.F_TARGET + offset, 4e-5))
                    for code, offset in enumerate((85000, 21000, -23000, -65000), 47)]
        self.write_stage("cal", self.cal)
        ranges = mock.patch.object(pilot, "calibration_ranges", return_value={self.corner: range(47, 51)})
        ranges.start()
        self.addCleanup(ranges.stop)

    def write_stage(self, stage, rows):
        stage_dir = self.work / self.name / stage
        stage_dir.mkdir(parents=True, exist_ok=True)
        h.write_rows(stage_dir / "rows.csv", rows)

    def test_ambiguous_extreme_reports_held_code_and_rejects_stale_grid(self):
        result = pilot.summary(self.work, self.name)
        self.assertEqual(result["status"], "provisional")
        self.assertEqual(result["corners"]["ss-wcs-typ"]["nearest_candidates"], [48, 49])
        self.assertEqual(result["min"]["conditional_on_code"], 48)
        self.cal[2] = row(self.cal[2]["id"], bracket(h.F_TARGET - 5000))
        self.write_stage("cal", self.cal)
        with self.assertRaisesRegex(ValueError, "24 distinct"):
            pilot.summary(self.work, self.name)

    def test_grid_rejects_duplicate_and_wrong_operating_points(self):
        points = [
            self.grid[1]["id"],
            h.point_id(self.corner, 48, 1.09, -40),
            h.point_id(self.corner, 48, 1.08, -41),
            h.point_id(("tt", "typ", "typ"), 48, 1.08, -40),
        ]
        for point in points:
            with self.subTest(point=point):
                self.write_stage("grid", [dict(self.grid[0], id=point), *self.grid[1:]])
                with self.assertRaisesRegex(ValueError, "24 distinct"):
                    pilot.summary(self.work, self.name)

    def test_retry_must_replace_a_distinct_unbracketed_point(self):
        retry = self.grid[0]
        self.grid[0] = row(retry["id"], [run(drift=0)])
        self.write_stage("grid", self.grid)
        self.write_stage("retry", [retry])
        self.assertEqual(pilot.summary(self.work, self.name)["statuses"], {"converged": 24})
        for bad in ([retry, retry], [self.grid[1]]):
            self.write_stage("retry", bad)
            with self.assertRaisesRegex(ValueError, "distinct unbracketed"):
                pilot.summary(self.work, self.name)

    def test_retry_only_submits_a_new_lower_start(self):
        point = self.grid[0]["id"]
        current = dict(pilot.grid_entries(self.work, self.name))[point]
        with mock.patch.object(h.steady, "X_LOW", -0.6):
            original = dict(pilot.grid_entries(self.work, self.name))[point]
        self.grid[0] = dict(row(point, [run(x=-0.6)]), deck_sha256=h.collector.sha(original.encode()))
        self.write_stage("grid", self.grid)
        self.assertEqual(dict(pilot.retry_entries(self.work, self.name)), {point: current})
        with mock.patch.object(h, "deck", return_value=original):
            self.assertEqual(list(pilot.retry_entries(self.work, self.name)), [])

        # A template change alone can't justify another run at the same start.
        for deck in (current + "* older template\n", current):
            self.grid[0] = dict(row(point, [run(x=-0.9)]), deck_sha256=h.collector.sha(deck.encode()))
            self.write_stage("grid", self.grid)
            self.assertEqual(list(pilot.retry_entries(self.work, self.name)), [])
        with mock.patch.object(sys, "argv", ["pilot.py", "retry", str(self.work), self.name]):
            pilot.main()
            retry = self.work / self.name / "retry"
            self.assertFalse(retry.exists())
            self.assertEqual(pilot.summary(self.work, self.name)["statuses"]["unbracketed"], 1)
            # A caller chaining submission to success must not submit an old request.
            retry.mkdir()
            (retry / "request.json").write_text(json.dumps({"decks": [{"id": point}]}))
            with self.assertRaisesRegex(SystemExit, "No eligible decks"):
                pilot.main()


class HeldCodeCollector(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.w = Path(tmp.name)
        # Both outer starts, and a span the deck stops at.
        self.runs = [dict(r, x=x) for x, r in zip((h.steady.X_LOW, h.steady.X_HIGH), bracket())]
        self.install_unit("tt-typ-typ-061-1.20-+025", DECK.encode(), (CIRCUIT + transcript(self.runs)).encode())

    def install_unit(self, name, deck, stdout, stderr=b""):
        self.name = name
        self.unit = self.w / "out" / name
        self.unit.mkdir(parents=True, exist_ok=True)
        filename = name + ".spice"
        for parent in (self.w, self.unit):
            (parent / filename).write_bytes(deck)
        self.result = dict(id=name, status="pass", deck_sha256=h.collector.sha(deck),
                           timed_out=False, exit_code=0, missing_outputs=[])
        self.write_unit(self.result)
        (self.w / "request.json").write_text(json.dumps({"decks": [{"id": self.name, "deck": filename}]}))
        (self.w / "report.json").write_text(json.dumps(dict(engine="ngspice", status="pass",
                                                             passed=1, unit_count=1, units=[self.result])))
        (self.unit / "stdout.bin").write_bytes(stdout)
        (self.unit / "stderr.bin").write_bytes(stderr)
        self.csv = self.w / "rows.csv"

    def write_unit(self, result, **stamp):
        (self.unit / "unit.json").write_text(json.dumps(
            {"result": result, "worker_pdk": dict(h.collector.WORKER_PDK, **stamp)}))

    def test_worker_status_diagnostics_and_executed_deck_are_mandatory(self):
        h.collect(self.w, self.csv)
        self.assertEqual(h.assess(h.read(self.csv)[0])[0], "converged")
        for edits in (dict(status="error"), dict(exit_code=1), dict(timed_out=True),
                      dict(missing_outputs=["out"]), dict(deck_sha256="stale"),
                      dict(exit_code=False), dict(timed_out=None), dict(missing_outputs=None)):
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

    def test_a_unit_of_another_pdk_or_of_none_is_refused(self):
        h.collect(self.w, self.csv)
        for stamp in (dict(stamp_sha256="0" * 64), dict(variant="ihp-sg13cmos5l"), dict(stamp_scheme="other")):
            self.write_unit(self.result, **stamp)
            with self.subTest(stamp=stamp), self.assertRaisesRegex(ValueError, "worker PDK"):
                h.collect(self.w, self.csv)
        (self.unit / "unit.json").write_text(json.dumps({"result": self.result}))
        with self.assertRaisesRegex(ValueError, "no worker PDK stamp"):
            h.collect(self.w, self.csv)
        # The shared reader still takes a local run, which has no worker.
        h.collector.checked_streams(self.unit, self.name, self.result["deck_sha256"])

    def test_the_campaign_collector_replays_the_decks_decisions(self):
        (self.unit / "stdout.bin").write_text(CIRCUIT + transcript(self.runs[:1]))
        with self.assertRaisesRegex(ValueError, "its rules continue at -0.1 V"):
            h.collect(self.w, self.csv)

    def test_the_campaign_refuses_missing_or_conflicting_circuit_titles(self):
        log = self.unit / "stdout.bin"
        log.write_text(CIRCUIT * 2 + transcript(self.runs))
        h.collect(self.w, self.csv)
        # The first is the same point simulated from a deck that differs below its title.
        other = h.signed(DECK.replace("TD=6u", "TD=7u")).partition("\n")[0].lower()
        for title in (f"Circuit: {other}\n", "", CIRCUIT.replace("1.2 v", "1.32 v"), CIRCUIT + CIRCUIT.replace("tt/", "ff/")):
            with self.subTest(title=title), self.assertRaisesRegex(ValueError, "circuit title"):
                log.write_text(title + transcript(self.runs))
                h.collect(self.w, self.csv)
        # Matching deck and transcript titles must still agree with the request.
        self.install_unit("ff-typ-typ-061-1.20-+025", DECK.encode(), (CIRCUIT + transcript(self.runs)).encode())
        with self.assertRaisesRegex(ValueError, "circuit title"):
            h.collect(self.w, self.csv)

    def test_the_campaign_refuses_a_transcript_at_other_conditions(self):
        # The title and hash are those of the point. Only the analyses differ.
        for name, log in (("supply", CIRCUIT.replace("  1.2\n", "  1.32\n")),
                          ("temperature", CIRCUIT.replace("TEMP = 25.0", "TEMP = 125.0")),
                          ("one analysis of two", CIRCUIT + CIRCUIT.replace("  1.2\n", "  1.32\n"))):
            self.assertNotIn(log, (CIRCUIT, CIRCUIT * 2))
            (self.unit / "stdout.bin").write_text(log + transcript(self.runs))
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "the transcript ran at"):
                h.collect(self.w, self.csv)
        (self.unit / "stdout.bin").write_text(CIRCUIT.partition("\n")[0] + "\n" + transcript(self.runs))
        with self.assertRaisesRegex(ValueError, "an operating point for every analysis"):
            h.collect(self.w, self.csv)

    def test_the_campaign_refuses_a_control_block_it_did_not_generate(self):
        edits = {"supply": ("\n  reset\n", "\n  reset\n  alter vdd dc = 1.32\n"),
                 "device": ("\n  reset\n", "\n  reset\n  alter cpar = 60f\n"),
                 "level": ("=0.6 ", "=0.54 "),
                 "before": ("set num_threads=1\n", "set num_threads=1\noption temp=125\n"),
                 "after": ("echo STEADY_DONE\n", "echo STEADY_DONE\nalter vdd dc = 1.32\n"),
                 "second block": (".endc\n.end\n", ".endc\n.control\nrun\n.endc\n.end\n")}
        for name, edit in edits.items():
            deck = h.signed(DECK.replace(*edit))
            self.assertNotEqual(deck, DECK)
            self.install_unit(self.name, deck.encode(),
                              (started(deck, 1.2, 25) + transcript(self.runs)).encode())
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "control block is not one generated"):
                h.collect(self.w, self.csv)

    def test_a_late_window_leaves_a_row_without_a_frequency(self):
        cycle = self.runs[0]["period"] / 20
        log = transcript(self.runs)
        first = h.steady.EARLY_US * 1e-6 + cycle / 2
        for late in (cycle, 40 * cycle):
            # The crossing and the edge of its average, in the first run.
            shifted = log.replace(f"=  {first!r}", f"=  {first + late!r}", 2)
            self.assertNotEqual(shifted, log)
            shifted = shifted.replace(f"=  {first + 16 * cycle!r}", f"=  {first + late + 16 * cycle!r}", 2)
            (self.unit / "stdout.bin").write_text(CIRCUIT + shifted)
            h.collect(self.w, self.csv)
            self.assertEqual(h.assess(h.read(self.csv)[0]), ("mistimed_windows", None))
        h.make_row(self.name, log, DECK)
        with self.assertRaisesRegex(ValueError, "one finite earlyb"):
            h.make_row(self.name, log.replace("earlyb", "gone"), DECK)

    def test_rejects_truncated_nonfinite_and_out_of_sequence_transcripts(self):
        good = transcript(bracket())
        for log in (good.replace("STEADY_DONE", ""), good.replace("lo11 = 0.0", "lo11 = nan", 1),
                    good.replace("late =", "gone =", 1), good.replace("STEADY_RUN 1", "STEADY_RUN 3"),
                    "STEADY_DONE\n"):
            with self.assertRaises(ValueError):
                h.make_row(self.name, log, DECK)

    def test_both_averages_need_one_finite_measurement_agreeing_with_the_vector(self):
        log = transcript(self.runs)
        for name in ("early", "late"):
            line = next(s for s in log.splitlines() if s.startswith(f"{name}  ="))
            value = self.runs[0][name]
            replace = lambda v: line.replace(f"{value!r} from=", f"{v!r} from=")
            # The measured result may have more digits than its vector. It
            # must never replace the value actually used by the deck.
            rounded = log.replace(line, replace(value * (1 + 4e-7)))
            self.assertEqual(h.steady.read_runs(rounded)[0][name], value)
            for bad in ("", line + "\n" + line, replace(float("nan")), replace(float("inf")),
                        replace(value * (1 + 6e-7))):
                with self.subTest(name=name, bad=bad), self.assertRaisesRegex(ValueError, name):
                    h.steady.read_runs(log.replace(line, bad))

    def test_swing_needs_both_extrema_strictly_inside_each_bounding_cycle(self):
        good = h.make_row(self.name, transcript(self.runs), DECK)
        self.assertTrue(good["swing"])
        for side, key in ((0, "low_times"), (1, "high_times")):
            for offset in (-1e-12, 0, 1e-12):
                runs = bracket()
                edge = runs[side]["rises"][3 + side]
                runs[side][key][3] = edge + offset
                row_ = h.make_row(self.name, transcript(runs), DECK)
                self.assertEqual((row_["f_low"], row_["f_high"]), (good["f_low"], good["f_high"]))
                inside = offset > 0 if side == 0 else offset < 0
                self.assertEqual(row_["swing"], inside)
                if not inside:
                    self.assertEqual(h.assess(row_), ("swing_below_10_90", None))

    def test_bisection_crossings_must_match_its_measured_window(self):
        text = transcript(self.runs)
        for field in ("r0", "r16", "r20"):
            line = next(s for s in text.splitlines() if s.startswith(field + " "))
            other = text.replace(line, f"{field}  =  {float(line.split()[-1]) + 1e-12!r}")
            with self.assertRaisesRegex(ValueError, "not those of its frequency"):
                h.make_row(self.name, other, DECK)
        self.runs[0]["low_times"][2] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite timed"):
            h.make_row(self.name, transcript(self.runs), DECK)

    def test_all_drift_bounds_must_admit_a_common_equilibrium(self):
        # The nodes are within 1 mV, where the monotonicity check allows noise.
        # The final two runs alone form a valid bracket in both cases.
        last = [run(16e6, -0.3001, 1e-3), run(16e6, -0.3000, -1e-3)]
        for earlier in (run(16.008e6, -0.3002, 1e-3), run(16e6, -0.3002, -1e-3)):
            with self.subTest(earlier=earlier["period"]), self.assertRaisesRegex(ValueError, "inverted"):
                h.make_row(self.name, transcript([earlier, *last]), DECK)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
    def test_collects_generated_slow_endpoint_with_its_off_group(self):
        # Only the PDK device models and oscillator are replaced. The bench
        # generates the real bank topology, initial condition and measurements.
        stand_in = """\
.subckt rcosc_core vdd vss out vc params: ctim_l=9.5u
Vvc vc vss 0
Vout out vss PULSE(0 1.2 5n 1n 1n 50n 108.75n)
.ends
.subckt cap_cmim top bottom params: w=1.5u l=1.5u m=1
Cplate top bottom 1p
.ends
.subckt sg13_lv_nmos d g s b params: w=0.5u l=0.13u ng=1 m=1
Bleak d s I={v(g,s)>0.6 ? v(d,s)/100 : (v(d,s)+0.35)/1e8}
.ends
"""
        corner = ("ss", "wcs", "wcs")
        code = 255
        with mock.patch.object(h.core, "model_cards", return_value=""), mock.patch.object(h.core, "PRELOADS", ""):
            deck = h.deck(stand_in, corner, code)
        self.assertIn("Foff vc 0 Vsoff 255", deck)
        self.assertIn(".ic v(vc)=0 v(boff)={x0}", deck)
        path = self.w / "endpoint.spice"
        path.write_text(deck)
        sim = subprocess.run(["ngspice", "-b", path.name], cwd=self.w,
                             capture_output=True, check=True, timeout=60)
        self.install_unit(h.point_id(corner, code, 1.2, 25), path.read_bytes(), sim.stdout, sim.stderr)
        with mock.patch.object(h.core, "PRELOADS", ""):
            h.collect(self.w, self.csv)
        collected, = h.read(self.csv)
        status, interval = h.assess(collected)
        self.assertEqual(status, "converged")
        self.assertLess(interval[0], 1 / 108.75e-9)
        self.assertGreater(interval[1], 1 / 108.75e-9)


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class NgspiceBisection(unittest.TestCase):
    """An ideal oscillator whose frequency follows a slowly leaking node."""

    REST, START, F0 = -0.34, -0.6, 16e6

    def simulate(self, tau, phase_current):
        deck = ("slow node\nVdd vdd 0 1.2\nRdd vdd 0 1k\n"
                f".param x0={self.START}\n.ic v(boff)={{x0}} v(phase)=0\n"
                f"Vrest rest 0 {self.REST}\nCb boff 0 1p\nRb boff rest {tau / 1e-12:g}\n"
                f"Bph 0 phase I={phase_current}\nCph phase 0 1\n"
                "Bsig out 0 V=min(max(0.6+3*sin(6.283185307179586*v(phase)),0),1.2)\n"
                "Rout out 0 1k\n.control\n" + h.steady.control(1.2) + "quit\n.endc\n.end\n")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "slow.spice").write_text(deck)
            p = subprocess.run(["ngspice", "-b", "slow.spice"], cwd=tmp, text=True,
                               capture_output=True, check=True, timeout=600)
        return h.steady.read_runs(p.stdout)

    def bisect(self, tau, gain):
        runs = self.simulate(tau, f"{self.F0:g}*(1+{gain}*v(boff))")
        return runs, h.steady.bound(runs, 1.2)

    def test_cumulative_frequency_reversal_rejects_apparent_convergence(self):
        # Each adjacent drop is under 100 ppm, but the early rising runs already
        # exceed the final upper bound. At equilibrium the source is 16.008 MHz.
        current = ("pwl(v(boff), -0.90,16005600, -0.50,16004200, -0.40,16002700,"
                   " -0.35,16001200, -0.34,16008000, -0.325,16001500,"
                   " -0.30,16015000, -0.10,16017000)")
        runs = self.simulate(500e-6, current)
        with self.assertRaisesRegex(ValueError, "not monotone"):
            h.steady.bound(runs, 1.2)

    def test_two_agreeing_early_windows_are_not_the_steady_state(self):
        # tau = 1.5 ms: windows a few us apart agree far inside 20 ppm while the
        # node is still 0.25 V, or 2500 ppm, from its rest voltage.
        runs, result = self.bisect(1.5e-3, 0.01)
        steady = self.F0 * (1 + 0.01 * self.REST)
        release = 20 / runs[0]["period"]
        self.assertGreater(steady / release - 1, 2e-3)
        self.assertLessEqual(result["f_low"], steady * (1 + 2e-6))
        self.assertGreaterEqual(result["f_high"], steady * (1 - 2e-6))
        self.assertEqual(result["status"], "too_wide")

    def test_converges_and_refuses_a_drift_too_slow_to_resolve(self):
        _, result = self.bisect(20e-6, 0.02)
        self.assertEqual(result["status"], "converged")
        steady = self.F0 * (1 + 0.02 * self.REST)
        self.assertLessEqual(result["f_low"], steady * (1 + 2e-6))
        self.assertGreaterEqual(result["f_high"], steady * (1 - 2e-6))
        _, result = self.bisect(1.0, 0.01)
        self.assertEqual(result["status"], "unbracketed")
        self.assertNotIn("f_low", result)

    def test_short_measurement_window_is_distinct_from_silence(self):
        for frequency, expected in ((4e6, "insufficient_cycles"), (0, "no_oscillation")):
            with self.subTest(frequency=frequency), mock.patch.object(self, "F0", frequency):
                _, result = self.bisect(100e-6, 0.02)
                self.assertEqual(result, {"status": expected})


if __name__ == "__main__":
    unittest.main()
