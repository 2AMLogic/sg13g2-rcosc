"""Regression cases for the supply-compensation record's two collectors (#48).

Both collectors once let a failed measurement look usable: the real-bank report
dropped points with no interval, and the ideal-capacitor table keyed units by
directory name and skipped incomplete ones. Every point a request attempts must
stay visible, and every row must come from a verified unit.
"""

import contextlib
import csv
import io
import json
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_held_code import HELD, bracket, h, load_held_script, run, stand_in, started, transcript

RECORD = HELD / "records/20270101-035000-supcomp"


def load_collectors():
    confirm = load_held_script(RECORD / "confirm.py", held_code=h)
    screen = load_held_script(RECORD / "screen.py", collect_core=h.collector, core_campaign=h.core)
    return confirm, screen


confirm, screen = load_collectors()


class RecordImports(unittest.TestCase):
    def test_imports_preserve_other_benches_and_do_not_run_git(self):
        names = ("analyze", "make_requests", "core_campaign", "collect_core",
                 "held_code", "confirm", "screen")
        other = dict.fromkeys(names, mock.sentinel.other_bench)
        path = sys.path.copy()
        with mock.patch.dict(sys.modules, other), mock.patch("subprocess.run") as command:
            bank, ideal = load_collectors()
            command.assert_not_called()
            self.assertIs(bank.h, h)
            self.assertIs(ideal.core, h.core)
            self.assertIs(ideal.collector, h.collector)
            self.assertEqual(sys.path, path)
            for name in names:
                self.assertIs(sys.modules[name], other[name])


def stand_in_deck(name):
    if name in screen.UNITS:
        return stand_in(f"* {name}", 1.2).encode()
    point = h.parse_id(name)
    return h.signed(stand_in(h.point_title(*point), point[2])).encode()


def install(directory, name, stdout, deck=None, result=None):
    """One completed klt unit, deck copy included, as the collectors expect it."""
    if deck is None:
        deck = stand_in_deck(name)
        _, _, vdd, temp = (None, None, 1.2, 25) if name in screen.UNITS else h.parse_id(name)
        stdout = started(deck.decode(), vdd, temp) + stdout
    (directory / f"{name}.spice").write_bytes(deck)
    unit = directory / "out" / name
    unit.mkdir(parents=True, exist_ok=True)
    (unit / f"{name}.spice").write_bytes(deck)
    (unit / "stdout.bin").write_text(stdout)
    (unit / "stderr.bin").write_bytes(b"")
    passing = dict(id=name, status="pass", deck_sha256=h.collector.sha(deck),
                   timed_out=False, exit_code=0, missing_outputs=[])
    (unit / "unit.json").write_text(json.dumps(
        {"result": {**passing, **(result or {})}, "worker_pdk": h.collector.WORKER_PDK}))


class ConfirmReport(unittest.TestCase):
    """The real-bank report must account for every point the requests attempted."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.runs = {}
        for first, corner, code, vdd, temp in confirm.points():
            # Distinct calibration frequencies, so the nearest code resolves to the held one.
            held = confirm.CODES["-".join(corner)]
            calibration = (vdd, temp) == (1.2, 25)
            runs = bracket(h.F_TARGET + (code - held - 0.4) * 2e4, 0) if calibration else bracket()
            self.runs[h.point_id(corner, code, vdd, temp)] = ("priority" if first else "rest", runs)
        self.write()

    def write(self, results=None):
        for label in ("priority", "rest"):
            directory = self.work / label
            shutil.rmtree(directory, ignore_errors=True)
            directory.mkdir(parents=True)
            decks = []
            for name, (where, runs) in self.runs.items():
                if where != label:
                    continue
                decks.append({"id": name, "deck": f"{name}.spice"})
                if label == "priority":  # rest/ was generated and never submitted
                    install(directory, name, transcript(runs), result=(results or {}).get(name))
                else:
                    (directory / f"{name}.spice").write_bytes(stand_in_deck(name))
            (directory / "request.json").write_text(json.dumps({"decks": decks}))

    def summary(self):
        out = self.work / "report"
        with contextlib.redirect_stdout(io.StringIO()):
            confirm.report(self.work, out)
        return json.loads((out / "summary.json").read_text())

    def test_every_attempted_point_is_bounded_invalid_or_unsubmitted(self):
        summary = self.summary()
        self.assertEqual((summary["attempted"], summary["measured"], summary["bounded"]),
                         (155, 70, 70))
        self.assertEqual((summary["invalid"], summary["not_run"]), ([], 85))
        for corner in summary["corners"].values():
            self.assertEqual(corner["calibration"], dict(attempted=8, bounded=8, invalid=[], not_run=0))
            self.assertEqual(corner["grid"], dict(attempted=24, bounded=7, invalid=[], not_run=17))
            self.assertEqual(corner["nearest_candidates"], [corner["held_code"]])
            self.assertTrue(corner["nearest_resolved"])

    def test_a_measured_point_with_no_oscillation_stays_in_the_summary(self):
        name = h.point_id(("ss", "bcs", "wcs"), 93, 1.08, -40)
        self.runs[name] = ("priority", [run(count=0)])
        self.write()
        summary = self.summary()
        invalid = [{"id": name, "reason": "no_oscillation"}]
        self.assertEqual(summary["invalid"], invalid)
        self.assertEqual((summary["attempted"], summary["measured"], summary["bounded"]),
                         (155, 70, 69))
        grid = summary["corners"]["ss-bcs-wcs"]["grid"]
        self.assertEqual(grid, dict(attempted=24, bounded=6, invalid=invalid, not_run=17))

    def test_an_unmeasurable_candidate_leaves_the_nearest_code_unresolved(self):
        name = h.point_id(("ss", "bcs", "wcs"), 92, 1.2, 25)
        for runs, reason in (([run(count=16)], "insufficient_cycles"),
                             ([run(drift=0.0), run(drift=-1e-3)], "unbracketed")):
            with self.subTest(reason=reason):
                self.runs[name] = ("priority", runs)
                self.write()
                corner = self.summary()["corners"]["ss-bcs-wcs"]
                self.assertEqual(corner["calibration"], dict(
                    attempted=8, bounded=7, invalid=[{"id": name, "reason": reason}], not_run=0))
                # Code 93 is still nearest among the seven that measured.
                self.assertEqual(corner["nearest_candidates"], [93])
                self.assertFalse(corner["nearest_resolved"])
                self.assertEqual(corner["grid"]["bounded"], 7)

    def test_an_unreadable_unit_is_reported_rather_than_skipped(self):
        name = h.point_id(("tt", "typ", "typ"), 86, 1.32, 125)
        for edits in (dict(exit_code=1), dict(status="error"), dict(timed_out=True),
                      dict(deck_sha256="stale")):
            with self.subTest(edits=edits):
                self.write(results={name: edits})
                summary = self.summary()
                self.assertEqual(summary["measured"], 69)
                invalid, = summary["invalid"]
                self.assertEqual(invalid["id"], name)
                self.assertTrue(invalid["reason"].startswith("unreadable"), invalid["reason"])
                self.assertEqual(summary["corners"]["tt-typ-typ"]["grid"]["bounded"], 6)


class ScreenTable(unittest.TestCase):
    """The ideal-capacitor table must come from the request's own verified units."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.published = (RECORD / "screen.csv").read_text()
        self.logs = {unit: "" for unit in screen.UNITS}
        for row in csv.DictReader(io.StringIO(self.published)):
            unit = f"{row['variant']}--{row['corner']}"
            self.logs[unit] += (f"IDD {row['vdd']} {row['temp']} {row['idd_a']}\n"
                                f"PT {row['vdd']} {row['temp']} {row['f_hz']} 0.4 0.8 {row['cext_f']}\n")
        self.write()

    def write(self, units=None):
        shutil.rmtree(self.work / "out", ignore_errors=True)
        decks = []
        for unit, log in (units or self.logs).items():
            install(self.work, unit, log)
            decks.append({"id": unit, "deck": f"{unit}.spice"})
        (self.work / "request.json").write_text(json.dumps({"decks": decks}))

    def table(self, *directories, stream=None):
        argv = ["screen.py", "table", *(directories or [str(self.work)])]
        if stream is None:
            stream = io.StringIO()
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(stream):
            screen.main()
        return stream.getvalue()

    def test_round_trips_the_published_table_through_synthetic_units(self):
        self.assertEqual(self.table(), self.published)

    def test_replays_the_archived_screen_byte_for_byte(self):
        with tarfile.open(RECORD / "screen-rerun.tar.xz") as archive:
            archive.extractall(self.work, filter="data")
        rerun = self.work / "screen"
        self.assertEqual(self.table(str(rerun)).encode(), (rerun / "rerun.csv").read_bytes())

    def test_rejects_invalid_measurements_before_writing_the_table(self):
        unit = "final--ss-bcs-wcs"
        log = self.logs[unit]
        # The cold, low-supply point is the compensated screen's only miss.
        self.assertIn("PT 1.08 -40 15595100.0 0.4 0.8 6.91875e-13", log)
        for original, bad in (
            ("15595100.0", "NaN"), ("15595100.0", "inf"), ("15595100.0", "0"),
            ("15595100.0", "-1"), ("0.4", "-inf"), ("0.8", "failed"),
            ("6.91875e-13", "NaN"), ("6.91875e-13", "6.91876e-13"),
            ("-8.42043E-05", "failed"), ("-8.42043E-05", "NaN"),
            ("16000000.0", "1e-310"),  # finite reference, overflowing relative error
        ):
            with self.subTest(original=original, bad=bad):
                self.assertIn(original, log)
                install(self.work, unit, log.replace(original, bad, 1))
                output = io.StringIO()
                with self.assertRaisesRegex(ValueError, unit):
                    self.table(stream=output)
                self.assertEqual(output.getvalue(), "")

    def test_requires_positive_capacitance_even_when_held(self):
        unit = "final--ss-bcs-wcs"
        for cx in ("0", "-6.91875e-13"):
            with self.subTest(cx=cx):
                install(self.work, unit, self.logs[unit].replace("6.91875e-13", cx))
                with self.assertRaisesRegex(ValueError, "positive"):
                    self.table()

    def test_compares_capacitance_numerically_and_preserves_signed_current_text(self):
        unit = "final--ss-bcs-wcs"
        log = self.logs[unit].replace("6.91875e-13", "0.6918750E-12", 1)
        install(self.work, unit, log.replace("-8.42043E-05", "+8.4204300E-05"))
        self.assertEqual(self.table(), self.published.replace("-8.42043E-05", "+8.4204300E-05"))

    def test_refuses_a_failed_unit_a_stale_deck_and_a_diagnostic(self):
        unit = "final--ss-bcs-wcs"
        for edits in (dict(exit_code=1), dict(status="error"), dict(missing_outputs=["out"])):
            with self.subTest(edits=edits):
                install(self.work, unit, self.logs[unit], result=edits)
                with self.assertRaisesRegex(ValueError, "incomplete unit"):
                    self.table()
        install(self.work, unit, self.logs[unit])  # a rerun of a different deck
        (self.work / "out" / unit / f"{unit}.spice").write_text("* another core\n")
        with self.assertRaisesRegex(ValueError, "deck hash mismatch"):
            self.table()
        install(self.work, unit, self.logs[unit])
        (self.work / "out" / unit / "stderr.bin").write_text("Fatal: failed analysis\n")
        with self.assertRaisesRegex(ValueError, "diagnostic"):
            self.table()

    def test_requires_every_expected_unit_and_every_point(self):
        unit = "base--tt-typ-typ"
        log = self.logs[unit]
        shutil.rmtree(self.work / "out" / unit)
        with self.assertRaises(FileNotFoundError):  # the request still expects this unit
            self.table()
        install(self.work, unit, log)
        with self.assertRaisesRegex(ValueError, "read twice"):
            self.table(str(self.work), str(self.work))
        for text, pattern in ((log.replace("PT 1.08 125", "PT 1.08 126", 1), r"PT: .*missing"),
                              (log.replace("IDD 1.2 25", "#", 1), r"IDD: .*missing"),
                              (log + "PT 1.08 -40 failed\n", "malformed echo"),
                              (log + log.split("\n")[1] + "\n", r"PT: .*repeated")):
            with self.subTest(pattern=pattern):
                install(self.work, unit, text)
                with self.assertRaisesRegex(ValueError, pattern):
                    self.table()
        install(self.work, unit, log)
        entries = json.loads((self.work / "request.json").read_text())["decks"]
        (self.work / "request.json").write_text(
            json.dumps({"decks": [e for e in entries if e["id"] != unit]}))
        with self.assertRaisesRegex(ValueError, f"units .*{unit}.* missing"):
            self.table()  # a request that no longer covers the published table


if __name__ == "__main__":
    unittest.main()
