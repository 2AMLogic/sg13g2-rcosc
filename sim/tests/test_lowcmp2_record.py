"""Regression cases for the two-stage low comparator record (#48).

The record's numbers must replay from its archives, its screen must describe
the core it names, and the real-bank check must hold a code only when the
calibration window resolves it.
"""

import contextlib
import hashlib
import io
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_held_code import HELD, bracket, h, load_held_script, run, transcript
from tests.test_supcomp_record import install, stand_in_deck

RECORD = HELD / "records/20270101-090000-lowcmp2"
confirm = load_held_script(RECORD / "confirm.py", held_code=h)
screen = load_held_script(RECORD / "screen.py", collect_core=h.collector, core_campaign=h.core)
probe = load_held_script(RECORD / "delay_probe.py", core_campaign=h.core)


def extract(name, directory):
    with tarfile.open(RECORD / name) as archive:
        archive.extractall(directory, filter="data")


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)


class ScreenReplay(Workspace):
    def table(self, directory, failed=()):
        stream = io.StringIO()
        screen.table(directory, stream, failed)
        return stream.getvalue()

    def test_replays_the_45_corner_screen_and_its_summary(self):
        extract("screen.tar.xz", self.work)
        self.assertEqual(self.table(self.work / "screen"), (RECORD / "screen.csv").read_text())
        summary = screen.summary(RECORD / "screen.csv")
        self.assertEqual(summary, json.loads((RECORD / "screen-summary.json").read_text()))
        self.assertEqual({name: (entry["corners"], entry["points"]) for name, entry in summary.items()},
                         {"prior": (45, 405), "final": (45, 405)})

    def test_screened_core_is_the_one_the_record_names(self):
        named, = re.findall(r"`design/rcosc_core.spice`, sha256 `([0-9a-f]{64})`",
                            (RECORD / "record.md").read_text())
        extract("screen.tar.xz", self.work)
        decks = sorted((self.work / "screen").glob("final--*.spice"))
        self.assertEqual(len(decks), 45)
        for deck in decks:
            netlist, = re.findall(r"^\*\* klt-netlist-inputs.*?^\.ends\n\n(?=\nVdd )", deck.read_text(),
                                  re.M | re.S)
            self.assertEqual(hashlib.sha256(netlist.encode()).hexdigest(), named, deck.name)
        committed = (RECORD.parents[3] / "design" / "rcosc_core.spice").read_bytes()
        self.assertEqual(hashlib.sha256(committed).hexdigest(), named)

    def test_replays_the_exploration_rounds_with_their_named_failures(self):
        extract("explore.tar.xz", self.work)
        failed = json.loads((RECORD / "explore-failed.json").read_text())
        self.assertEqual(sorted(failed), ["r1", "r2", "r3"])
        for name, units in failed.items():
            with self.subTest(round=name):
                self.assertEqual(self.table(self.work / name, units),
                                 (RECORD / f"explore-{name}.csv").read_text())

    def test_a_failed_unit_stops_the_table_unless_it_is_named(self):
        extract("screen.tar.xz", self.work)
        root, unit = self.work / "screen", "final--tt-typ-typ"
        self.assertRaisesRegex(ValueError, "verifies", self.table, root, [unit])
        self.assertRaisesRegex(ValueError, "does not name", self.table, root, ["final--tt-typ"])
        (root / "out" / unit / "stderr.bin").write_text("Fatal: failed analysis\n")
        self.assertRaisesRegex(ValueError, "diagnostic", self.table, root)
        rows = self.table(root, [unit]).splitlines()
        self.assertEqual(len(rows), 1 + 89 * 9)
        self.assertFalse([row for row in rows if row.startswith("final,tt-typ-typ,")])

    def test_summary_needs_every_point_of_every_corner(self):
        rows = (RECORD / "screen.csv").read_text().splitlines(keepends=True)
        target = self.work / "screen.csv"
        hot = next(i for i, row in enumerate(rows) if row.startswith("final,fs-bcs-bcs,1.08,125,"))
        for case, replacement in (("missing", ""), ("duplicate", rows[hot - 1]),
                                  ("unexpected", rows[hot].replace(",125,", ",105,"))):
            with self.subTest(case=case):
                target.write_text("".join(rows[:hot] + [replacement] + rows[hot + 1:]))
                self.assertRaisesRegex(ValueError, "every point", screen.summary, target)


class DelayProbe(Workspace):
    def simulate(self, low_output, low_tap=0.3):
        # 60 ns period. The timing node crosses the mean taps at 4 and 34 ns.
        circuit = f"""\
.subckt rcosc_core vdd vss out vc params: ctim_l=9.5u
Vh vh vss 0.9
Vl vl vss {low_tap}
Vcap vc vss PULSE(0 1.2 1n 4n 4n 26n 60n)
Voh oh vss PULSE(1.2 0 5.5n 1n 1n 12n 60n)
Vol ol vss {low_output}
Vdrv drv vss PULSE(1.2 0 6.5n 1n 1n 27n 60n)
Bout out vss V=v(drv)
.ends
"""
        with mock.patch.object(probe.core, "model_cards", return_value=""), mock.patch.object(
                probe.core, "PRELOADS", ""):
            deck = probe.deck(circuit, ("ss", "wcs", "typ"), 5e-13, [(1.2, 25)])
        (self.work / "probe.spice").write_text(deck)
        return subprocess.run(["ngspice", "-b", "probe.spice"], cwd=self.work,
                              capture_output=True, text=True, timeout=30)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
    def test_leading_comparator_edge_has_a_signed_delay_in_the_same_cycle(self):
        sim = self.simulate("PULSE(1.2 0 33n 1n 1n 12n 60n)")
        self.assertEqual(sim.returncode, 0, sim.stderr)
        line, = re.findall(r"^DLY .*$", sim.stdout, re.M)
        values = dict(field.split("=") for field in line.split()[3:])
        for key, delay in dict(dh_cmp=2, dh_tot=3, dl_cmp=-0.5, dl_tot=1).items():
            self.assertAlmostEqual(float(values[key]), delay, places=3, msg=key)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
    def test_missing_or_ambiguous_edge_does_not_produce_a_delay(self):
        for output, status in (("1.2", "missing"), ("PULSE(1.2 0 53n 1n 1n 12n 60n)", "missing"),
                               ("PULSE(1.2 0 3n 1n 1n 4n 10n)", "ambiguous")):
            with self.subTest(output=output):
                sim = self.simulate(output)
                self.assertEqual(sim.returncode, 0, sim.stderr)
                self.assertIn(f"dl_cmp={status} dl_tot=1 ", sim.stdout)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
    def test_no_delay_line_without_the_tap_crossing(self):
        sim = self.simulate("PULSE(1.2 0 33n 1n 1n 12n 60n)", low_tap=-0.1)
        self.assertNotEqual(sim.returncode, 0)
        self.assertIn("Missing vl crossing", sim.stdout)
        self.assertNotIn("DLY ", sim.stdout)

    def test_probes_of_this_core_ran_on_the_committed_netlist(self):
        extract("probe-corrected.tar.xz", self.work)
        core = (RECORD.parents[3] / "design" / "rcosc_core.spice").read_text()
        for name, corner, cext in (("final", "ss-wcs-typ", 5.165e-13),
                                   ("final-fs-bcs-bcs", "fs-bcs-bcs", 7.80358e-13)):
            deck = probe.deck(core, tuple(corner.split("-")), cext, probe.POINTS)
            self.assertEqual(deck, (self.work / "probe-corrected" / f"{name}.spice").read_text(), name)

    def test_correction_keeps_the_four_circuits_and_identifies_the_prior_core_edges(self):
        extract("probe.tar.xz", self.work)
        extract("probe-corrected.tar.xz", self.work)
        original, corrected = self.work / "probe", self.work / "probe-corrected"
        for name in ("prior", "final", "final-fs-bcs-bcs", "lead-mirror6-fs-bcs-bcs"):
            deck = (corrected / f"{name}.spice").read_text()
            previous = (original / f"{name}.spice").read_text()
            self.assertEqual(deck.split(".save")[0], previous.split(".save")[0], name)
            self.assertNotIn("v(xcore.q)", deck)
            log = (corrected / f"{name}.log").read_text()
            points = [(float(v), int(t)) for v, t in re.findall(r"^DLY (\S+) (\S+)", log, re.M)]
            self.assertEqual(points, probe.POINTS, name)
        self.assertIn("dl_cmp=61.7486", (original / "prior.log").read_text())
        prior = (corrected / "prior.log").read_text()
        self.assertRegex(prior, r"(?m)^DLY 1\.32 25 .* dl_cmp=-0\.049 dl_tot=0\.7695 ")
        self.assertRegex(prior, r"(?m)^DLY 1\.32 125 .* dl_cmp=ambiguous ")

    def test_the_lead_probe_differs_from_this_core_only_in_three_widths(self):
        extract("probe-corrected.tar.xz", self.work)
        lead = (self.work / "probe-corrected" / "lead-mirror6-fs-bcs-bcs.spice").read_text().splitlines()
        base = (self.work / "probe-corrected" / "final-fs-bcs-bcs.spice").read_text().splitlines()
        self.assertEqual(len(lead), len(base))
        changed = [(a, b) for a, b in zip(base, lead) if a != b]
        self.assertEqual([a.split()[0] for a, _ in changed], ["XXMh4", "XXMh5", "XXMh6"])
        for a, b in changed:
            self.assertEqual(a.replace("w=2u l=0.5u", "w=6u l=0.5u"), b)

    def test_probe_capacitors_are_the_ones_the_screen_trimmed_to(self):
        rows = (RECORD / "screen.csv").read_text().splitlines()
        for corner, cext in (("ss-wcs-typ", 5.165e-13), ("fs-bcs-bcs", 7.80358e-13)):
            trimmed, = {float(row.split(",")[6]) for row in rows if row.startswith(f"final,{corner},")}
            # The first probe's value was typed to four digits: 2 ppm from the screen's.
            self.assertAlmostEqual(cext / trimmed, 1, places=5, msg=corner)


class BankCheck(Workspace):
    """Synthetic units: candidates 20 kHz apart with code `centre + shift` nearest."""

    def setUp(self):
        super().setUp()
        self.ids = {request: confirm.attempted(request) for request in confirm.REQUESTS}
        self.runs = {point: bracket() for points in self.ids.values() for point in points}
        for name in confirm.CENTRES:
            self.calibrate(name, 1)
        self.write()

    def calibrate(self, name, shift):
        centre = confirm.CENTRES[name][0]
        for code, point in confirm.cal_ids(name).items():
            self.runs[point] = bracket(h.F_TARGET - (code - centre - shift - 0.4) * 2e4, 0)

    def unit(self, name, request=None):
        request = request or next(r for r, points in self.ids.items() if name in points)
        return self.work / request / "out" / name

    def write(self, results=None, submitted=("first", "limiting")):
        for request, points in self.ids.items():
            work = self.work / request
            shutil.rmtree(work, ignore_errors=True)
            work.mkdir()
            for name in points:
                if name not in self.runs:
                    continue
                if request in submitted:
                    install(work, name, transcript(self.runs[name]), result=(results or {}).get(name))
                else:
                    (work / f"{name}.spice").write_bytes(stand_in_deck(name))
            (work / "request.json").write_text(json.dumps(
                {"decks": [{"id": name, "deck": f"{name}.spice"} for name in points if name in self.runs]}))

    def report(self):
        out = self.work / "report"
        with contextlib.redirect_stderr(io.StringIO()):
            confirm.report(self.work, out)
        return json.loads((out / "summary.json").read_text())

    def test_request_holds_each_window_and_six_limiting_points_at_three_codes(self):
        self.assertEqual(len(self.runs), sum(2 * half + 1 for _, half in confirm.CENTRES.values()) + 8 * 3 * 6)
        self.assertEqual([len(points) for points in self.ids.values()], [215, 37, 29])
        self.assertEqual(set(sum(confirm.REQUESTS.values(), ())), set(confirm.CENTRES))
        # `repeat` asks again for points of `first`, and for nothing else.
        self.assertLess(set(self.ids["repeat"]), set(self.ids["first"]))
        self.assertFalse(set(self.ids["limiting"]) & set(self.ids["first"]))
        for name, (centre, _) in confirm.CENTRES.items():
            self.assertEqual(confirm.grid_codes(name), [centre - 1, centre, centre + 1])
            points = confirm.grid_ids(name, centre)
            self.assertEqual(len(points), 7)
            self.assertEqual(points[(1.2, 25)], confirm.cal_ids(name)[centre])

    def test_reports_the_nearest_code_of_a_resolved_window(self):
        summary = self.report()
        self.assertEqual((summary["attempted"], summary["bounded"], summary["invalid"], summary["not_run"]),
                         (len(self.runs), len(self.runs), [], 0))
        # Two of the three codes per corner are not held: 6 points each.
        self.assertEqual(summary["at_codes_not_held"], dict(attempted=8 * 2 * 6, bounded=8 * 2 * 6))
        self.assertEqual(summary["corners_without_a_result"], [])
        for name, (centre, half) in confirm.CENTRES.items():
            corner = summary["corners"][name]
            chosen = corner["calibration"]
            self.assertEqual((chosen["held_code"], chosen["nearest_candidates"], chosen["resolved"]),
                             (centre + 1, [centre + 1], True))
            self.assertEqual((chosen["attempted"], chosen["bounded"]), (2 * half + 1, 2 * half + 1))
            self.assertEqual((corner["held"]["attempted"], corner["held"]["bounded"]), (7, 7))
            self.assertTrue(corner["held"]["0.025"]["all_7_inside"])

    def test_no_result_when_the_window_does_not_resolve_the_code(self):
        name, (centre, half) = "ss-wcs-typ", confirm.CENTRES["ss-wcs-typ"]
        ids = confirm.cal_ids(name)
        original = dict(self.runs)
        cases = {
            "a candidate without an interval": {ids[centre - 2]: [run(count=16)]},
            "two possible winners": {ids[centre + 2]: original[ids[centre + 1]]},
            "target not bracketed": {point: bracket(h.F_TARGET + (2 * half + 2 - i) * 2e4, 0)
                                     for i, point in enumerate(ids.values())},
            "winner at the window's edge": {point: bracket(h.F_TARGET - (i - 0.4) * 2e4, 0)
                                            for i, point in enumerate(ids.values())},
        }
        for reason, edits in cases.items():
            with self.subTest(reason=reason):
                self.runs = {**original, **edits}
                self.write()
                summary = self.report()
                chosen = summary["corners"][name]["calibration"]
                self.assertEqual((chosen["resolved"], chosen["held_code"]), (False, None))
                self.assertEqual(summary["corners_without_a_result"], [name])
                self.assertIsNone(summary["corners"][name]["held"])
                # All three codes' limiting points at this corner now enter no result.
                self.assertEqual(summary["at_codes_not_held"]["attempted"], 7 * 2 * 6 + 3 * 6)

    def test_no_result_when_the_held_code_has_no_limiting_points(self):
        name = "sf-typ-typ"
        self.calibrate(name, 3)
        self.write()
        summary = self.report()
        chosen = summary["corners"][name]["calibration"]
        self.assertEqual((chosen["resolved"], chosen["held_code"]), (True, confirm.CENTRES[name][0] + 3))
        self.assertIsNone(summary["corners"][name]["held"])
        self.assertEqual(summary["corners_without_a_result"], [name])

    def test_limiting_coverage_counts_only_units_run_and_keeps_missing_ids(self):
        name = "sf-typ-typ"
        low, middle, held = confirm.grid_codes(name)
        ids = confirm.grid_ids(name, held)
        points = [ids[key] for key in confirm.LIMITING]
        for point in points[:4]:
            shutil.rmtree(self.unit(point))
        corner = self.report()["corners"][name]
        self.assertEqual(corner["limiting_points_planned_at_codes"], [low, middle, held])
        self.assertEqual(corner["limiting_points_run_at_codes"], [low, middle, held])
        self.assertEqual(corner["limiting_points_by_code"][str(held)],
                         dict(attempted=6, run=2, bounded=2, missing_ids=sorted(points[:4])))
        self.assertEqual(corner["held"]["bounded"], 3)  # includes calibration
        self.assertFalse(corner["held"]["0.025"]["all_7_inside"])
        self.assertNotIn(str(held), corner["drift_at_limiting_codes"])

        for point in points[4:]:
            shutil.rmtree(self.unit(point))
        summary = self.report()
        corner = summary["corners"][name]
        self.assertEqual(corner["calibration"]["held_code"], held)
        self.assertEqual(corner["limiting_points_run_at_codes"], [low, middle])
        self.assertEqual(corner["limiting_points_by_code"][str(held)],
                         dict(attempted=6, run=0, bounded=0, missing_ids=sorted(points)))
        self.assertIsNone(corner["held"])
        self.assertEqual(summary["corners_without_a_result"], [name])
        self.assertEqual(summary["at_codes_not_held"]["attempted"], 8 * 2 * 6)

        # A worker ran, but the unbounded measurement still cannot supply extrema.
        install(self.work / "first", points[0], transcript([run(count=0)]))
        corner = self.report()["corners"][name]
        self.assertEqual(corner["limiting_points_by_code"][str(held)],
                         dict(attempted=6, run=1, bounded=0, missing_ids=sorted(points[1:])))
        self.assertIsNone(corner["held"])

    def test_every_attempted_point_is_bounded_invalid_or_not_run(self):
        self.write(submitted=())
        summary = self.report()
        self.assertEqual((summary["attempted"], summary["measured"], summary["not_run"]),
                         (len(self.runs), 0, len(self.runs)))
        self.assertEqual(len(summary["corners_without_a_result"]), 8)
        # A request the fleet never ran leaves only its own corner without a result.
        self.write(submitted=("first",))
        summary = self.report()
        self.assertEqual((summary["not_run"], summary["invalid"]), (37, []))
        self.assertEqual(summary["corners_without_a_result"], ["fs-bcs-bcs"])
        held = {name: confirm.CENTRES[name][0] + 1 for name in confirm.CENTRES}
        hot = confirm.grid_ids("ss-wcs-typ", held["ss-wcs-typ"])[(1.32, -40)]
        silent = confirm.grid_ids("ff-bcs-bcs", held["ff-bcs-bcs"])[(1.08, 125)]
        stale = confirm.grid_ids("tt-typ-typ", held["tt-typ-typ"])[(1.32, 25)]
        self.runs[hot] = bracket(h.F_TARGET * 1.02, 2e-5)
        self.runs[silent] = [run(count=0)]
        self.write(results={stale: dict(deck_sha256="stale")})
        summary = self.report()
        self.assertEqual((summary["attempted"], summary["measured"], summary["bounded"], summary["not_run"]),
                         (len(self.runs), len(self.runs) - 1, len(self.runs) - 2, 0))
        self.assertEqual([item["id"] for item in summary["invalid"]], sorted([silent, stale]))
        self.assertTrue(summary["invalid"][1]["reason"].startswith("unreadable"))
        corner = summary["corners"]["ss-wcs-typ"]["held"]
        self.assertEqual((corner["bounded"], corner["0.025"], corner["0.012"]),
                         (7, dict(outside=0, straddling=0, all_7_inside=True),
                          dict(outside=1, straddling=0, all_7_inside=False)))
        self.assertAlmostEqual(corner["max"][0], 0.02 * (1 + 2e-5) + 2e-5 + steady_margin(1.02), places=9)
        self.assertEqual(corner["max"][1:], [1.32, -40])
        # A point that did not measure keeps its corner from being called inside.
        for name in ("ff-bcs-bcs", "tt-typ-typ"):
            self.assertEqual(summary["corners"][name]["held"]["bounded"], 6)
            self.assertFalse(summary["corners"][name]["held"]["0.025"]["all_7_inside"])

    def test_a_unit_the_fleet_never_ran_is_not_run_and_blocks_its_corner(self):
        held = confirm.CENTRES["ss-bcs-wcs"][0] + 1
        missing = [confirm.cal_ids("tt-typ-typ")[confirm.CENTRES["tt-typ-typ"][0]],
                   confirm.grid_ids("ss-bcs-wcs", held)[(1.08, -40)]]
        self.write()
        for name in missing:
            shutil.rmtree(self.unit(name))
        summary = self.report()
        self.assertEqual((summary["not_run"], summary["invalid"]), (2, []))
        self.assertEqual(summary["attempted"], summary["bounded"] + 2)
        # An unmeasured code in the window leaves the nearest code unresolved.
        self.assertEqual(summary["corners_without_a_result"], ["tt-typ-typ"])
        corner = summary["corners"]["ss-bcs-wcs"]["held"]
        self.assertEqual((corner["bounded"], corner["invalid"]), (6, [{"id": missing[1], "reason": "not_run"}]))
        self.assertFalse(corner["0.025"]["all_7_inside"])
        self.assertNotIn(str(self.work), json.dumps(summary))

    def test_drift_is_reported_per_code_with_all_seven_points_and_is_not_a_held_result(self):
        name, centre = "fs-bcs-bcs", confirm.CENTRES["fs-bcs-bcs"][0]
        # The nearest code is four above the centre: no limiting points there, so no held result.
        self.calibrate(name, 4)
        own = h.F_TARGET + 4.4 * 2e4  # what `calibrate` gave this code at 1.20 V / 25 C
        for key, point in confirm.grid_ids(name, centre).items():
            if key != (1.2, 25):
                self.runs[point] = bracket(own * (1.02 if key == (1.08, 125) else 1), 0)
        missing = confirm.grid_ids(name, centre + 1)[(1.32, 25)]
        self.write()
        shutil.rmtree(self.unit(missing))
        corner = self.report()["corners"][name]
        self.assertIsNone(corner["held"])
        self.assertEqual(sorted(corner["drift_at_limiting_codes"]), [str(centre - 1), str(centre)])
        drift = corner["drift_at_limiting_codes"][str(centre)]
        self.assertEqual(drift["max"][1:], [1.08, 125])
        # Both edges count: the point's upper edge against the reference's lower edge.
        self.assertAlmostEqual(drift["max"][0], 0.02, places=3)
        self.assertGreater(drift["max"][0], 0.02)
        self.assertLess(drift["min"][0], 0)
        self.assertAlmostEqual(drift["min"][0], 0, places=3)
        low, high = drift["error_at_1p20v_25c"]
        self.assertTrue(low < own / h.F_TARGET - 1 < high)

    def test_repeat_supplies_only_points_the_first_request_never_ran(self):
        name = "ss-bcs-wcs"
        held = confirm.CENTRES[name][0] + 1
        low = confirm.grid_ids(name, held)[(1.08, -40)]
        self.runs[low] = bracket(h.F_TARGET * 0.98, 0)
        self.write(submitted=("first", "limiting", "repeat"))
        for point in self.ids["repeat"]:
            shutil.rmtree(self.unit(point, "first"))
        summary = self.report()
        self.assertEqual((summary["not_run"], summary["invalid"], summary["corners_without_a_result"]), (0, [], []))
        corner = summary["corners"][name]["held"]
        self.assertEqual((corner["bounded"], corner["min"][1:]), (7, [1.08, -40]))
        # The lower edge is widened by the collector's 100 ppm allowance.
        self.assertAlmostEqual(corner["min"][0], -0.02 - 0.98 * h.steady.MARGIN, places=9)
        # A point the first request did run is not replaced by the repeat's.
        self.runs[low] = bracket(h.F_TARGET * 0.97, 0)
        self.write(submitted=("first", "limiting"))
        first = self.report()["corners"][name]["held"]["min"][0]
        install(self.work / "repeat", low, transcript(bracket(h.F_TARGET * 0.5, 0)))
        self.assertEqual(self.report()["corners"][name]["held"]["min"][0], first)

    def test_repeat_must_match_the_original_submitted_deck_even_when_it_never_ran(self):
        point = confirm.cal_ids("ss-bcs-wcs")[96]
        shutil.rmtree(self.unit(point, "first"))
        # The repeat's submitted deck, worker copy and unit digest agree with
        # one another, but the first request specified a different circuit.
        install(self.work / "repeat", point, transcript(self.runs[point]), deck=b"* other core\n")
        with self.assertRaisesRegex(ValueError, re.escape(point) + ".*deck"):
            self.report()

    def test_report_refuses_a_request_for_other_points(self):
        del self.runs[self.ids["limiting"][-1]]
        self.write()
        with self.assertRaisesRegex(ValueError, "does not match the points"):
            self.report()

    def test_replays_the_archived_check_byte_for_byte(self):
        extract("evidence.tar.xz", self.work)
        out = self.work / "report"
        with contextlib.redirect_stderr(io.StringIO()):
            confirm.report(self.work / "bank", out)
        for name in ("points.csv", "summary.json"):
            self.assertEqual((out / name).read_bytes(), (RECORD / name).read_bytes(), name)
        summary = json.loads((out / "summary.json").read_text())
        for name, counts in (("fs-wcs-wcs", {32: 2, 33: 6}), ("ff-wcs-typ", {49: 2}),
                             ("tt-typ-typ", {})):
            corner = summary["corners"][name]
            self.assertEqual(corner["limiting_points_run_at_codes"], list(counts))
            for code, coverage in corner["limiting_points_by_code"].items():
                self.assertEqual(coverage["run"], counts.get(int(code), 0))
        missing = [p["id"] for c in summary["corners"].values() for p in c["calibration"]["invalid"]
                   if p["reason"] == "not_run"]
        missing += [point for c in summary["corners"].values()
                    for coverage in c["limiting_points_by_code"].values() for point in coverage["missing_ids"]]
        workers = {unit.name for unit in (self.work / "bank").glob("*/out/*") if unit.is_dir()}
        self.assertCountEqual(missing, self.runs.keys() - workers)
        self.assertEqual(len(missing), summary["not_run"])


def steady_margin(ratio):
    """The collector widens the upper edge of a bracket by its 100 ppm allowance."""
    return ratio * (1 + 2e-5) * h.steady.MARGIN


if __name__ == "__main__":
    unittest.main()
