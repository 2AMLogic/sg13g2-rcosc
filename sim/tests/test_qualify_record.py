"""Regression cases for the steady-state qualification record (#48).

The estimate is compared with transients that do not use it, the deck's
bisection decisions are replayed from what the collector read, and the record's
tables must replay from its archive.
"""

import contextlib
import csv
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

from tests.test_held_code import HELD, bracket, h, load_held_script, run, started, transcript
from tests.test_supcomp_record import install

RECORD = HELD / "records/20270101-123000-qualify"
PILOT = HELD / "records/20261231-210000-52577ec"
LOWCMP2 = HELD / "records/20270101-090000-lowcmp2"
qualify = load_held_script(HELD / "qualify.py", held_code=h)
bank = load_held_script(RECORD / "bank.py", held_code=h, qualify=qualify)
PLAN = qualify.load_plan(RECORD / qualify.PLAN)

POINT = (("fs", "bcs", "bcs"), 155, 1.08, 125)
NAME = h.point_id(*POINT)


def extract(archive, directory):
    with tarfile.open(archive) as opened:
        opened.extractall(directory, filter="data")


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)


def model_bisection(rest=-0.33, slope=0.01, rate=5e-3):
    """Runs of a node that drifts towards `rest`, taken with the deck's own rules."""
    runs = []
    while True:
        starts, stopped = h.steady.replay_bisection(runs)
        if stopped:
            return runs
        x = starts[-1]
        runs.append(run(h.F_TARGET * (1 + slope * x), x, rate * (rest - x)))


def long_log(side, x, starts, hz, node, low=0.0, high=1.08):
    """The transcript of one long run with a frequency and node average per window."""
    text = f"LONG_RUN {side} {x}\n"
    for k, start in enumerate(starts):
        first = start * 1e-6 + 1e-8
        text += (f"qa{k}                 =  {first!r}\nqb{k}  =  {first + 16 / hz[k]!r}\n"
                 f"qc{k}  =  {first + 20 / hz[k]!r}\n"
                 f"qn{k}  =  {node[k]!r} from=  {first!r} to=  {first + 16 / hz[k]!r}\n")
    first = starts[-1] * 1e-6 + 1e-8
    for i in range(21):
        text += f"qr{i}  =  {first + i / hz[-1]!r}\n"
    for i in range(20):
        text += (f"qlo{i}  =  {low!r} at=  {first + (i + 0.75) / hz[-1]!r}\n"
                 f"qhi{i}  =  {high!r} at=  {first + (i + 0.25) / hz[-1]!r}\n")
    return text


class Decks(unittest.TestCase):
    def test_hold_deck_is_the_bisection_deck_with_long_runs_appended(self):
        core = h.BASE_CORE.read_text()
        deck = qualify.hold_deck(core, *POINT, 20)
        self.assertEqual(qualify.bisection_part(deck, POINT[2], 20), h.deck(core, *POINT))
        self.assertLess(deck.index("echo STEADY_DONE"), deck.index("echo LONG_RUN below $&const.xlo"))
        self.assertLess(deck.index("echo LONG_RUN below"), deck.index("echo LONG_RUN above $&const.xhi"))
        self.assertRaisesRegex(ValueError, "not a hold deck", qualify.bisection_part, deck, POINT[2], 80)

    def test_release_deck_sets_nothing_but_the_timing_node(self):
        deck = qualify.release_deck(h.BASE_CORE.read_text(), *POINT, 30)
        self.assertIn("\n.ic v(vc)=0\n", deck)
        self.assertNotIn("v(boff)=", deck)
        self.assertNotIn("alterparam", deck)
        self.assertIn("tran 0.1n 30u 0 0.1n", deck)
        self.assertIn(".option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15", deck)

    def test_every_run_has_the_estimators_window_and_five_at_its_end(self):
        for *_, release_us, hold_us in PLAN["points"]:
            for length in (release_us, hold_us):
                starts = qualify.window_starts(length)
                self.assertIn(h.steady.LATE_US, starts)
                self.assertEqual(starts, sorted(set(starts)))
                self.assertEqual(starts[-1] + qualify.LAST_START_US, length)
                tail = starts[-qualify.TAIL_WINDOWS:]
                self.assertEqual({round(b - a, 9) for a, b in zip(tail, tail[1:])},
                                 {qualify.TAIL_SPACING_US})

    def test_release_and_hold_require_room_for_the_bisection_window(self):
        # At 18 us the old schedule jumped from 3.5 us straight to 7.5 us.
        for release, hold in ((18, 20), (20, 18)):
            plan = dict(PLAN, points=[("fs-bcs-bcs", 155, 1.08, 125, release, hold)], limiting=[])
            with self.subTest(release=release, hold=hold), self.assertRaisesRegex(ValueError, "6 us"):
                list(qualify.entries(h.BASE_CORE.read_text(), plan))
        starts = qualify.window_starts(18.5)
        self.assertEqual(starts[-6:], [6, 8, 10, 12, 14, 16])
        self.assertRaisesRegex(ValueError, "finite run length", qualify.window_starts, math.nan)

    def test_units_cover_each_point_from_release_and_from_both_edges(self):
        names = [name for name, _ in qualify.entries("", PLAN, names_only=True)]
        self.assertEqual(len(names), len(set(names)))
        points = [qualify.name_of(*point[:4]) for point in PLAN["points"]]
        self.assertEqual(sorted(n for n in names if n.startswith("rel-")), sorted("rel-" + p for p in points))
        self.assertEqual(sorted(n for n in names if n.startswith("hold-")), sorted("hold-" + p for p in points))
        conditions = {point[2:4] for point in PLAN["points"]}
        self.assertLessEqual({(1.2, 25), (1.08, 125), (1.32, 125), (1.08, -40), (1.32, -40)}, conditions)


class DeckRules(Workspace):
    """The collector must be able to re-derive every start voltage and the stop."""

    def test_every_archived_bisection_follows_the_decks_rules(self):
        extract(LOWCMP2 / "evidence.tar.xz", self.work)
        logs = sorted(self.work.glob("bank/*/out/*/stdout.bin"))
        self.assertEqual(len(logs), 120)
        for log in logs:
            deck = (log.parent / f"{log.parent.name}.spice").read_text()
            self.assertIn(h.steady.LEGACY_STOP, deck)
            self.assertEqual(qualify.deck_agreement(log.read_text(errors="replace"), deck), [],
                             log.parent.name)

    def test_the_pilots_archived_bisections_follow_their_own_decks(self):
        extract(PILOT / "evidence.tar.xz", self.work)
        outer = set()
        for log in sorted(self.work.glob("**/out/*/stdout.bin")):
            text, deck = log.read_text(errors="replace"), (log.parent / f"{log.parent.name}.spice").read_text()
            if "echo STEADY_RUN" in deck:
                outer.add(re.search(r"^let xlo = (\S+)$", deck, re.MULTILINE)[1])
                self.assertEqual(qualify.deck_agreement(text, deck), [], log.parent.name)
        self.assertEqual(outer, {"-0.6", "-0.9"})

    DECK = h.steady.control(1.2)

    def test_model_bisection_replays_and_a_changed_rule_does_not(self):
        runs = model_bisection()
        self.assertGreater(len(runs), 4)
        self.assertEqual(qualify.deck_agreement(transcript(runs), self.DECK), [])
        problem, = qualify.deck_agreement(transcript(runs[:-1]), self.DECK)
        self.assertIn("its rules continue", problem)
        extra = runs + [run(h.F_TARGET, -0.33, 0)]
        problem, = qualify.deck_agreement(transcript(extra), self.DECK)
        self.assertIn(f"its rules stop after {len(runs)}", problem)
        moved = [dict(r) for r in runs]
        moved[3]["x"] += 0.01
        self.assertIn("start voltages", qualify.deck_agreement(transcript(moved), self.DECK)[-1])

    def test_a_start_that_is_no_number_is_refused(self):
        runs = model_bisection()
        for x in ("nan", "inf", "-inf"):
            with self.subTest(x=x):
                moved = [dict(r) for r in runs]
                moved[2]["x"] = float(x)
                self.assertRaisesRegex(ValueError, "no finite start", h.steady.read_runs, transcript(moved))
                self.assertIn("start voltages", h.steady.replay_problems(moved, self.DECK)[0])

    def test_the_outer_starts_are_those_of_the_deck_that_ran(self):
        # The first pilot searched from -0.6 V (record 20261231-210000-52577ec).
        earlier = self.DECK.replace("let xlo = -0.9", "let xlo = -0.6")
        runs = [run(h.F_TARGET * (1 - 2e-5), -0.6, 1e-3), run(h.F_TARGET * (1 + 2e-5), -0.1, -1e-3)]
        self.assertEqual(h.steady.replay_problems(runs, earlier), [])
        self.assertIn("start voltages", h.steady.replay_problems(runs, self.DECK)[0])
        # ngspice printed -0.373438 where Python rounds the same start to -0.373437.
        for error, accepted in ((1e-6, True), (1e-5, False)):
            moved = [runs[0], dict(runs[1], x=-0.1 + error)]
            self.assertEqual(h.steady.replay_problems(moved, earlier) == [], accepted)
        self.assertRaisesRegex(ValueError, "outer starts", h.steady.replay_problems, runs, "* no deck\n")

    def test_either_side_may_come_first_when_the_gaps_are_equal(self):
        # The middle start -0.5 V shows no drift: 0.4 V are left on both sides.
        low, high, middle = (run(h.F_TARGET * (1 + f), x, drift) for f, x, drift in
                             ((-1e-3, -0.9, 1e-3), (1e-3, -0.1, -1e-3), (0, -0.5, 0)))
        for x, accepted in ((-0.7, True), (-0.3, True), (-0.5, False), (-0.6, False)):
            starts, _ = h.steady.replay_bisection([low, high, middle, run(h.F_TARGET, x)])
            self.assertEqual(starts[3] == x, accepted, x)
        # Unequal gaps leave no choice.
        rising = run(h.F_TARGET * (1 - 5e-4), -0.7, 1e-3)
        for x in (-0.3, -0.6):
            self.assertEqual(h.steady.replay_bisection([low, high, middle, rising, run(h.F_TARGET, x)])[0][4], -0.3)

    def test_a_first_run_without_drift_is_followed_by_the_other_start(self):
        # Neither start moves: too slow to resolve, and the two nodes stay apart.
        runs = model_bisection(rate=1e-9)
        self.assertEqual([r["x"] for r in runs], [h.steady.X_LOW, h.steady.X_HIGH])
        self.assertEqual(h.steady.bound(runs, 1.2), {"status": "unbracketed"})
        self.assertNotIn(h.steady.LEGACY_STOP, self.DECK)
        # The earlier deck stopped after the first of them.
        legacy = self.DECK + h.steady.LEGACY_STOP
        self.assertEqual(qualify.deck_agreement(transcript(runs[:1]), legacy), [])
        self.assertIn("its rules continue", qualify.deck_agreement(transcript(runs[:1]), self.DECK)[0])
        self.assertIn("its rules stop after 1", qualify.deck_agreement(transcript(runs), legacy)[0])


class HotPoints(unittest.TestCase):
    """Close final plate averages can occur with or without a bracket."""

    def runs(self, rising, falling):
        out = []
        for x, (early, late, period) in ((-0.9, rising), (-0.1, falling)):
            out.append(dict(run(20 / period, x), early=early, late=late))
        return out

    def test_settled_sides_that_differ_by_microvolts_are_one_equilibrium(self):
        # Local ngspice 47 transcripts of this core (probe/ in the record archive):
        # fs/bcs/bcs code 155 at 1.08 V and ff/wcs/typ code 52 at 1.32 V, both 125 C.
        for rising, falling in (((0.1310202, 0.1313648, 1.228953e-06), (0.1475883, 0.1313631, 1.228953e-06)),
                                ((0.1837992, 0.1838244, 1.272209e-06), (0.1845628, 0.1838177, 1.272245e-06))):
            with self.subTest(rising=rising):
                self.assertGreater(rising[1], falling[1])
                result = h.steady.bound(self.runs(rising, falling), 1.32)
                # 25 uV is a rise only if the averages are good to 5 uV.
                if rising[1] - rising[0] < 1e-4:
                    self.assertEqual(result["status"], "starts_met")
                    result = h.steady.bound([dict(r, slip=0) for r in self.runs(rising, falling)], 1.32)
                self.assertEqual(result["status"], "converged")
                self.assertLessEqual(result["f_low"], result["f_high"])
                self.assertLess(result["f_high"] / result["f_low"] - 1, 2.5e-4)

    def test_one_or_two_unresolved_drifts_leave_no_bracket(self):
        # ff/wcs/bcs code 52 at 1.32 V, 125 C: the first run moves 18.6 uV, under the
        # floor. The earlier deck stopped there and the point had no frequency.
        first = (0.1807476, 0.1807662, 1.197105e-06)
        self.assertEqual(h.steady.bound(self.runs(first, first)[:1], 1.32), {"status": "unbracketed"})
        for second in ((0.1815, 0.1807601, 1.197131e-06), (0.1807650, 0.1807655, 1.197105e-06)):
            with self.subTest(second=second):
                result = h.steady.bound(self.runs(first, second), 1.32)
                self.assertEqual(result["status"], "starts_met")
                self.assertNotIn("f_low", result)
                self.assertNotIn("f_high", result)

    def test_two_starts_that_do_not_meet_have_no_frequency(self):
        first = (0.1807476, 0.1807662, 1.197105e-06)
        for second in ((0.5, 0.5, 1.19e-06),                     # still 0.3 V apart
                       (0.1807100, 0.1807662, 1.197105e-06),     # upper start still rising
                       (0.1807650, 0.1808000, 1.197105e-06)):    # 34 uV apart
            with self.subTest(second=second):
                self.assertEqual(h.steady.bound(self.runs(first, second), 1.32), {"status": "unbracketed"})
        falling_low = (0.1808000, 0.1807662, 1.197105e-06)
        self.assertEqual(h.steady.bound(self.runs(falling_low, first), 1.32), {"status": "unbracketed"})
        moved = self.runs(first, (0.1815, 0.1807601, 1.197131e-06))
        moved[0]["x"] = -0.6  # not the deck's outermost starts
        self.assertEqual(h.steady.bound(moved, 1.32), {"status": "unbracketed"})

    def test_sides_further_apart_than_the_drift_floor_are_still_inverted(self):
        floor = h.steady.DRIFT_FLOOR
        rising, falling = (0.13, 0.1313, 1.25e-06), (0.14, 0.1313 - floor - 2e-6, 1.25e-06)
        with self.assertRaisesRegex(ValueError, "inverted"):
            h.steady.bound(self.runs(rising, falling), 1.2)

    def test_a_frequency_reversal_is_refused_on_both_sides_of_the_drift_floor(self):
        # Both starts end 1 uV apart. Whether the first one's drift is resolved
        # must not decide whether a lower frequency from the upper start passes.
        for drift in (19e-6, 21e-6, 150e-6):
            def runs(f_low, f_high):
                return self.runs((0.13 - drift, 0.13, 20 / f_low), (0.131001, 0.130001, 20 / f_high))
            with self.subTest(drift=drift):
                with self.assertRaisesRegex(ValueError, "inverted"):
                    h.steady.bound(runs(16.010e6, 16.000e6), 1.2)
                within = h.steady.bound(runs(16.0008e6, 16.000e6), 1.2)  # 50 ppm
                if drift < h.steady.DRIFT_FLOOR + 1.2e-4:  # one time step at the supply
                    self.assertEqual(within["status"], "starts_met")
                    self.assertNotIn("f_low", within)
                    continue
                self.assertEqual(within["status"], "converged")
                self.assertLess(within["f_low"], within["f_high"])
                self.assertEqual(h.steady.bound(runs(16.000e6, 16.010e6), 1.2)["status"], "too_wide")

    def test_a_falling_lower_start_is_repeated_and_has_no_frequency(self):
        # The deck moves xhi to the lower start, so its second run repeats it.
        runs = model_bisection(rest=-1.2)
        self.assertEqual([r["x"] for r in runs], [h.steady.X_LOW] * 2)
        self.assertEqual(h.steady.bound(runs, 1.2), {"status": "unbracketed"})


class LongRuns(unittest.TestCase):
    STARTS = qualify.window_starts(20)

    def log(self, hz=16e6, node=0.13, **extrema):
        count = len(self.STARTS)
        return long_log("below", -0.33, self.STARTS, [hz] * count, [node] * count, **extrema) + "LONG_DONE\n"

    def test_reads_each_window_and_the_last_windows_cycles(self):
        only, = qualify.long_runs(self.log(), self.STARTS)
        self.assertEqual((only["side"], only["x"]), ("below", -0.33))
        self.assertEqual([w["start_us"] for w in only["windows"]], self.STARTS)
        for window in only["windows"]:
            self.assertAlmostEqual(window["hz"], 16e6, delta=1e-3)
        self.assertEqual(len(only["rises"]), 21)
        self.assertTrue(qualify.swings(only, 1.08))
        shallow, = qualify.long_runs(self.log(high=0.95), self.STARTS)
        self.assertFalse(qualify.swings(shallow, 1.08))

    def test_rejects_unfinished_incomplete_and_disordered_runs(self):
        text = self.log()
        self.assertRaisesRegex(ValueError, "unfinished", qualify.long_runs,
                               text.replace("LONG_DONE", ""), self.STARTS)
        self.assertRaisesRegex(ValueError, "one finite qn3", qualify.long_runs,
                               text.replace("qn3  =", "qx3  ="), self.STARTS)
        self.assertRaisesRegex(ValueError, "no finite start", qualify.long_runs,
                               text.replace("below -0.33", "below nan"), self.STARTS)
        late = text.replace("qa2                 =  ", "qa2                 =  9")
        self.assertRaisesRegex(ValueError, "out of order", qualify.long_runs, late, self.STARTS)
        # The last window's cycles must end where its frequency and average do.
        for i in (0, 16, 20):
            line, = [line for line in text.splitlines() if line.startswith(f"qr{i} ")]
            moved = text.replace(line, f"qr{i}  =  {float(line.split()[-1]) + (1e-10 if i < 20 else 2e-6)!r}")
            self.assertRaisesRegex(ValueError, "not those of its frequency", qualify.long_runs, moved, self.STARTS)

    def test_a_neighbouring_cycles_extremum_does_not_count(self):
        text = self.log()
        good, = qualify.long_runs(text, self.STARTS)
        for name, when in (("qlo9", good["rises"][9] - 1e-12), ("qhi9", good["rises"][10] + 1e-12)):
            changed = re.sub(rf"^({name} .* at=).*", rf"\g<1>  {when!r}", text, flags=re.MULTILINE)
            run_, = qualify.long_runs(changed, self.STARTS)
            self.assertFalse(qualify.swings(run_, 1.08))
            self.assertEqual(run_["windows"], good["windows"])
        for bad in (text.replace("qlo9 ", "missing "), text.replace("qhi9 ", "qhi8 ")):
            with self.assertRaisesRegex(ValueError, "timed"):
                qualify.long_runs(bad, self.STARTS)

    def test_end_windows_that_read_the_same_cycles_are_refused(self):
        # The oscillation starts after the last window opens: each `meas` waits for
        # the same first rise, and a drifting plate would show no movement.
        text, last = self.log(), len(self.STARTS) - 1
        value = lambda name: re.search(rf"^{name}\s*=\s*(.*)$", text, re.MULTILINE)[1]
        collapsed = text
        for k in range(last - qualify.TAIL_WINDOWS + 1, last):
            for kind in "abcn":
                collapsed = re.sub(rf"^q{kind}{k}\s*=.*$", f"q{kind}{k}  =  {value(f'q{kind}{last}')}",
                                   collapsed, flags=re.MULTILINE)
        self.assertRaisesRegex(ValueError, "was not taken at 9.5 us", qualify.long_runs, collapsed, self.STARTS)

    def test_no_run_is_generated_that_is_too_long_to_resolve_settlement(self):
        self.assertEqual(qualify.window_starts(1000)[-1], 1000 - qualify.LAST_START_US)
        for deck in (qualify.release_deck, qualify.hold_deck):
            self.assertRaisesRegex(ValueError, "steps of 10 ns", deck, h.BASE_CORE.read_text(), *POINT, 1030)

    def test_no_long_run_is_not_an_error(self):
        self.assertEqual(qualify.long_runs("STEADY_DONE\nLONG_DONE\n", self.STARTS), [])


class TimeStep(unittest.TestCase):
    def test_every_transient_of_a_deck_needs_the_assumed_step(self):
        good = h.deck(h.BASE_CORE.read_text(), *POINT)
        h.steady.check_step(good)
        h.steady.check_step("* tran 1n 2u\nmeas tran a WHEN v(out)=1\n  tran 0.1n $&stop 0 0.1n\n")
        for card in ("tran 0.1n 9.5u", "tran 0.1n 9.5u 0 0.2n", "tran 0.1n 9.5u 0 0.1n uic", "tran 1n 9.5u 0 0.1n",
                     ".tran 0.1n 9.5u 0 0.2n", "TRAN 0.1n 9.5u 0 1n", "echo a; tran 0.1n 9.5u 0 1n"):
            with self.subTest(card=card), self.assertRaisesRegex(ValueError, "largest step"):
                h.steady.check_step(good + card + "\n")
        self.assertRaisesRegex(ValueError, "no transient", h.steady.check_step, "* title\nmeas tran a\n")


class WindowTiming(unittest.TestCase):
    """Two averages show a drift only if they were taken at their two times."""

    CYCLE = 62.5e-9

    def test_a_window_opens_within_a_cycle_of_its_start_and_spans_16(self):
        def on_time(opens, span):
            first = 3.5e-6 + opens * self.CYCLE
            return h.steady.on_time(3.5, first, first + span * self.CYCLE, self.CYCLE)
        for opens, span in ((0.01, 16), (1, 16), (0.5, 15.9), (0.5, 16.1)):
            self.assertTrue(on_time(opens, span), (opens, span))
        # Early, late by a cycle, late by the spacing of the windows, a pause inside.
        for opens, span in ((-0.5, 16), (1.5, 16), (40, 16), (0.5, 17), (0.5, 15), (0.5, 30)):
            self.assertFalse(on_time(opens, span), (opens, span))

    def test_the_windows_are_those_of_the_deck_that_ran(self):
        deck = h.steady.control(1.2)
        self.assertEqual(h.steady.window_starts(deck), (h.steady.EARLY_US, h.steady.LATE_US))
        earlier = deck.replace("TD=3.5u", "TD=1u").replace("TD=6u", "TD=3.5u")
        self.assertEqual(h.steady.window_starts(earlier), (1, 3.5))
        self.assertRaisesRegex(ValueError, "expected one early window", h.steady.window_starts, "* no deck\n")
        # Windows of the earlier deck are not taken for those of this one.
        log = transcript(bracket())
        self.assertNotIn("mistimed", h.steady.read_runs(log)[0])
        self.assertTrue(all(r["mistimed"] for r in h.steady.read_runs(log, h.steady.window_starts(earlier))))


@unittest.skipUnless(shutil.which("ngspice"), "ngspice not on PATH")
class SyntheticOscillator(unittest.TestCase):
    """Exercise the actual deck and measurement cards on known transients."""

    HEAD = ("late start\n.option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15\n{cards}"
            ".save v(out) v(boff)\n.control\n")

    def ngspice(self, cards, control):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "late.spice").write_text(
                self.HEAD.format(cards=cards) + control + "quit\n.endc\n.end\n")
            return subprocess.run(["ngspice", "-b", "late.spice"], cwd=tmp, text=True,
                                  capture_output=True, check=True, timeout=300).stdout

    def test_two_starts_meeting_below_equilibrium_cannot_select_the_wrong_code(self):
        # The clamp brings both starts to 0.18 V. Leakage needs 10 ms per
        # time constant for the remaining 40 mV, worth 16 kHz in both runs.
        corner = "ff-wcs-typ"
        points, observations, rows = {}, {}, []
        for code, rest_hz in ((52, 16016000), (53, 16000000)):
            name = qualify.name_of(corner, code, 1.2, 25)
            cards = f""".param x0=-0.9
.ic v(boff)={{x0}} v(phase)=0
Cb boff 0 1p
Vref ref 0 0.22
Rleak ref boff 10G
Bclip 0 boff I=max(0,(0.18-v(boff))/100k)
Bph 0 phase I={rest_hz}+400k*(v(boff)-0.22)
Cph phase 0 1
Bout out 0 V=0.6+0.6*sin(6.283185307179586*v(phase))
"""
            control = h.steady.control(1.2) + qualify.hold_block(1.2, 20)
            log = self.ngspice(cards, control)
            self.assertEqual(qualify.deck_agreement(log, control), [])
            self.assertEqual(qualify.long_runs(log, qualify.window_starts(20)), [])
            row = h.make_row(name, log, control)
            rows.append(row)
            runs = json.loads(row["evidence"])
            self.assertEqual(len(runs), 2)
            self.assertTrue(h.steady.swings(runs, 1.2))
            for r in runs:
                self.assertAlmostEqual(r["late"] - r["early"], 10e-6, delta=1e-6)
                self.assertAlmostEqual(r["late"], 0.18002, delta=1e-6)
            readings = [h.steady.WINDOW / r["period"] for r in runs]
            observations[code] = (min(readings) * (1 - h.steady.MARGIN),
                                  max(readings) * (1 + h.steady.MARGIN))
            # Release the plate with no initial voltage. Even the shortest
            # allowed run now measures both the 6 us reading and the tail.
            starts = qualify.window_starts(18.5)
            control = ("set numdgt=15\nset measureprec=15\ntran 0.1n 18.5u 0 0.1n\necho LONG_RUN release 0\n"
                       + qualify.window_cards(starts, 1.2) + "echo LONG_DONE\n")
            released = self.ngspice(cards.replace("v(boff)={x0} ", ""), control)
            release, = qualify.long_runs(released, starts)
            points[name] = qualify.compare(name, 1.2, runs, release, [])
            self.assertAlmostEqual(points[name]["release"]["hz"], rest_hz, delta=1)
            self.assertEqual(h.assess(row), ("starts_met", None))
            self.assertNotIn("raw_low_hz", points[name])
            self.assertEqual([r["hz"] for r in points[name]["start_readings"]], readings)
        # Treating the two observed frequencies as bounds would pick 52.
        # At 0.22 V it is 53 that hits the target exactly.
        self.assertEqual(h.nearest_candidates(observations), [52])
        self.assertEqual(qualify.ordering(points, [(corner, 52, 53)]), [])
        with self.assertRaisesRegex(ValueError, "no usable interval .*starts_met"):
            h.calibration_candidates(rows, {tuple(corner.split("-")): (52, 53)})

    def test_a_rising_plate_read_as_falling_bounds_nothing_from_above(self):
        # AVG starts at the sample before its first crossing, here up to 0.1 ns
        # early at a plate 0.37 V below its mean. At the last start the plate
        # rises 10 uV between the windows and the two averages read a 28 uV fall.
        rest = 16401470
        cards = f""".param x0=-0.9 f0={rest} tau=2.5m g=400000 d=0.19
.func z(t) {{ (d+x0)*exp(-t/tau) }}
.func phase(t) {{ 6.283185307179586*(f0*t+g*tau*(z(0)-z(t))) }}
Bout out 0 v=0.6+0.6*sin(phase(time))
Bplate boff 0 v=0.18+z(time)-0.37*cos(phase(time))
"""
        control = h.steady.control(1.2) + qualify.hold_block(1.2, 20)
        log = self.ngspice(cards, control)
        self.assertEqual(qualify.deck_agreement(log, control), [])
        runs = h.steady.read_runs(log)
        misread, = [r for r in runs if r["x"] == -0.2]
        self.assertAlmostEqual((misread["late"] - misread["early"]) * 1e6, -28.04, delta=0.1)
        self.assertEqual(h.steady.drift_direction(misread, 1.2), 0)
        # By the deck's rule it is the upper edge, and the rest frequency is outside.
        believed = h.steady.bound([dict(r, slip=0) for r in runs], 1.2)
        self.assertEqual(believed["status"], "converged")
        self.assertLess(believed["f_high"], h.F_TARGET * 1.025)
        # No start falls by more than the error, so nothing bounds it from above.
        self.assertEqual(h.steady.bound(runs, 1.2), {"status": "unbracketed"})
        holds = qualify.long_runs(log.partition("STEADY_DONE")[2], qualify.window_starts(20))
        qualify.check_hold(runs, holds, h.steady.LATE_US)
        # The hold does not rescue that bracket: its upper plate rises 83 uV.
        point = qualify.compare("synthetic", 1.2, [dict(r, slip=0) for r in runs], None, holds)
        self.assertAlmostEqual(point["hold"]["above_node_fall_uv"], -83.15, delta=0.1)
        self.assertIsNone(point["hold"]["edges_bracket"])
        self.assertIsNot(point["hold"]["consistent"], True)
        self.assertIsNone(qualify.held_interval(point))

    def test_uncrossed_held_means_can_both_miss_the_equilibrium(self):
        # The steep output shifts both measured frequencies in the same
        # direction. At equilibrium z=0, so the exact frequency is f0.
        corner, rest = "ff-wcs-typ", {52: 16020000, 53: 15980050}
        control = h.steady.control(1.2) + qualify.hold_block(1.2, 20)
        points, observed = {}, {}
        for code, f0 in rest.items():
            log = self.ngspice(f""".param x0=-0.9 f0={f0} tau=2u g=400000 d=0.34
.func z(t) {{(d+x0)*exp(-t/tau)}}
.func phase(t) {{6.283185307179586*(f0*t+g*tau*(z(0)-z(t))+0.6)}}
Bout out 0 v=0.6+0.6*tanh(200*sin(phase(time)))
Bplate boff 0 v=0.18+z(time)-0.27*cos(phase(time))
""", control)
            runs = h.steady.read_runs(log)
            self.assertEqual(h.steady.replay_problems(runs, control), [])
            holds = qualify.long_runs(log, qualify.window_starts(20))
            qualify.check_hold(runs, holds, h.steady.LATE_US)
            name = qualify.name_of(corner, code, 1.2, 25)
            points[name] = point = qualify.compare(name, 1.2, runs, None, holds)
            hold = point["hold"]
            self.assertEqual(point["status"], "converged")
            self.assertTrue(hold["consistent"] and hold["swing"])
            self.assertEqual(hold["windows"]["crossed_ppm"], 0)
            observed[code] = hold["below_hz"], hold["above_hz"]
        self.assertEqual(h.nearest_candidates(observed), [52])
        self.assertEqual(h.nearest_candidates({c: (f, f) for c, f in rest.items()}), [53])
        entry, = qualify.ordering(points, [(corner, 52, 53)])
        for key in ("estimate_raw", "estimate_widened", "hold"):
            self.assertEqual(entry[key]["nearest"], [52, 53], key)
        for point, f0 in zip(points.values(), rest.values()):
            low, high = qualify.held_interval(point)
            self.assertLessEqual(low, f0)
            self.assertGreaterEqual(high, f0)

    def bumped_holds(self, bump, plate=""):
        """Two codes whose frequency is no monotonic function of the plate near equilibrium.

        The lower run passes f0 + `bump` at 9.5 us and ends at f0 + 20 kHz; the
        upper one ends at f0 + 30 kHz. `plate` is added to the plate voltage alone.
        Checks that the holds order no codes, and would name the wrong one if
        they were believed.
        """
        corner, rest = "ff-wcs-typ", {52: 16010000, 53: 15980000}
        control = h.steady.control(1.2) + qualify.hold_block(1.2, 20)
        points, blind = {}, {}
        for code, f0 in rest.items():
            log = self.ngspice(f""".param x0=-0.9 f0={f0} tau=4u
.func z(t) {{(0.5+x0)*exp(-t/tau)}}
.ic v(ph)=0
Cph ph 0 1
Bph 0 ph I=f0+pwl(z(time),-1,-55k,-0.00090,-55k,-0.00060,{bump},-0.00040,{bump},-0.00036,20k,-0.00002,20k,0,0,0.00002,30k,0.0006,30k,0.00090,55k,1,55k)
Bout out 0 v=0.6+0.6*sin(6.283185307179586*v(ph))
Bplate boff 0 v=0.18+z(time){plate}-0.27*cos(6.283185307179586*v(ph))
""", control)
            runs = h.steady.read_runs(log)
            self.assertEqual(h.steady.replay_problems(runs, control), [])
            holds = qualify.long_runs(log, qualify.window_starts(20))
            qualify.check_hold(runs, holds, h.steady.LATE_US)
            name = qualify.name_of(corner, code, 1.2, 25)
            points[name] = point = qualify.compare(name, 1.2, runs, None, holds)
            hold = point["hold"]
            self.assertIs(hold["consistent"], False)
            self.assertIsNone(qualify.held_interval(point))
            # The plates move inward, the end means do not cross and no window leaves the interval.
            self.assertTrue(hold["edges_bracket"] and hold["swing"])
            self.assertEqual(hold["crossed_ppm"], 0)
            for side in ("below", "above"):
                self.assertEqual(hold["windows"][f"{side}_outside_widened_ppm"], 0)
            self.assertAlmostEqual(hold["common_high_hz"] - f0, 32573, delta=20)
            blind[code] = qualify.held_interval(dict(hold=dict(hold, consistent=True)))
        # Without the check the holds would name 53, and 52 is the nearer one.
        self.assertEqual(h.nearest_candidates(blind), [53])
        self.assertEqual(h.nearest_candidates({c: (f, f) for c, f in rest.items()}), [52])
        entry, = qualify.ordering(points, [(corner, 52, 53)])
        self.assertEqual(entry["estimate_widened"]["nearest"], [52, 53])
        self.assertIsNone(entry["hold"])
        return [(point["hold"], f0) for point, f0 in zip(points.values(), rest.values())]

    def test_held_windows_that_no_frequency_fits_order_no_codes(self):
        # The runs cross by 625 ppm at 9.5 us and part again, so the end means do not.
        for hold, f0 in self.bumped_holds("40k"):
            self.assertGreater(hold["windows"]["crossed_ppm"], 600)
            self.assertAlmostEqual(hold["common_low_hz"] - f0, 37424, delta=20)
            self.assertLess(hold["common_low_node"], hold["common_high_node"])

    def test_a_held_frequency_that_turns_back_orders_no_codes(self):
        # The two runs never cross and one frequency fits all their windows, but
        # the lower one falls by 9 kHz after 9.5 us, 240 ppm beyond the timing error.
        for hold, f0 in self.bumped_holds("29k"):
            self.assertEqual(hold["windows"]["crossed_ppm"], 0)
            self.assertLess(hold["common_low_hz"], hold["common_high_hz"])
            turned = hold["below_reversal"]["hz"]
            self.assertEqual(turned["from_us"], 9.5)
            self.assertAlmostEqual(turned["beyond_error_ppm"], 241, delta=2)
            self.assertEqual((hold["below_reversal"]["node"], hold["above_reversal"]),
                             (None, dict(node=None, hz=None)))
            self.assertLess(hold["common_low_node"], hold["common_high_node"])

    def test_held_plates_that_pass_each_other_order_no_codes(self):
        # Each plate moves inward throughout, the lower one from 0.9 mV below the
        # upper to 1.5 mV above it. Every check of frequency and of direction passes.
        for hold, _ in self.bumped_holds("20k", plate="-0.0008*tanh(z(time)/0.00001)"):
            self.assertLess(hold["common_low_hz"], hold["common_high_hz"])
            self.assertEqual(hold["windows"]["crossed_ppm"], 0)
            for side in ("below", "above"):
                self.assertEqual(hold[f"{side}_reversal"], dict(node=None, hz=None))
            self.assertGreater(hold["below_node"] - hold["above_node"], 1.4e-3)
            self.assertGreater(hold["common_low_node"] - hold["common_high_node"], 1e-3)

    def test_a_coarser_time_step_breaks_the_error_bounds_and_is_refused(self):
        # At 0.75 ns the plate of the -0.3 V start, which rises 25 uV, reads a
        # 260 uV fall. The bound for 0.1 ns steps takes that for an upper edge.
        rest = 16401000
        control = h.steady.control(1.2)
        coarse = control.replace("tran 0.1n 9.5u 0 0.1n", "tran 0.75n 9.5u 0 0.75n")
        found = {}
        for deck in (control, coarse):
            log = self.ngspice(f""".param x0=-0.9 f0={rest} tau=1m g=400000 d=0.29
.func z(t) {{ (d+x0)*exp(-t/tau) }}
.func phase(t) {{ 6.283185307179586*(f0*t+g*tau*(z(0)-z(t))) }}
Bout out 0 v=0.6+0.6*sin(phase(time))
Bplate boff 0 v=0.18+z(time)-0.37*cos(phase(time))
""", deck)
            runs = h.steady.read_runs(log)
            self.assertEqual(h.steady.replay_problems(runs, deck), [])
            found[deck] = h.steady.bound(runs, 1.2)
            self.assertTrue(found[deck]["swing"])
        self.assertTrue(found[control]["f_low"] < rest < found[control]["f_high"])
        self.assertLess(found[coarse]["f_high"], h.F_TARGET * 1.025)
        self.assertGreater(rest, h.F_TARGET * 1.025)
        h.steady.check_step(control)
        self.assertRaisesRegex(ValueError, "largest step of 0.1n", h.steady.check_step, coarse)

    def test_an_unprinted_sample_can_hide_drift_even_with_a_good_fit(self):
        # The isolated sources set breakpoints. The plate falls 9 uV/us
        # (72 uV over the tail) but AVG's unseen start mimics a linear trend.
        starts = qualify.window_starts(30)
        log = self.ngspice(""".param f0=16000000 t0=30n
.func phase(t) {6.283185307179586*(f0*(t-t0)-1800000*(t-23.53u)^2)}
Bout out 0 v=0.6+0.6*sin(phase(time))
Bplate boff 0 v=0.19-9*time-0.27*cos(phase(time))
Va ca 0 pulse(0 1.2 1000.05n 0.1n 0.1n 0.1n 2000.02n)
Vb cb 0 pulse(0 1.2 3.01n 0.1n 0.1n 0.1n 2000.025n)
""", "set numdgt=15\nset measureprec=15\ntran 0.1n 30u 0 0.1n\necho LONG_RUN release 0\n"
            + qualify.window_cards(starts, 1.2) + "echo LONG_DONE\n")
        release, = qualify.long_runs(log, starts)
        self.assertTrue(qualify.swings(release, 1.2))
        end = qualify.tail(release, 1.2)
        self.assertAlmostEqual(end["node_moved_uv"], -49.91, delta=0.1)
        self.assertAlmostEqual(end["node_drift_uv"], -50.40, delta=0.1)
        printed_only = qualify.release_motion([dict(w, step_s=0) for w in release["windows"][-5:]], 1.2)
        self.assertTrue(printed_only["settled"])
        self.assertAlmostEqual(printed_only["node_slip_bound_uv"], 2.16, delta=0.01)
        self.assertIsNone(end["settled"])
        self.assertAlmostEqual(end["node_slip_bound_uv"], 122.14, delta=0.01)
        self.assertGreater(end["node_drift_uncertainty_uv"], 120)

    def test_a_weak_cycle_cannot_borrow_the_previous_low(self):
        # $&qr0 rounds 117.50035 us down to 117.500 us. The preceding low
        # would pass even though the output stays above 0.12 V in cycle 0.
        starts = qualify.window_starts(120)
        log = self.ngspice("""Vwave raw 0 PULSE(0 1.2 0.3n 0.1n 0.1n 30n 62.5n)
Bout out 0 v=max(v(raw),0.24*(time>117.51u)*(time<117.58u))
Bplate boff 0 v=0.2*exp(-time/2u)
""", "set numdgt=15\nset measureprec=15\ntran 0.1n 120u 0 0.1n\necho LONG_RUN release 0\n"
            + qualify.window_cards(starts, 1.2)
            + "meas tran exact MIN v(out) FROM=117.50035u TO=117.56285u\necho LONG_DONE\n")
        run_, = qualify.long_runs(log, starts)
        self.assertAlmostEqual(float(re.search(r"^exact\s*=\s*(\S+)", log, re.MULTILINE)[1]), 0.24)
        self.assertEqual(run_["lows"][0], 0)
        self.assertLess(run_["low_times"][0], run_["rises"][0])
        self.assertIsNone(qualify.tail(run_, 1.2)["settled"])
        self.assertFalse(qualify.swings(run_, 1.2))

    def test_two_starts_that_read_one_set_of_cycles_have_not_met(self):
        def runs(gate):
            log = self.ngspice(f""".param x0=-0.9 f0=16meg tau=20u df=20k
.func phase(t) {{ 6.283185307179586*(f0*t+df*tau*(1-exp(-t/tau))) }}
Bout out 0 v={gate}*(0.6+0.6*sin(phase(time)))
Bplate boff 0 v=0.18+0.04*exp(-time/tau)-0.27*cos(phase(time))+(x0+0.05)*exp(-time/0.2u)
""", h.steady.control(1.2))
            return h.steady.read_runs(log)
        late = runs("(time > 6.035u)")
        self.assertEqual([r["early"] - r["late"] for r in late], [0, 0])
        self.assertEqual(h.steady.bound(late, 1.2), {"status": "mistimed_windows"})
        # Even without the timing check, the two close readings cannot bound a frequency.
        believed = h.steady.bound([{k: v for k, v in r.items() if k != "mistimed"} for r in late], 1.2)
        self.assertEqual(believed["status"], "starts_met")
        self.assertGreater(20 / late[0]["period"], h.F_TARGET * 1.0007)
        # With the output on throughout, the same plate falls 3.8 mV.
        whole = runs("1")
        self.assertAlmostEqual(whole[0]["late"] - whole[0]["early"], -3.829e-3, delta=1e-6)
        self.assertEqual(h.steady.bound(whole, 1.2), {"status": "unbracketed"})

    def test_a_release_whose_end_windows_coincide_is_no_evidence(self):
        starts = qualify.window_starts(30)
        def log(gate):
            return self.ngspice(f""".param t0=1.9515e-05 f0=16016016.016016014 tau=5e-06 df=300 d0=0.0003
.func dt(t) {{ t-t0 }}
.func phase(t) {{ 6.283185307179586*(f0*(t-t0)+df*tau*(1-exp(-dt(t)/tau))) }}
Bout out 0 v={gate}*(0.6+0.6*sin(phase(time)))
Bplate boff 0 v=0.18+d0*exp(-dt(time)/tau)-0.27*cos(phase(time))
""", "set numdgt=15\nset measureprec=15\ntran 0.1n 30u 0 0.1n\necho LONG_RUN release 0\n"
                + qualify.window_cards(starts, 1.2) + "echo LONG_DONE\n")
        late = log("(time > 27.5u)")
        self.assertEqual(len(set(re.findall(r"^qa\d+\s*=\s*(\S+)", late, re.MULTILINE))), 1)
        self.assertRaisesRegex(ValueError, "was not taken at", qualify.long_runs, late, starts)
        whole, = qualify.long_runs(log("1"), starts)
        self.assertIs(qualify.tail(whole, 1.2)["settled"], False)


# End windows that ngspice 47 measured (start in us, qa, qb, average, and the two
# edges the average used), with the cards of window_cards and the release deck's options.
# A plate that drifts at -34 uV/us under a 0.27 V cosine in phase with v(out):
#   .param t0=0.0002295056 f0=15978500
#   .func phase(t) { 6.283185307179586*(f0*(t-t0)-8000000*(t-t0)^2) }
#   Bout out 0 v=0.6+0.6*sin(phase(time))
#   Bplate boff 0 v=0.19-34*time+0.27*cos(phase(time))
DRIFTING = (
    (229.5, 2.295055999998510e-04, 2.305069460602708e-04, 1.820594883715141e-01, 2.295060000000000e-04, 2.305070280037054e-04),
    (231.5, 2.315082931241537e-04, 2.325096411926160e-04, 1.822604133817574e-01, 2.315080000000000e-04, 2.325100280038455e-04),
    (233.5, 2.335109902646341e-04, 2.345123403411783e-04, 1.819222312434422e-01, 2.335110000000000e-04, 2.345120280039855e-04),
    (235.5, 2.355136914213047e-04, 2.365150435059892e-04, 1.818535737295456e-01, 2.355140000000000e-04, 2.365150280041257e-04),
    (237.5, 2.375163965941941e-04, 2.385177506870472e-04, 1.820545118294147e-01, 2.375160000000000e-04, 2.385180280042658e-04))
# ff/wcs/typ code 53 from the release, 1.20 V, 25 C, in the archive of this record.
RELEASED = (
    (229.5, 2.295049542824237e-04, 2.305063230103183e-04, 1.819593846230158e-01, 2.295050000000000e-04, 2.305060469127584e-04),
    (231.5, 2.315076927040512e-04, 2.325090627780731e-04, 1.819555252141717e-01, 2.315080000000000e-04, 2.325090055173483e-04),
    (233.5, 2.335104305217181e-04, 2.345118003144107e-04, 1.816812745575686e-01, 2.335100000000000e-04, 2.345120096924757e-04),
    (235.5, 2.355131707398396e-04, 2.365145415672790e-04, 1.816594700081068e-01, 2.355130000000000e-04, 2.365150942488220e-04),
    (237.5, 2.375159120460866e-04, 2.385172808881707e-04, 1.819331787982196e-01, 2.375160000000000e-04, 2.385170346860711e-04))
# Same settings, tran 0.1n 30u 0 0.1n. Frequency and plate relax together.
#   .param t0=1.9515e-05 f0=16016016.016016014 tau=5e-06 df=120 d0=0.0003
#   .func dt(t) { t-t0 }
#   .func phase(t) { 6.283185307179586*(f0*(t-t0)+df*tau*(1-exp(-dt(t)/tau))) }
#   Bout out 0 v=0.6+0.6*sin(phase(time))
#   Bplate boff 0 v=0.18+d0*exp(-dt(time)/tau)-0.27*cos(phase(time))
COUPLED = (
    (19.5, 1.951499999985028e-05, 2.051399321525766e-05, 1.802971267867176e-01, 1.951500000000000e-05, 2.051402800003285e-05),
    (21.5, 2.151298765938852e-05, 2.251198310971262e-05, 1.802081535415767e-01, 2.151300000000000e-05, 2.251202800003723e-05),
    (23.5, 2.351097938400290e-05, 2.450997633303527e-05, 1.801484891159398e-01, 2.351100000000000e-05, 2.451002800004161e-05),
    (25.5, 2.550897383461103e-05, 2.650797178866230e-05, 1.801084788473969e-01, 2.550900000000000e-05, 2.650802800004599e-05),
    (27.5, 2.750697011324389e-05, 2.850596874125119e-05, 1.800816484290099e-01, 2.750700000000000e-05, 2.850602800005038e-05))
COUPLED_ENDS = (2.076374172080844e-05, 2.276173210747668e-05, 2.475972566082526e-05,
                2.675772133777661e-05, 2.875571843879404e-05)


def measured_windows(rows):
    return [dict(start_us=start, node=node, step_s=h.steady.SAMPLE_STEP_S, avg_duration_s=end - first,
                 slip=h.steady.edge_slip(f"qn0  =  {node!r} from=  {a!r} to=  {b!r}\n", "qn0", first, end))
            for start, first, end, node, a, b in rows]


class Settling(unittest.TestCase):
    """Window edges lose digits on their way into the average; that must not decide settlement."""

    LIMIT_UV = 64

    def net_uv(self, windows):
        return (windows[-1]["node"] - windows[0]["node"]) * 1e6

    def windows(self, drift, offset_ns=0.0, excess=-0.27, hz=15978500.0, slip=None, bend=0.0):
        """Five averages of a plate drifting at `drift` uV/us, with the edges cut to six digits."""
        rows = []
        for k in range(5):
            first = (229.5 + 2 * k) * 1e-6 + offset_ns * 1e-9 * (k + 1)
            end = first + 16 / hz
            a, b = float(f"{first:.5e}"), float(f"{end:.5e}")
            s = ((b - end) - (a - first)) / (b - a) if slip is None else slip[k]
            rows.append(dict(start_us=229.5 + 2 * k, slip=s, step_s=0, avg_duration_s=end - first,
                             node=0.18 + (drift * 2 * k + bend * k * k) * 1e-6 + excess * s))
        return rows

    def test_a_drifting_plate_whose_end_averages_agree_has_not_settled(self):
        windows = measured_windows(DRIFTING)
        self.assertAlmostEqual(self.net_uv(windows), -5.0, delta=0.1)
        drift, uncertainty = qualify.node_drift(windows)
        self.assertAlmostEqual(drift * 1e6, -34 * 8, delta=1)
        self.assertGreater(uncertainty * 1e6, 130)
        self.assertGreater((abs(drift) - uncertainty) * 1e6, self.LIMIT_UV)
        self.assertIs(qualify.settled(windows), False)

    def test_a_fit_can_explain_the_range_without_proving_settlement(self):
        windows = measured_windows(RELEASED)
        nodes = [w["node"] for w in windows]
        self.assertGreater(max(nodes) - min(nodes), 295e-6)
        exact_starts = [dict(w, step_s=0) for w in windows]
        drift, uncertainty = qualify.node_drift(exact_starts)
        self.assertLess((abs(drift) + uncertainty) * 1e6, self.LIMIT_UV)
        self.assertIs(qualify.settled(exact_starts), True)
        self.assertIsNone(qualify.settled(windows))

    def test_an_impossible_edge_voltage_cannot_explain_the_middle_windows(self):
        # The endpoints agree exactly and the residual of the fit vanishes.
        # Explaining the excursion by slip alone would require a 2 V ripple.
        for excess in (-2, 2):
            windows = self.windows(0, slip=[0, 5e-5, 1e-4, 5e-5, 0], excess=excess)
            self.assertIsNone(qualify.settled(windows))

    def test_settlement_must_survive_the_range_of_possible_edge_voltages(self):
        # The same plausible fit gives zero drift at either supply. The
        # independent bound is 60.75 uV at 1.08 V and 66.15 uV at 1.20 V.
        windows = self.windows(0, slip=[0, -1e-4, 0, -1e-4, 4.5e-5])
        self.assertIs(qualify.settled(windows, 1.08), True)
        self.assertIsNone(qualify.settled(windows, 1.20))

    def test_the_decision_follows_the_drift_wherever_the_edges_fall(self):
        masked = 0
        for excess in (-0.27, 0.27):
            for offset in range(0, 100, 3):
                with self.subTest(excess=excess, offset=offset):
                    at = dict(offset_ns=offset / 100, excess=excess)
                    self.assertIsNot(qualify.settled(self.windows(34, **at)), True)
                    self.assertIsNot(qualify.settled(self.windows(-34, **at)), True)
                    self.assertIsNot(qualify.settled(self.windows(0, **at)), False)
                    masked += abs(self.net_uv(self.windows(34, **at))) < self.LIMIT_UV
        self.assertGreater(masked, 0)  # the net move alone accepts some of these

    def test_drift_that_cannot_be_told_from_slip_is_inconclusive(self):
        line = [k * 2e-4 for k in range(5)]
        for drift in (0, 34):
            windows = self.windows(drift, slip=line)
            self.assertEqual(qualify.node_drift(windows)[1], float("inf"))
            self.assertIsNone(qualify.settled(windows))

    def test_movement_that_is_no_straight_line_is_inconclusive(self):
        # Down 150 uV and back: no net move, and not settled either.
        nodes = (0, -100e-6, -150e-6, -100e-6, 0)
        windows = [dict(w, node=0.18 + node) for w, node in zip(self.windows(0, slip=[0] * 5), nodes)]
        self.assertAlmostEqual(self.net_uv(windows), 0, delta=1e-6)
        self.assertIsNone(qualify.settled(windows))

    def test_an_average_over_another_window_is_refused(self):
        line = "qn0  =  1.8e-01 from=  2.295060e-04 to=  {}\n"
        self.assertRaisesRegex(ValueError, "another window", h.steady.edge_slip,
                               line.format("2.325070e-04"), "qn0", 2.295056e-04, 2.305069e-04)
        self.assertRaisesRegex(ValueError, "expected the edges", h.steady.edge_slip,
                               "qn0  =  1.8e-01\n", "qn0", 2.295056e-04, 2.305069e-04)

    def test_slip_uses_the_duration_of_the_printed_average(self):
        line = "qn0 = 0.1 from= 1e-6 to= 2.0005e-6\n"
        slip = h.steady.edge_slip(line, "qn0", 1e-6, 2e-6)
        self.assertAlmostEqual(slip, 0.5 / 1000.5, places=14)
        self.assertAlmostEqual(slip + h.steady.unseen_start(slip, 1e-6, 1e-10), 0.6 / 1000.6, places=14)

    def test_a_systematic_start_error_can_mimic_motion_in_either_direction(self):
        # Five samples at the same phase, all with zero printed slip. A
        # linear ramp of unseen start errors leaves the fit no scatter.
        for sign in (-1, 1):
            windows = self.windows(0, slip=[0] * 5, hz=16e6)
            for k, w in enumerate(windows):
                w.update(node=0.18 + sign * k * 25e-6, step_s=h.steady.SAMPLE_STEP_S)
            motion = qualify.release_motion(windows, 1.2)
            self.assertAlmostEqual(motion["node_drift_uv"], sign * 100)
            self.assertGreater(motion["node_drift_uncertainty_uv"], 100)
            self.assertIsNone(motion["settled"])

    def test_a_smaller_step_can_resolve_a_quiet_plate(self):
        windows = self.windows(0, slip=[0] * 5, hz=16e6)
        for step, expected in ((0.1e-9, None), (0.01e-9, True)):
            measured = [dict(w, step_s=step) for w in windows]
            self.assertIs(qualify.settled(measured, 1.2), expected)


def relaxing(f0, stop_us, tau_us=31, volts=0.34, per_volt=4e5, saturation_hz=0):
    """Windows of a release with one exponentially relaxing plate.

    The cycles of f0*t + per_volt*volts*tau*(1 - exp(-t/tau)) and the plate average
    volts*exp(-t/tau) over 16 of them. ngspice 47 gives the same frequencies to
    0.004 Hz for f0 = 16019180 and 240 us, with the deck's solver options and
      Bout out 0 v=0.6+0.6*sin(phase(time))
      Bplate boff 0 v=0.18+0.34*exp(-time/31u)-0.27*cos(phase(time))
    """
    tau, windows = tau_us * 1e-6, []
    b = 0.0005  # V, half of the extra frequency change at this distance

    def cycles(t):
        z = volts * math.exp(-t / tau)
        return (f0 * t + per_volt * tau * (volts - z)
                + saturation_hz * tau * math.log((b + volts) / (b + z)))

    def crossing(n, t):
        for _ in range(50):
            z = volts * math.exp(-t / tau)
            t -= (cycles(t) - n) / (f0 + per_volt * z + saturation_hz * z / (b + z))
        return t

    for start in qualify.window_starts(stop_us):
        n = math.ceil(cycles(start * 1e-6))
        first, end, last = (crossing(n + k, start * 1e-6) for k in (0, 16, 20))
        node = volts * tau / (end - first) * (math.exp(-first / tau) - math.exp(-end / tau))
        windows.append(dict(start_us=start, first_rise=first, last_rise=last, hz=20 / (last - first),
                            node=0.18 + node, slip=0.0, step_s=0, avg_duration_s=end - first))
    return windows


class ChangeStillToCome(unittest.TestCase):
    """A plate that hardly moves over the end windows can still be far from its equilibrium."""

    def test_the_distance_left_by_an_exponential_is_recovered(self):
        for tau in (5, 31, 100):
            at = lambda t: 0.34 * math.exp(-t / tau)
            for since in (6, 100):
                moved, drift = at(since) - at(237.5), at(229.5) - at(237.5)
                if at(237.5) > 1e-9:
                    left = qualify.distance_left(moved, 237.5 - since, drift, 8)
                    self.assertAlmostEqual(left / at(237.5), 1, delta=1e-4)
        # Movement at a constant rate has no end in sight.
        self.assertEqual(qualify.distance_left(0.3, 200, 0.012, 8), math.inf)
        # A plate that first falls at a constant rate, as the archived ones do, is bounded too.
        left = qualify.distance_left(0.2 + at(0), 200 + 237.5, at(229.5) - at(237.5), 8)
        self.assertGreater(left, at(237.5))

    def test_the_interval_holds_the_equilibrium_whenever_it_is_given(self):
        given = 0
        for tau in (10, 20, 31, 40, 60):
            for stop in range(100, 420, 20):
                for scatter in (0, 4e-6, 8e-6):
                    windows = relaxing(16e6, stop, tau)
                    for w, sign in zip(windows[-5:], (1, -1, 1, -1, 1)):
                        w["node"] += sign * scatter
                    residual = qualify.residual_hz(windows, 1.2, 4e5) if qualify.settled(windows[-5:], 1.2) else None
                    if residual is not None:
                        given += 1
                        self.assertLessEqual(min(w["hz"] for w in windows[-5:]) - residual, 16e6, (tau, stop))
        self.assertGreater(given, 50)

    def test_no_bound_without_a_relaxation_or_with_a_resolved_drift(self):
        windows = relaxing(16e6, 401)
        self.assertIsNone(qualify.residual_hz(windows, 1.2))
        self.assertGreater(qualify.residual_hz(windows, 1.2, 4e5), 0)
        for invalid in (0, -1, math.nan, math.inf):
            self.assertRaisesRegex(ValueError, "sensitivity", qualify.residual_hz, windows, 1.2, invalid)
        flat = [dict(w, node=0.18) for w in windows]
        self.assertIs(qualify.settled(flat[-5:], 1.2), True)
        self.assertIsNone(qualify.residual_hz(flat, 1.2, 4e5))
        # A slow state too small to be seen relaxing, caught because it still moves.
        creeping = [dict(w, node=w["node"] - 3e-6 * k) for k, w in enumerate(windows)]
        self.assertIs(qualify.settled(creeping[-5:], 1.2), True)
        self.assertIsNone(qualify.residual_hz(creeping, 1.2, 4e5))

    def test_a_second_slower_state_is_bounded_while_it_shows(self):
        # 20 mV relax at 60 us beside the 0.34 V at 10 us; scatter hides the last drift.
        given = 0
        for stop in range(200, 420, 20):
            windows = relaxing(16e6, stop, 10)
            for w in windows:
                more = 0.02 * math.exp(-w["start_us"] / 60)
                w["node"], w["hz"] = w["node"] + more, w["hz"] + 4e5 * more
            for w, sign in zip(windows[-5:], (1, -1, 1, -1, 1)):
                w["node"] += sign * 8e-6
            residual = qualify.residual_hz(windows, 1.2, 4e5) if qualify.settled(windows[-5:], 1.2) else None
            if residual is not None:
                given += 1
                self.assertLessEqual(min(w["hz"] for w in windows[-5:]) - residual, 16e6, stop)
        self.assertGreater(given, 3)


class HeldEdges(unittest.TestCase):
    """A hold counts only as a repeat of its own bisection's two edges."""

    STARTS = qualify.window_starts(20)

    def check(self, bisection, *long):
        runs = [qualify.long_runs(long_log(side, x, self.STARTS, [hz] * len(self.STARTS),
                                           [0.13] * len(self.STARTS)) + "LONG_DONE\n", self.STARTS)[0]
                for side, x, hz in long]
        qualify.check_hold(bisection, runs, h.steady.LATE_US)

    def test_each_side_repeats_the_start_and_frequency_of_its_own_edge(self):
        # Rising from -0.31 V at 50 ppm above the falling run: a reversal the
        # estimate tolerates, so the sides cannot be matched by sorting.
        low, high = h.F_TARGET * (1 + 2.5e-5), h.F_TARGET * (1 - 2.5e-5)
        edges = [run(low, -0.31, 1e-3), run(high, -0.30, -1e-3)]
        self.assertEqual(h.steady.bound(edges, 1.32)["status"], "converged")
        self.check(edges, ("below", -0.31, low), ("above", -0.30, high))
        for problem, below, above in (
                ("does not repeat", ("below", -0.31, high), ("above", -0.30, low)),
                ("does not repeat", ("below", -0.31, low * (1 + 2e-6)), ("above", -0.30, high)),
                ("starts at", ("below", -0.90, low), ("above", -0.30, high)),
                ("starts at", ("below", -0.31, low), ("above", -0.31, high))):
            with self.subTest(below=below, above=above):
                self.assertRaisesRegex(ValueError, problem, self.check, edges, below, above)

    def test_a_bracket_needs_both_runs_and_two_starts_that_met_need_none(self):
        edges = bracket()
        below, above = (("below", -0.31, 20 / edges[0]["period"]), ("above", -0.30, 20 / edges[1]["period"]))
        self.check(edges, below, above)
        for long in ((), (below,), (above,), (above, below)):
            with self.subTest(sides=[side for side, *_ in long]):
                self.assertRaisesRegex(ValueError, "expected held runs", self.check, edges, *long)
        met = [run(h.F_TARGET, h.steady.X_LOW), run(h.F_TARGET, h.steady.X_HIGH)]
        self.check(met)
        self.assertRaisesRegex(ValueError, "expected held runs", self.check, met, below, above)


class Comparison(unittest.TestCase):
    """What the report calls consistent with the estimate, and what it does not."""

    STARTS = qualify.window_starts(20)

    def long(self, side, hz, node_end=0.13, node_start=None, first_hz=None, step_s=0):
        """Analytic windows with exact edges unless a sampling step is given."""
        count = len(self.STARTS)
        node_start = node_end if node_start is None else node_start
        nodes = [node_start + (node_end - node_start) * k / (count - 1) for k in range(count)]
        # A different reading up to and including the window the bisection reads.
        early = sum(start <= h.steady.LATE_US for start in self.STARTS)
        frequencies = [first_hz or hz] * early + [hz] * (count - early)
        only, = qualify.long_runs(long_log(side, -0.3, self.STARTS, frequencies, nodes) + "LONG_DONE\n",
                                  self.STARTS)
        for w in only["windows"]:
            w["step_s"] = step_s
        return only

    def released(self, hz):
        """A release that fell 60 mV and then stayed at `hz`."""
        release = self.long("release", hz)
        for window, above in zip(release["windows"], (60e-3, 45e-3, 30e-3)):
            window["node"] += above
            window["hz"] += 4e5 * above
        return release

    def compare(self, release=None, holds=None):
        return qualify.compare(NAME, 1.08, bracket(half=2e-5), release, holds)

    def test_a_release_still_on_its_way_cannot_pick_the_wrong_code(self):
        # Equilibrium at exactly f0: code 52 is nearer by 100 Hz. After 240 us both
        # runs pass for settled, still read 72 Hz high on average, and would name 53.
        corner, low, high = "ff-wcs-typ", 52, 53
        def ordered(stop_us):
            points = {}
            for code, f0 in ((low, 16019180), (high, 15980720)):
                name, windows = qualify.name_of(corner, code, 1.2, 25), relaxing(f0, stop_us)
                release = dict(self.long("release", f0), windows=windows)
                # Linear by construction, including the last fraction of a mV.
                points[name] = qualify.compare(name, 1.2, bracket(f0), release, None, max_hz_per_v=4e5)
            releases = [p["release"] for p in points.values()]
            self.assertEqual([r["settled"] for r in releases], [True, True])
            self.assertEqual(h.nearest_candidates({c: (r["hz"],) * 2 for c, r in zip((low, high), releases)}),
                             [high] if stop_us == 240 else [low])
            return releases, qualify.ordering(points, [(corner, low, high)])[0]["release"]
        releases, entry = ordered(240)
        self.assertEqual([round(r["hz"], 2) for r in releases], [16019251.64, 15980791.64])
        self.assertEqual([round(r["node_drift_uv"]) for r in releases], [-46, -46])
        self.assertIsNone(entry)
        releases, entry = ordered(401)
        for release, f0 in zip(releases, (16019180, 15980720)):
            self.assertLessEqual(release["equilibrium_hz"][0], f0)
            self.assertLessEqual(f0, release["equilibrium_hz"][1])
        self.assertEqual(entry["nearest"], [low])

    def test_one_relaxing_plate_with_increasing_sensitivity_cannot_decide_a_close_pair(self):
        # f(z) = f0 + 400000*z + 5000*z/(0.0005+z). The secants from
        # >= 5 mV peak near 1.16 MHz/V, but f'(0) is 10.4 MHz/V. A 219 us
        # release in ngspice 47 gave means of 16019232.68 and 15980882.64 Hz.
        corner, pair = "ff-wcs-typ", {52: 16019150, 53: 15980800}
        points, bounded = {}, {}
        for code, f0 in pair.items():
            name = qualify.name_of(corner, code, 1.2, 25)
            windows = relaxing(f0, 219, tau_us=20, saturation_hz=5000)
            release = dict(self.long("release", f0), windows=windows)
            args = name, 1.2, bracket(f0, half=2e-4), release, None
            points[name] = qualify.compare(*args)
            reading = points[name]["release"]
            self.assertTrue(reading["swing"] and reading["settled"])
            self.assertLess(abs(reading["node_drift_uv"]), reading["node_drift_uncertainty_uv"])
            self.assertAlmostEqual(reading["hz"], f0 + 82.66, delta=0.05)
            self.assertIsNone(reading["equilibrium_hz"])
            # With the analytic derivative limit both candidates remain possible.
            bounded[name] = qualify.compare(*args, max_hz_per_v=10.4e6)
            lo, hi = bounded[name]["release"]["equilibrium_hz"]
            self.assertLessEqual(lo, f0)
            self.assertGreaterEqual(hi, f0)
        means = {code: (p["release"]["hz"],) * 2 for code, p in zip(pair, points.values())}
        self.assertEqual(h.nearest_candidates(means), [53])
        self.assertEqual(h.nearest_candidates({code: (f, f) for code, f in pair.items()}), [52])
        pairs = [(corner, 52, 53)]
        self.assertIsNone(qualify.ordering(points, pairs)[0]["release"])
        self.assertEqual(qualify.ordering(bounded, pairs)[0]["release"]["nearest"], [52, 53])
        # Earlier summaries contained an interval but no independent limit.
        for point in bounded.values():
            del point["release"]["max_hz_per_v"]
        self.assertIsNone(qualify.ordering(bounded, pairs)[0]["release"])

    def test_a_run_without_full_swing_is_compared_and_names_no_code(self):
        corner, low, high = "ff-wcs-typ", 52, 53
        def entry(part, side=None):
            points = {}
            for code, hz in ((low, 16.025e6), (high, 15.978e6)):
                runs = bracket(hz, 2e-5)
                release = self.released(hz)
                holds = [self.long("below", hz * (1 - 1e-5), node_end=0.1310, node_start=0.1300),
                         self.long("above", hz * (1 + 1e-5), node_end=0.1330, node_start=0.1340)]
                for run_ in (release, *holds):
                    run_["highs"] = [1.2] * 20
                if code == high:
                    if part == "estimate":
                        runs[-1]["highs"][19] = 1.0
                    if part == "release":
                        release["highs"][-1] = 1.0
                    if part == "hold":
                        holds[side]["highs"][-1] = 1.0
                points[qualify.name_of(corner, code, 1.2, 25)] = qualify.compare(
                    NAME, 1.2, runs, release, holds, max_hz_per_v=4e5)
            weak = points[qualify.name_of(corner, high, 1.2, 25)]
            self.assertEqual((weak["swing"], weak["release"]["swing"], weak["hold"]["swing"]),
                             tuple(part != name for name in ("estimate", "release", "hold")))
            self.assertEqual(weak["release"]["outside_raw_ppm"], 0)
            found, = qualify.ordering(points, [(corner, low, high)])
            return {label: found[label] and found[label]["nearest"]
                    for label in ("estimate_raw", "estimate_widened", "release", "hold")}
        whole = entry(None)
        self.assertEqual(whole, dict(estimate_raw=[high], estimate_widened=[low, high],
                                     release=[high], hold=[high]))
        self.assertEqual(entry("estimate"), whole | dict(estimate_raw=None, estimate_widened=None))
        self.assertEqual(entry("release"), whole | dict(release=None))
        for side in (0, 1):
            self.assertEqual(entry("hold", side), whole | dict(hold=None))

    def test_settled_release_inside_the_interval_is_consistent(self):
        point = self.compare(self.long("release", h.F_TARGET * (1 + 1e-5), first_hz=h.F_TARGET * 1.01))
        self.assertTrue(point["release"]["settled"] and point["release"]["consistent"])
        self.assertEqual(point["release"]["outside_raw_ppm"], 0)
        self.assertAlmostEqual(point["release"]["early_reading_above_raw_ppm"], 1e4, delta=30)

    def test_coupled_exponential_drift_cannot_pick_the_wrong_code(self):
        # The first equilibrium is nearer by 34 Hz, but the still-moving
        # frequency averages 16,016,072 Hz and would give the opposite order.
        corner, low, high = "ff-wcs-typ", 52, 53
        first, second = 16016016.016016014, 15983950
        release = self.long("release", first)
        release["windows"][-5:] = [
            dict(w, hz=20 / (end - row[1]))
            for w, row, end in zip(measured_windows(COUPLED), COUPLED, COUPLED_ENDS)]
        points = {}
        for code, hz, r in ((low, first, release), (high, second, self.released(second))):
            name = qualify.name_of(corner, code, 1.2, 25)
            points[name] = qualify.compare(name, 1.2, bracket(hz), r, None, max_hz_per_v=4e5)
        moving, flat = (p["release"] for p in points.values())
        self.assertAlmostEqual(moving["hz"], 16016071.74, delta=0.01)
        self.assertAlmostEqual(moving["node_moved_uv"], -215.48, delta=0.01)
        self.assertIs(moving["settled"], False)
        self.assertIs(flat["settled"], True)
        self.assertIsNotNone(flat["equilibrium_hz"])
        self.assertIsNone(qualify.ordering(points, [(corner, low, high)])[0]["release"])
        self.assertAlmostEqual(moving["node_slip_bound_uv"], 126.60, delta=0.01)
        self.assertIsNone(moving["node_drift_uv"])  # an unphysical 39.77 V fit

    def test_release_reading_is_labelled_with_the_window_the_bisection_read(self):
        release = self.long("release", h.F_TARGET)
        for start, hz in ((3.5, 16.1e6), (6, 16.2e6)):
            qualify.late_window(release, start)["hz"] = hz
        for late_us, hz in ((3.5, 16.1e6), (6, 16.2e6)):
            entry = qualify.compare(NAME, 1.08, bracket(half=2e-5), release, None, late_us=late_us)["release"]
            self.assertEqual((entry["bisection_window_us"], entry["hz_at_bisection_window"]), (late_us, hz))
            self.assertNotIn("hz_at_3p5us", entry)

    def test_a_slipped_window_is_allowed_for_and_an_unexplained_one_is_inconclusive(self):
        release = self.long("release", h.F_TARGET)
        for window, slip in zip(release["windows"][-5:], (2e-4, -1e-4, -9e-4, 1e-4, 2e-4)):
            window["slip"] = slip
            window["node"] -= 0.27 * slip
        release["windows"][-3]["hz"] *= 1 + 5e-5
        entry = self.compare(release)["release"]
        self.assertIs(entry["settled"], True)
        self.assertAlmostEqual(entry["node_moved_uv"], 0, delta=1e-6)
        self.assertAlmostEqual(entry["node_drift_uv"], 0, delta=1e-3)
        self.assertAlmostEqual(entry["node_range_uv"], 297, delta=1e-6)
        # The same averages with no slip to explain them.
        for window in release["windows"]:
            window["slip"] = 0.0
        self.assertIsNone(self.compare(release)["release"]["settled"])
        self.assertEqual(entry["outside_raw_ppm"], 0)
        self.assertAlmostEqual(entry["worst_end_window_outside_raw_ppm"], 30, delta=1)

    def test_settled_release_outside_the_widened_interval_is_not(self):
        point = self.compare(self.long("release", h.F_TARGET * (1 + 2e-4)))
        self.assertTrue(point["release"]["settled"])
        self.assertFalse(point["release"]["consistent"])
        self.assertAlmostEqual(point["release"]["outside_raw_ppm"], 180, delta=1)
        self.assertAlmostEqual(point["release"]["outside_widened_ppm"], 80, delta=1)

    def test_unsettled_release_is_only_an_upper_bound(self):
        above = self.compare(self.long("release", h.F_TARGET * 1.005, node_end=0.40, node_start=0.45))
        self.assertFalse(above["release"]["settled"])
        self.assertTrue(above["release"]["consistent"])
        below = self.compare(self.long("release", h.F_TARGET * 0.999, node_end=0.40, node_start=0.45))
        self.assertFalse(below["release"]["consistent"])

    def test_an_upper_edge_that_keeps_rising_does_not_bracket(self):
        # sf/typ/typ code 83 at 1.32 V, -40 C on the 1 us window: both edges rose.
        holds = [self.long("below", h.F_TARGET * (1 + 2.5e-5), node_end=0.1154, node_start=0.1114),
                 self.long("above", h.F_TARGET * (1 + 1.0e-4), node_end=0.1171, node_start=0.1142)]
        hold = self.compare(holds=holds)["hold"]
        self.assertFalse(hold["edges_bracket"])
        self.assertAlmostEqual(hold["above_outside_raw_ppm"], 80, delta=1)
        self.assertFalse(hold["consistent"])
        falling = [self.long("below", h.F_TARGET * (1 - 9e-5), node_end=0.1110, node_start=0.1114),
                   self.long("above", h.F_TARGET * (1 - 3e-5), node_end=0.1140, node_start=0.1142)]
        hold = self.compare(holds=falling)["hold"]
        self.assertFalse(hold["edges_bracket"])
        self.assertAlmostEqual(hold["below_outside_raw_ppm"], -70, delta=1)
        self.assertFalse(hold["consistent"])

    def test_an_excursion_between_the_ends_of_a_hold_does_not_bracket(self):
        # Both plates end inward of where the bisection read them.
        def held(side, move):
            holds = [self.long("below", h.F_TARGET * (1 - 1e-5), node_end=0.1310, node_start=0.1300),
                     self.long("above", h.F_TARGET * (1 + 1e-5), node_end=0.1330, node_start=0.1340)]
            windows = qualify.held_windows(holds[side], h.steady.LATE_US)
            for w in windows[1:-1]:
                w["node"] = windows[0]["node"] + move
            return self.compare(holds=holds)["hold"]
        for side, name, sign in ((0, "below", -1), (1, "above", 1)):
            other = "above" if name == "below" else "below"
            hold = held(side, sign * 30e-6)
            self.assertAlmostEqual(hold[f"{name}_reversal"]["node"]["moved_uv"], sign * 30)
            self.assertEqual(hold[f"{other}_reversal"], dict(node=None, hz=None))
            self.assertIs(hold["edges_bracket"], False)
            self.assertIs(hold["consistent"], False)
            self.assertIsNone(qualify.held_interval(dict(hold=hold)))
            # Less than the deck's floor is no direction.
            self.assertTrue(held(side, sign * 10e-6)["consistent"])

    def test_hold_runs_must_not_cross_or_leave_the_widened_interval(self):
        below = dict(node_end=0.1310, node_start=0.1300)
        above = dict(node_end=0.1330, node_start=0.1340)
        inside = self.compare(holds=[self.long("below", h.F_TARGET * (1 - 1e-5), **below),
                                     self.long("above", h.F_TARGET * (1 + 1e-5), **above)])
        self.assertTrue(inside["hold"]["consistent"])
        self.assertEqual(inside["hold"]["crossed_ppm"], 0)
        crossing = [self.long("below", h.F_TARGET * (1 + 5e-5), **below),
                    self.long("above", h.F_TARGET * (1 - 1e-5), **above)]
        # With exact edges no one frequency is above the first and below the second.
        self.assertIs(self.compare(holds=crossing)["hold"]["consistent"], False)
        for w in (w for side in crossing for w in side["windows"]):
            w["step_s"] = h.steady.SAMPLE_STEP_S
        crossed = self.compare(holds=crossing)
        self.assertAlmostEqual(crossed["hold"]["crossed_ppm"], 60, delta=1)
        self.assertAlmostEqual(crossed["hold"]["below_outside_raw_ppm"], 30, delta=1)
        self.assertTrue(crossed["hold"]["edges_bracket"] and crossed["hold"]["consistent"])
        outside = self.compare(holds=[self.long("below", h.F_TARGET * (1 + 2e-4)),
                                      self.long("above", h.F_TARGET * (1 + 3e-4))])
        self.assertIs(outside["hold"]["consistent"], False)
        # Edges that did not move by more than one time step can explain show neither.
        for still in (dict(node_end=0.1300), dict(node_end=0.13008, node_start=0.1300)):
            hold = self.compare(holds=[self.long("below", h.F_TARGET * (1 - 1e-5),
                                                 step_s=h.steady.SAMPLE_STEP_S, **still),
                                       self.long("above", h.F_TARGET * (1 + 1e-5), **above)])["hold"]
            self.assertIsNone(hold["edges_bracket"])
            self.assertIsNone(hold["consistent"])
            self.assertIsNone(qualify.held_interval(dict(hold=hold)))

    def test_held_plates_may_only_pass_by_their_errors_and_the_floor(self):
        def held(excess, slips=(0.0, 0.0), step_s=0):
            runs = [self.long("below", h.F_TARGET * (1 - 1e-5), node_end=0.1310 + excess, node_start=0.1300,
                              step_s=step_s),
                    self.long("above", h.F_TARGET * (1 + 1e-5), node_end=0.1310, node_start=0.1320, step_s=step_s)]
            for run_, slip in zip(runs, slips):
                run_["windows"][-1]["slip"] = slip
            hold = self.compare(holds=runs)["hold"]
            self.assertTrue(hold["edges_bracket"])
            return hold["consistent"]
        self.assertTrue(held(19e-6))
        self.assertFalse(held(21e-6))
        # The errors of the two runs are independent, whatever the sign of each slip.
        for slips in ((1e-4, 1e-4), (-1e-4, 1e-4)):
            self.assertTrue(held(20e-6 + 1.9e-4 * 1.08, slips))
            self.assertFalse(held(20e-6 + 2.1e-4 * 1.08, slips))
        # A step before the printed start is allowed for on both sides.
        unseen = 2 * 1.08 * h.steady.SAMPLE_STEP_S / 1e-6
        self.assertTrue(held(20e-6 + 0.95 * unseen, step_s=h.steady.SAMPLE_STEP_S))
        self.assertFalse(held(20e-6 + 1.05 * unseen, step_s=h.steady.SAMPLE_STEP_S))

    def test_held_runs_that_part_are_not_consistent(self):
        # Each run leaves by its own end while its node moves inward and its first
        # window repeats the bisection's: 15.984 and 16.016 MHz around 16 MHz.
        raw = h.F_TARGET * (1 - 2e-5), h.F_TARGET * (1 + 2e-5)
        below = dict(hz=15.984e6, node_end=0.1310, node_start=0.1300, first_hz=raw[0])
        above = dict(hz=16.016e6, node_end=0.1330, node_start=0.1340, first_hz=raw[1])
        inside = dict(hz=h.F_TARGET, first_hz=None)
        for low, high in ((below, above), (below, above | inside), (below | inside, above)):
            hold = self.compare(holds=[self.long("below", **low), self.long("above", **high)])["hold"]
            self.assertTrue(hold["edges_bracket"])
            self.assertFalse(hold["consistent"])
            self.assertEqual(hold["crossed_ppm"], 0)
        hold = self.compare(holds=[self.long("below", **below), self.long("above", **above)])["hold"]
        self.assertLess(hold["repeat_of_edge_window_ppm"], 1e-3)
        self.assertAlmostEqual(hold["below_outside_raw_ppm"], -981, delta=1)
        self.assertAlmostEqual(hold["above_outside_raw_ppm"], 980, delta=1)

    def test_one_window_outside_or_crossed_is_reported_apart_from_the_means(self):
        def held(k, factor):
            step = h.steady.SAMPLE_STEP_S
            runs = [self.long("below", h.F_TARGET * (1 - 1e-5), node_end=0.1310, node_start=0.1300, step_s=step),
                    self.long("above", h.F_TARGET * (1 + 1e-5), node_end=0.1330, node_start=0.1340, step_s=step)]
            runs[0]["windows"][k]["hz"] *= factor
            return self.compare(holds=runs)["hold"]
        late = [w["start_us"] for w in self.long("below", h.F_TARGET)["windows"]].index(h.steady.LATE_US)
        for k in (late + 1, -2):
            hold = held(k, 1 + 6e-5)
            self.assertLess(hold["crossed_ppm"], 1)
            self.assertAlmostEqual(hold["windows"]["crossed_ppm"], 40, delta=1)
            self.assertAlmostEqual(hold["windows"]["below_outside_raw_ppm"], 30, delta=1)
            self.assertTrue(hold["consistent"])
            # The allowance holds for every window, not for the mean.
            self.assertFalse(held(k, 1 + 2e-4)["consistent"])
        # A window before the one the bisection reads is not evidence.
        self.assertEqual(held(late - 1, 1 + 2e-4)["windows"]["crossed_ppm"], 0)

    def test_a_release_not_shown_to_settle_orders_no_codes(self):
        corner, low, high = "ff-wcs-typ", 52, 53
        def entry(bump):
            points = {}
            for code, hz in ((low, 16.025e6), (high, 15.978e6)):
                release = self.released(hz)
                release["windows"][-3]["node"] += bump
                points[qualify.name_of(corner, code, 1.2, 25)] = qualify.compare(
                    NAME, 1.2, bracket(hz, 2e-5), release, None, max_hz_per_v=4e5)
            return qualify.ordering(points, [(corner, low, high)])[0]["release"]
        self.assertEqual(entry(0)["nearest"], [high])
        self.assertIsNone(entry(300e-6))

    def test_the_distance_of_an_interval_around_the_target_starts_at_zero(self):
        corner, low, high = "ff-wcs-typ", 52, 53
        points = {qualify.name_of(corner, code, 1.2, 25): dict(raw_low_hz=f - 320, raw_high_hz=f + 320,
                                                               low_hz=f - 320, high_hz=f + 320, swing=True)
                  for code, f in ((low, h.F_TARGET), (high, h.F_TARGET - 20e3))}
        entry, = qualify.ordering(points, [(corner, low, high)])
        self.assertEqual(entry["estimate_raw"]["distance_khz"], {"52": [0, 0.32], "53": [19.68, 20.32]})
        self.assertEqual(entry["estimate_raw"]["nearest"], [low])

    def test_a_hold_that_is_no_bracket_orders_no_codes(self):
        corner, low, high = "ff-wcs-typ", 52, 53
        def point(hz, rose):
            holds = [self.long("below", hz * (1 - 1e-5), node_end=0.1310, node_start=0.1300),
                     self.long("above", hz * (1 + 1e-5), node_end=0.1340 + rose, node_start=0.1340)]
            return qualify.compare(NAME, 1.2, bracket(hz, 2e-5), None, holds)
        def nearest(rose):
            points = {qualify.name_of(corner, low, 1.2, 25): point(16.025e6, rose),
                      qualify.name_of(corner, high, 1.2, 25): point(15.978e6, -1e-3)}
            entry, = qualify.ordering(points, [(corner, low, high)])
            return entry["hold"] and entry["hold"]["nearest"]
        self.assertEqual(nearest(-1e-3), [high])
        self.assertIsNone(nearest(161e-6))

    def test_crossing_error_applies_at_both_ends_of_every_held_window(self):
        step, hz = h.steady.SAMPLE_STEP_S, h.F_TARGET
        holds = [self.long("below", hz, node_start=0.129, step_s=step),
                 self.long("above", hz, node_start=0.131, step_s=step)]
        # Interior windows of the tail set the extrema, not the end means.
        holds[0]["windows"][-3]["hz"] -= 100
        holds[1]["windows"][-2]["hz"] += 200
        point = self.compare(holds=holds)
        low, high = qualify.held_interval(point)
        self.assertAlmostEqual(low, 20 / (20 / (hz - 100) + 2 * step))
        self.assertAlmostEqual(high, 20 / (20 / (hz + 200) - 2 * step))
        # Older summaries only have the measured means.
        del point["hold"]["below_low_hz"]
        self.assertIsNone(qualify.held_interval(point))


class ArchivedFalseAcceptance(unittest.TestCase):
    """tt/wcs/wcs code 43 at 1.20 V, -15 C on the #63 core: a 4 us reading was once accepted."""

    def setUp(self):
        with (PILOT / "archive.csv").open(newline="") as stream:
            self.rows = {row["id"].rsplit("-", 1)[1]: row for row in csv.DictReader(stream)}
        with (PILOT / "archive-bisect.csv").open(newline="") as stream:
            self.bisection, = [row for row in csv.DictReader(stream)
                               if row["id"] == "tt-wcs-wcs-043-1.20--015"]

    def windows(self, side):
        windows = []
        for start in (4, 32, 64, 132):
            hz = float(self.rows[side][f"mhz_{start}us"]) * 1e6
            windows.append(dict(start_us=start, hz=hz, node=float(self.rows[side][f"node_{start}us"]),
                                slip=0.0, step_s=h.steady.SAMPLE_STEP_S, avg_duration_s=qualify.AVERAGED / hz))
        return windows

    def test_the_release_reading_is_never_called_settled(self):
        release = self.windows("release")
        for first, last in zip(release, release[1:]):
            rate = abs(last["node"] - first["node"]) / (last["start_us"] - first["start_us"])
            self.assertGreater(rate, qualify.FLOOR_RATE)
        self.assertIsNot(qualify.settled(release), True)
        # The old rule compared 20-cycle windows 1.25 us apart: under 20 ppm here.
        per_us = (release[0]["hz"] / release[1]["hz"] - 1) / (release[1]["start_us"] - release[0]["start_us"])
        self.assertLess(per_us * 1.25, 20e-6)

    def test_the_estimate_excludes_it_and_the_edge_runs_close_on_the_estimate(self):
        # The historical CSV has rounded extrema without times and no edges of
        # its averages. Recollect from the original transcript, by its own rule.
        with self.assertRaisesRegex(ValueError, "status disagrees"):
            h.assess(self.bisection)
        name = self.bisection["id"]
        with tempfile.TemporaryDirectory() as tmp, tarfile.open(PILOT / "evidence.tar.xz") as archive:
            members = [m for m in archive if m.name.startswith("./archive-bisect/")]
            archive.extractall(tmp, members=members, filter="data")
            row = h.unit_row(Path(tmp) / "archive-bisect/out" / name, name, self.bisection["deck_sha256"],
                             recorded=True)
        for key, value in self.bisection.items():
            if key != "evidence":
                self.assertEqual(str(row[key]), value, key)
        status, (low, high) = h.assess(row)
        self.assertEqual(status, "too_wide")
        self.assertLess(high / low - 1, 5e-4)
        release, below, above = (self.windows(side) for side in ("release", "below", "above"))
        self.assertGreater(release[0]["hz"] / high - 1, 0.010)
        self.assertGreater(release[-1]["hz"] / high - 1, 0.010)
        for windows, sign in ((below, 1), (above, -1)):
            changes = [sign * (b["hz"] - a["hz"]) for a, b in zip(windows, windows[1:])]
            self.assertTrue(all(change > 0 for change in changes))
        self.assertLess(below[-1]["hz"], above[-1]["hz"])
        self.assertLessEqual(below[-1]["hz"], high)
        self.assertGreaterEqual(above[-1]["hz"], low)


class EarlierTables(Workspace):
    def test_the_pilots_tables_replay_by_the_rule_they_were_made_with(self):
        extract(PILOT / "evidence.tar.xz", self.work / "evidence")
        subprocess.run([sys.executable, PILOT / "replay.py", self.work / "evidence", self.work / "out"],
                       check=True, capture_output=True)
        made = sorted((self.work / "out").iterdir())
        self.assertEqual(len(made), 8)
        for path in made:
            self.assertEqual(path.read_bytes(), (PILOT / path.name).read_bytes(), path.name)


class BankSelection(Workspace):
    """A code is held only when the window resolves it; two candidates both get a grid."""

    def rows(self, nearest, step=40e3, half=2e-5):
        rows = []
        for name, codes in bank.WINDOWS.items():
            for code in codes:
                hz = h.F_TARGET + step * (nearest[name] - code)
                point = h.point_id(bank.corner_of(name), code, 1.2, 25)
                runs = bracket(hz, half)
                result = h.steady.bound(runs, 1.2)
                rows.append(dict(id=point, evidence=json.dumps(runs),
                                 **{k: result.get(k, "") for k in h.FIELDS if k != "evidence"}))
        return rows

    def test_resolved_ambiguous_and_edge_windows(self):
        centre = {name: codes[len(codes) // 2] for name, codes in bank.WINDOWS.items()}
        chosen = bank.selection(self.rows(centre))
        for name, entry in chosen.items():
            self.assertEqual((entry["held_code"], entry["grid_codes"]), (centre[name], [centre[name]]))
        halfway = {name: code + 0.5 for name, code in centre.items()}
        chosen = bank.selection(self.rows(halfway))
        for name, entry in chosen.items():
            self.assertIsNone(entry["held_code"])
            self.assertEqual(entry["grid_codes"], [centre[name], centre[name] + 1])
        edge = {name: codes[0] for name, codes in bank.WINDOWS.items()}
        chosen = bank.selection(self.rows(edge))
        for entry in chosen.values():
            self.assertEqual((entry["held_code"], entry["grid_codes"]), (None, []))

    def test_missing_calibration_point_prevents_a_held_code(self):
        centre = {name: codes[len(codes) // 2] for name, codes in bank.WINDOWS.items()}
        rows = self.rows(centre)[1:]
        first = next(iter(bank.WINDOWS))
        chosen = bank.selection(rows)
        self.assertEqual(chosen[first]["not_run"], [bank.WINDOWS[first][0]])
        self.assertEqual(chosen[first]["grid_codes"], [])

    def test_grade_needs_all_24_points_and_counts_each_bound(self):
        name, code = "tt-typ-typ", 83
        points = bank.grid_ids(name, code)
        self.assertEqual(len(points), 24)
        rows = []
        for i, point in enumerate(points):
            runs = bracket(h.F_TARGET * (1 + (0.013 if i == 0 else 0.001)))
            vdd = h.parse_id(point)[2]
            result = h.steady.bound(runs, vdd)
            rows.append(dict(id=point, evidence=json.dumps(runs),
                             **{k: result.get(k, "") for k in h.FIELDS if k != "evidence"}))
        graded = bank.grade(name, code, rows)
        self.assertTrue(graded["0.025"]["all_24_inside"])
        self.assertEqual(graded["0.012"]["outside"], [points[0]])
        self.assertFalse(graded["0.012"]["all_24_inside"])
        short = bank.grade(name, code, rows[:-1])
        self.assertEqual(short["not_run"], [points[-1]])
        self.assertFalse(short["0.025"]["all_24_inside"])


TABLES = ("summary.json", "bisections.csv", "long-runs.csv", "last-window-cycles.csv",
          "bank-cal.csv", "bank-grid.csv", "bank-summary.json")
# The second qualification request, made after the windows moved.
RETIMED = {name: name.replace(".", "-retimed.") for name in TABLES[:4]}


class RecordFigures(unittest.TestCase):
    """What the record concludes, from its committed tables."""

    @classmethod
    def setUpClass(cls):
        cls.first = json.loads((RECORD / "summary.json").read_text())
        cls.second = json.loads((RECORD / "summary-retimed.json").read_text())

    def test_the_early_windows_took_a_rising_run_for_the_upper_edge(self):
        self.assertEqual(self.first["bisection_reads_from_us"], 3.5)
        self.assertEqual(self.first["hold"]["run"], 12)
        self.assertEqual(self.first["hold"]["edges_do_not_bracket"],
                         ["ff-wcs-typ-052-1.20-+025", "ff-wcs-typ-053-1.20-+025",
                          "sf-typ-typ-083-1.32--040", "ss-bcs-wcs-096-1.08--040", "ss-bcs-wcs-096-1.20-+025"])
        self.assertEqual(self.first["hold"]["direction_unresolved"],
                         ["fs-bcs-bcs-155-1.08-+125", "fs-bcs-bcs-155-1.32-+125"])

    def test_two_upper_edges_rose_only_between_the_ends_of_their_hold(self):
        for code, to_us, moved, error in ((52, 69.5, 284.65, 156.81), (53, 40, 260.76, 191.50)):
            hold = self.first["points"][f"ff-wcs-typ-{code:03}-1.20-+025"]["hold"]
            self.assertLess(-hold["above_node_fall_uv"], hold["above_node_error_uv"])
            node = hold["above_reversal"]["node"]
            self.assertEqual((node["from_us"], node["to_us"], round(node["moved_uv"], 2), round(node["error_uv"], 2)),
                             (3.5, to_us, moved, error))
            self.assertIsNone(hold["below_reversal"]["node"])
            self.assertIs(hold["consistent"], False)

    def test_no_held_frequency_turns_back_and_no_retimed_plate_does(self):
        holds = [[p["hold"] for p in s["points"].values() if "hold" in p] for s in (self.first, self.second)]
        self.assertEqual([len(found) for found in holds], [12, 10])
        reversals = [[hold[f"{side}_reversal"] for hold in found for side in ("below", "above")] for found in holds]
        self.assertTrue(all(r["hz"] is None for found in reversals for r in found))
        self.assertEqual([sum(r["node"] is not None for r in found) for found in reversals], [5, 0])

    def test_the_present_windows_close_from_both_sides_at_eight_points(self):
        self.assertEqual(self.second["bisection_reads_from_us"], h.steady.LATE_US)
        hold, release = self.second["hold"], self.second["release"]
        self.assertEqual((hold["run"], hold["edges_do_not_bracket"], hold["inconsistent"]), (10, [], []))
        self.assertEqual(hold["direction_unresolved"], ["sf-typ-typ-083-1.32-+125", "sf-typ-typ-083-1.32--040"])
        # Means of the five end windows, then the worst single window.
        self.assertEqual((hold["worst_outside_raw_ppm"], round(hold["worst_crossed_ppm"], 1)), (0, 3.8))
        self.assertEqual((round(hold["worst_window_outside_raw_ppm"], 1),
                          round(hold["worst_window_crossed_ppm"], 1)), (0.3, 16.5))
        self.assertEqual(release["inconsistent"], [])
        # The two points without edges are two starts that met.
        without = [p for p in self.second["points"].values() if "hold" not in p]
        self.assertEqual([(p["bisection_runs"], p["status"]) for p in without], [(2, "starts_met")] * 2)
        for p in without:
            self.assertNotIn("raw_low_hz", p)
            self.assertNotIn("low_hz", p)
            self.assertIsNone(p["release"]["settled"])
            self.assertIsNone(p["release"]["outside_raw_ppm"])
            self.assertIsNone(p["release"]["consistent"])
            self.assertEqual(len(p["start_readings"]), 2)
            for reading in p["start_readings"]:
                self.assertAlmostEqual(reading["hz"], p["release"]["hz"], delta=12)

    def test_no_release_proves_settlement_but_all_keep_their_readings(self):
        for summary, count in ((self.first, 12), (self.second, 10)):
            releases = {name: p["release"] for name, p in summary["points"].items() if "release" in p}
            counts = summary["release"]
            self.assertEqual((counts["run"], counts["with_interval"]), (12, count))
            self.assertEqual((counts["settled"], counts["settled_with_interval"]), (0, 0))
            self.assertIsNone(counts["worst_outside_raw_ppm"])
            self.assertEqual(sum(r["outside_raw_ppm"] is not None for r in releases.values()), count)
            fast = sorted(n for n in releases if n.startswith(("ff-", "fs-")))
            self.assertEqual(len(fast), 7)
            self.assertEqual(counts["inconclusive"], fast)
            for name, r in releases.items():
                self.assertIs(r["settled"], None if name in fast else False, name)
                self.assertGreater(r["node_unseen_start_uv"], 64)
                self.assertGreater(r["node_slip_bound_uv"], 64)
            # The seven previously accepted releases retain the same measured
            # comparisons. Two have no bracket in the second request.
            compared = [releases[n] for n in fast if releases[n]["outside_raw_ppm"] is not None]
            self.assertEqual(len(compared), count - 5)
            worst = [round(max(abs(r[key]) for r in compared), 1)
                     for key in ("outside_raw_ppm", "worst_end_window_outside_raw_ppm")]
            self.assertEqual(worst, [3.2, 4.3] if summary is self.first else [0, 0])
            hot = releases["sf-typ-typ-083-1.32-+125"]
            self.assertGreater(abs(hot["node_moved_uv"]) - hot["node_slip_bound_uv"], 64)

    def test_the_archive_does_not_establish_an_independent_code_order(self):
        for summary in (self.first, self.second):
            for p in summary["points"].values():
                self.assertTrue(p["swing"])
                if "release" in p:
                    for key in ("max_hz_per_v", "residual_hz", "equilibrium_hz"):
                        self.assertIsNone(p["release"][key])
            for pair in summary["ordering"]:
                points = [summary["points"][qualify.name_of(pair["corner"], code, 1.2, 25)]
                          for code in pair["codes"]]
                self.assertTrue(all(p["release"]["settled"] is None and not p["release"]["swing"] for p in points))
                self.assertFalse(all(p["hold"]["swing"] for p in points))
                self.assertIsNone(pair["release"])
                self.assertIsNone(pair["hold"])
                self.assertEqual(pair["estimate_widened"]["nearest"], pair["codes"])
        # Second: the fs/bcs/bcs runs crossed.
        self.assertGreater(self.second["points"]["fs-bcs-bcs-156-1.20-+025"]["hold"]["crossed_ppm"], 0)

    def test_the_cycle_tables_keep_the_reported_extrema_and_show_the_gaps(self):
        cycles = outside = missing = 0
        for suffix in ("", "-retimed"):
            runs = {}
            with (RECORD / f"last-window-cycles{suffix}.csv").open() as stream:
                for row in csv.DictReader(stream):
                    # The releases appear in both reports.
                    if suffix and row["side"] == "release":
                        continue
                    runs.setdefault((row["unit"], row["side"]), []).append(row)
            for rows in runs.values():
                lows = [float(r["min_at_s"]) for r in rows]
                for row, low in zip(rows, lows):
                    first, last = float(row["rise_s"]), float(row["next_rise_s"])
                    self.assertTrue(first < float(row["max_at_s"]) < last)
                    self.assertEqual(row["swing"], str(first < low < last))
                    cycles += 1
                    outside += not first < low < last
                    missing += not any(first < t < last for t in lows)
        self.assertEqual((cycles, outside, missing), (1120, 72, 53))

    def test_the_early_windows_left_a_cold_upper_edge_below_the_steady_state(self):
        name = "sf-typ-typ-083-1.32--040"
        hold = self.first["points"][name]["hold"]
        self.assertGreater(-hold["above_node_fall_uv"], 10 * hold["above_node_error_uv"])
        with (RECORD / "long-runs.csv").open(newline="") as stream:
            read, = [float(r["hz_20_cycles"]) for r in csv.DictReader(stream)
                     if (r["unit"], r["side"], r["window_start_us"]) == (f"hold-{name}", "above", "3.5")]
        self.assertAlmostEqual((hold["above_hz"] / read - 1) * 1e6, 78, delta=1)
        self.assertEqual(self.second["points"][name]["status"], "too_wide")

    def test_six_complete_grids_are_inside_the_wide_bound_and_one_is_missing(self):
        held = json.loads((RECORD / "bank-summary.json").read_text())
        self.assertEqual((held["status"], held["grid_units_without_a_row"], held["known_units_without_a_row"]),
                         ("provisional subset", {}, {}))
        grades = {(name, g["code"]): g for name, c in held["corners"].items() for g in c["held"]}
        # ss/wcs/typ code 47 can win too, and its grid was never requested.
        missing = grades.pop(("ss-wcs-typ", 47))
        self.assertTrue(held["corners"]["ss-wcs-typ"]["conditional"])
        self.assertNotIn("attempted", missing)
        self.assertEqual((missing["expected"], missing["bounded"], len(missing["not_run"])), (24, 1, 23))
        self.assertFalse(missing["0.025"]["all_24_inside"])
        self.assertEqual(sorted(grades), [("fs-bcs-bcs", 155), ("fs-bcs-bcs", 156), ("ss-wcs-typ", 46),
                                          ("ss-wcs-wcs", 29), ("tt-typ-typ", 83), ("tt-typ-typ", 84)])
        for key, g in grades.items():
            self.assertEqual((g["bounded"], g["invalid"], g["0.025"]["all_24_inside"]), (24, [], True), key)
        self.assertEqual({key: len(g["0.012"]["outside"]) for key, g in grades.items() if g["0.012"]["outside"]},
                         {("fs-bcs-bcs", 155): 1, ("fs-bcs-bcs", 156): 1, ("ss-wcs-typ", 46): 4, ("ss-wcs-wcs", 29): 4})
        low = min(grades.values(), key=lambda g: g["min"]["error_low"])["min"]
        high = max(grades.values(), key=lambda g: g["max"]["error_high"])["max"]
        self.assertEqual((low["id"], round(low["error_low"], 4)), ("ss-wcs-wcs-029-1.08-+125", -0.0163))
        self.assertEqual((high["id"], round(high["error_high"], 4)), ("fs-bcs-bcs-155-1.08-+125", 0.0172))

    def test_both_requests_replay_their_decks_decisions(self):
        for summary, units in ((self.first, 24), (self.second, 12)):
            self.assertEqual((summary["deck_agreement"]["units_checked"],
                              summary["deck_agreement"]["disagreeing"]), (units, {}))
            self.assertLess(summary["deck_agreement"]["worst_print_rounding_ppm"], 0.41)
            self.assertEqual((summary["units"]["not_run"], summary["units"]["failed"]), ([], {}))


class RecordReplay(unittest.TestCase):
    """The committed tables come from the archive, and the record's figures from the tables."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.work = Path(tmp.name)
        extract(RECORD / "evidence.tar.xz", cls.work)
        cls.out = cls.work / "o"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            qualify.report(cls.work / "qualify", cls.out)
            qualify.report(cls.work / "qualify-retimed", cls.out / "retimed")
            bank.report(cls.work / "bank", cls.work / "qualify", cls.out)
        cls.summary = json.loads((RECORD / "summary.json").read_text())
        cls.bank = json.loads((RECORD / "bank-summary.json").read_text())

    def test_tables_replay_byte_for_byte(self):
        for name in TABLES:
            self.assertEqual((self.out / name).read_bytes(), (RECORD / name).read_bytes(), name)

    def test_retimed_tables_replay_byte_for_byte(self):
        for name, committed in RETIMED.items():
            self.assertEqual((self.out / "retimed" / name).read_bytes(), (RECORD / committed).read_bytes(), name)

    def test_period_rounding_includes_the_bank(self):
        rounding = []
        windows = 0
        for path in self.work.glob("**/out/*/stdout.bin"):
            if path.parent.name.startswith("rel-"):
                continue
            log = path.read_text(errors="replace")
            runs = h.steady.read_runs(log)
            windows += len(runs)
            _, _, vdd, _ = h.parse_id(path.parent.name.removeprefix("hold-"))
            self.assertTrue(h.steady.swings(runs, vdd), path.parent.name)
            rounding.append((qualify.print_rounding_ppm(runs), path.parent.name))
        self.assertEqual((len(rounding), windows), (209, 1959))
        worst, point = max(rounding)
        self.assertEqual((round(worst, 3), point), (0.405, "ss-wcs-typ-046-1.32--015"))

    def test_a_hold_is_reported_when_its_release_is_missing_or_failed(self):
        point = "fs-bcs-bcs-155-1.20-+025"
        rel, hold = f"rel-{point}", f"hold-{point}"
        for state in ("missing", "failed"):
            with self.subTest(release=state), tempfile.TemporaryDirectory() as tmp:
                work, out = Path(tmp) / "work", Path(tmp) / "o"
                work.mkdir()
                for path in (self.work / "qualify").iterdir():
                    if path.is_file():
                        shutil.copy(path, work)
                shutil.copytree(self.work / "qualify/out" / hold, work / "out" / hold)
                if state == "failed":
                    shutil.copytree(self.work / "qualify/out" / rel, work / "out" / rel)
                    (work / "out" / rel / "stdout.bin").write_bytes(b"cut short\n")
                with contextlib.redirect_stdout(io.StringIO()):
                    qualify.report(work, out)
                units = json.loads((out / "summary.json").read_text())["units"]
                self.assertEqual(units["measured"], 1)
                self.assertEqual(rel in units["not_run"], state == "missing")
                self.assertEqual(list(units["failed"]), [rel] if state == "failed" else [])
                for name in ("long-runs.csv", "last-window-cycles.csv"):
                    kept, full = (list(csv.DictReader((d / name).read_text().splitlines())) for d in (out, RECORD))
                    self.assertEqual(kept, [row for row in full if row["unit"] == hold], name)
                    self.assertEqual({row["side"] for row in kept}, {"below", "above"})

    PAIR = "ff-wcs-typ-052-1.20-+025", "ff-wcs-typ-053-1.20-+025"

    def reported(self, edit=str, metadata=None, kind="hold"):
        """The second request's ff/wcs/typ holds (and releases), with one unit edited."""
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "o"
            work.mkdir()
            for path in (self.work / "qualify-retimed").iterdir():
                if path.is_file():
                    shutil.copy(path, work)
            for unit in {f"{k}-{point}" for k in ("hold", kind) for point in self.PAIR}:
                shutil.copytree(self.work / "qualify-retimed/out" / unit, work / "out" / unit)
            log = work / f"out/{kind}-{self.PAIR[1]}/stdout.bin"
            log.write_text(edit(log.read_text(errors="replace")))
            if metadata is not None:
                log.with_name("unit.json").write_text(json.dumps(metadata))
            with contextlib.redirect_stdout(io.StringIO()):
                qualify.report(work, out)
            rows = list(csv.DictReader((out / "bisections.csv").read_text().splitlines()))
            return json.loads((out / "summary.json").read_text()), {row["unit"] for row in rows}

    def test_a_release_is_counted_when_its_bisection_is_missing(self):
        point = self.PAIR[0]
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "o"
            shutil.copytree(self.work / "qualify-retimed", work)
            shutil.rmtree(work / "out" / f"hold-{point}")
            with contextlib.redirect_stdout(io.StringIO()):
                qualify.report(work, out)
            summary = json.loads((out / "summary.json").read_text())
        whole = json.loads((RECORD / "summary-retimed.json").read_text())
        self.assertEqual(summary["units"]["not_run"], [f"hold-{point}"])
        counts = [s["release"] for s in (summary, whole)]
        self.assertEqual([(c["run"], len(c["inconclusive"]), c["with_interval"]) for c in counts],
                         [(12, 7, 9), (12, 7, 10)])
        kept, full = summary["points"][point], whole["points"][point]
        self.assertEqual((kept["status"], kept["bisection_runs"]), ("no_bisection", 0))
        self.assertNotIn("raw_low_hz", kept)
        for key in ("hz", "settled", "node_drift_uv", "swing"):
            self.assertEqual(kept["release"][key], full["release"][key], key)
        for key in ("outside_raw_ppm", "outside_widened_ppm", "consistent"):
            self.assertIsNone(kept["release"][key], key)
        self.assertEqual([p["corner"] for p in summary["ordering"]], ["fs-bcs-bcs"])

    def test_a_conflicting_average_cannot_hide_an_unrun_grid(self):
        name = "ss-wcs-typ-046-1.20-+025"
        self.assertEqual(self.bank["corners"]["ss-wcs-typ"]["calibration"]["grid_codes"], [46, 47])
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "bank", Path(tmp) / "o"
            shutil.copytree(self.work / "bank", work)
            path = work / "cal/out" / name / "stdout.bin"
            original = path.read_bytes()
            # A 10 uV change in the vector alone takes this run past the
            # drift threshold while still reproducing the deck's decisions.
            vector = b"early = 1.403264000000000e-01"
            self.assertEqual(original.count(vector), 1)
            path.write_bytes(original.replace(vector, b"early = 1.403364000000000e-01"))
            with contextlib.redirect_stderr(io.StringIO()):
                bank.report(work, self.work / "qualify", out)
            summary = json.loads((out / "bank-summary.json").read_text())
        self.assertEqual(list(summary["calibration_units_without_a_row"]), [name])
        self.assertIn("printed early disagrees", summary["calibration_units_without_a_row"][name])
        corner = summary["corners"].pop("ss-wcs-typ")
        cal = corner["calibration"]
        self.assertEqual(cal["nearest_candidates"], [])
        self.assertEqual((cal["bounded"], cal["not_run"], cal["held_code"], cal["grid_codes"], corner["held"]),
                         (14, [46], None, [], []))
        for other, entry in summary["corners"].items():
            self.assertEqual(entry, self.bank["corners"][other], other)

    def test_a_transcript_of_another_core_cannot_choose_the_code(self):
        # The same point of the previous core: same title, deck copy and unit.json intact.
        name = "tt-typ-typ-083-1.20-+025"
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "bank", Path(tmp) / "o"
            shutil.copytree(self.work / "bank", work)
            with tarfile.open(HELD / "records/20270101-035000-supcomp/evidence.tar.xz") as archive:
                member, = [m for m in archive if m.name.endswith(f"priority/out/{name}/stdout.bin")]
                (work / "cal/out" / name / "stdout.bin").write_bytes(archive.extractfile(member).read())
            with contextlib.redirect_stderr(io.StringIO()):
                bank.report(work, self.work / "qualify", out)
            summary = json.loads((out / "bank-summary.json").read_text())
        reason = summary["calibration_units_without_a_row"].pop(name)
        self.assertIn("transcript of another circuit", reason)
        self.assertIn("xcore.xb.nbx", reason)
        self.assertEqual(summary["calibration_units_without_a_row"], {})
        corner = summary["corners"].pop("tt-typ-typ")
        self.assertEqual((corner["calibration"]["not_run"], corner["calibration"]["held_code"],
                          corner["calibration"]["grid_codes"], corner["held"]), ([83], None, [], []))
        for other, entry in summary["corners"].items():
            self.assertEqual(entry, self.bank["corners"][other], other)

    def bank_summary(self, work, out):
        with contextlib.redirect_stderr(io.StringIO()):
            bank.report(work, self.work / "qualify", out)
        return json.loads((out / "bank-summary.json").read_text())

    def test_a_complete_unit_of_another_core_cannot_choose_the_code(self):
        # Deck, deck copy, unit.json and streams of the previous core agree with each other.
        name = "tt-typ-typ-083-1.20-+025"
        for reported, reason in ((True, "not the one in the fleet report"), (False, "deck holds core")):
            with self.subTest(reported=reported), tempfile.TemporaryDirectory() as tmp:
                work, other = Path(tmp) / "bank", Path(tmp) / "other"
                shutil.copytree(self.work / "bank", work)
                extract(HELD / "records/20270101-035000-supcomp/evidence.tar.xz", other)
                source, = other.glob(f"**/priority/out/{name}")
                shutil.copy(source.parents[1] / f"{name}.spice", work / "cal")
                shutil.copytree(source, work / "cal/out" / name, dirs_exist_ok=True)
                if not reported:
                    (work / "cal/report.json").unlink()
                digest = h.collector.sha((work / "cal" / f"{name}.spice").read_bytes())
                # The unit passes every check that looks only at the unit.
                self.assertEqual(h.unit_row(work / "cal/out" / name, name, digest)["id"], name)
                summary = self.bank_summary(work, Path(tmp) / "o")
                failed = summary["calibration_units_without_a_row"]
                self.assertEqual(list(failed), [name])
                self.assertIn(reason, failed[name])
                corner = summary["corners"].pop("tt-typ-typ")
                cal = corner["calibration"]
                self.assertEqual((cal["bounded"], cal["not_run"], cal["held_code"], cal["grid_codes"], corner["held"]),
                                 (14, [83], None, [], []))
                for key, entry in summary["corners"].items():
                    self.assertEqual(entry, self.bank["corners"][key], key)

    def resized(self, work, unit, old, new, finish=str):
        """Edit a unit's submitted deck, its copy and its recorded hash alike."""
        text = (work / f"{unit}.spice").read_text()
        self.assertEqual(text.count(old), 1)
        data = finish(text.replace(old, new)).encode()
        for path in (work / f"{unit}.spice", work / "out" / unit / f"{unit}.spice"):
            path.write_bytes(data)
        metadata = json.loads((work / "out" / unit / "unit.json").read_text())
        metadata["result"]["deck_sha256"] = h.collector.sha(data)
        (work / "out" / unit / "unit.json").write_text(json.dumps(metadata))

    def test_a_deck_of_another_core_or_bank_fails_alone_in_the_qualification(self):
        # Only sizes differ, so the nodes in the transcripts cannot show it.
        size = "XXMd2p drv d1 vdd vdd sg13_lv_pmos w=", "16u", "12u"
        point = self.PAIR[1]
        cases = {f"hold-{point}": (size[0] + size[1], size[0] + size[2], "deck holds core"),
                 f"rel-{point}": (size[0] + size[1], size[0] + size[2], "deck holds core"),
                 f"hold-{self.PAIR[0]}": ("\nCpar vc 0 5e-14", "\nCpar vc 0 6e-14", "not the bench and bank")}
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(self.work / "qualify-retimed", work)
            for unit, (old, new, _) in cases.items():
                self.resized(work, unit, old, new)
            # The reports kept with this request name its hold units only.
            failed = qualify.collect(work)[2]["failed"]
            self.assertEqual(set(failed), set(cases))
            self.assertIn("deck holds core", failed[f"rel-{point}"])
            self.assertIn("fleet report", failed[f"hold-{point}"])
            (work / "report-hold.json").unlink()
            _, _, found = qualify.collect(work)
        self.assertEqual(set(found["failed"]), set(cases))
        for unit, (*_, reason) in cases.items():
            self.assertIn(reason, found["failed"][unit])
        self.assertEqual((len(found["releases"]), len(found["rows"]), found["not_run"]), (11, 10, []))

    def test_a_deck_with_a_coarser_step_fails_alone(self):
        fine, coarse = "0 0.1n", "0 0.75n"
        hold, release = f"hold-{self.PAIR[0]}", f"rel-{self.PAIR[1]}"
        grid = "fs-bcs-bcs-155-1.08--015"
        with tempfile.TemporaryDirectory() as tmp:
            work, grids = Path(tmp) / "work", Path(tmp) / "bank"
            shutil.copytree(self.work / "qualify-retimed", work)
            shutil.copytree(self.work / "bank", grids)
            # No report: the hashes agree with each other, as for a reused unit.
            for path in (work / "report-hold.json", grids / "known/report.json"):
                path.unlink()
            # Any one transient counts: the bisection's own, or a long run's.
            self.resized(work, hold, "tran 0.1n 9.5u " + fine, "tran 0.1n 9.5u " + coarse)
            self.resized(work, release, "tran 0.1n 240u " + fine, "tran 0.1n 240u " + coarse)
            self.resized(grids / "known", grid, "tran 0.1n 7u " + fine, "tran 0.1n 7u " + coarse)
            _, _, found = qualify.collect(work)
            summary = self.bank_summary(grids, Path(tmp) / "o")
        self.assertEqual(set(found["failed"]), {hold, release})
        self.assertEqual((len(found["releases"]), len(found["rows"])), (11, 11))
        self.assertEqual(list(summary["known_units_without_a_row"]), [grid])
        for reason in (*found["failed"].values(), summary["known_units_without_a_row"][grid]):
            self.assertIn("largest step of 0.1n", reason)

    def supplied(self, work, unit, old, new, listed):
        """Edit a unit's control block, and have its transcript and report match the deck that results."""
        self.resized(work, unit, old, new, finish=h.signed)
        deck = (work / f"{unit}.spice").read_text()
        log = work / "out" / unit / "stdout.bin"
        text = re.sub(r"^Circuit: .*$", "Circuit: " + deck.partition("\n")[0].lower(),
                      log.read_text(errors="replace"), flags=re.MULTILINE)
        log.write_text(re.sub(r"^(vdd +)\S+$", rf"\g<1>{listed}", text, flags=re.MULTILINE))
        for path in work.glob("report*.json"):
            found = json.loads(path.read_text())
            for row in found["units"]:
                if row["id"] == unit:
                    row["deck_sha256"] = h.collector.sha(deck.encode())
            path.write_text(json.dumps(found))

    def test_a_supply_changed_after_reset_cannot_hide_a_stretch_miss(self):
        # This point is the only one outside 1.2 % at code 156. At 1.32 V it is inside.
        bad = "fs-bcs-bcs-156-1.08-+125"
        whole = self.bank["corners"]["fs-bcs-bcs"]["held"][1]
        self.assertEqual(whole["0.012"]["outside"], [bad])
        alter = "\n  reset\n", "\n  reset\n  alter vdd dc = 1.32\n"
        # The deck alone is enough, whatever supply the operating points list.
        for listed in ("1.32", "1.08"):
            with self.subTest(listed=listed):
                summary = self.check_missing_grid_point(bad, lambda work: self.supplied(work, bad, *alter, listed))
                self.assertIn("control block is not one generated for 1.08 V", summary["units"]["failed"][bad])
        # A transcript of another supply under an unchanged deck, or of another temperature.
        log = (self.work / "qualify/out" / bad / "stdout.bin").read_text(errors="replace")
        for old, new, reason in ((r"^(vdd +)1\.08$", r"\g<1>1.32", "ran at [1.32] V, not 1.08 V"),
                                 (r"^(Doing analysis at TEMP = )125\.0+", r"\g<1>25.0", "ran at [25.0] C, not 125 C")):
            with self.subTest(reason=reason):
                edited, count = re.subn(old, new, log, flags=re.MULTILINE)
                self.assertEqual(count, 2)  # one per bisection run
                summary = self.check_missing_grid_point(bad, edited.encode())
                self.assertIn(reason, summary["units"]["failed"][bad])

    def test_a_changed_long_run_fails_alone(self):
        hold, release = f"hold-{self.PAIR[0]}", f"rel-{self.PAIR[1]}"
        alter = "alter vdd dc = 1.32\n"
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(self.work / "qualify-retimed", work)
            second = "  tran 0.1n 80u 0 0.1n\n  echo LONG_RUN above"
            self.supplied(work, hold, second, alter + second, "1.2")
            only = "tran 0.1n 240u 0 0.1n\n"
            self.supplied(work, release, only, alter + only, "1.2")
            _, _, found = qualify.collect(work)
        self.assertEqual(set(found["failed"]), {hold, release})
        for reason in found["failed"].values():
            self.assertIn("control block is not one generated for 1.2 V", reason)
        self.assertEqual((len(found["releases"]), len(found["rows"])), (11, 11))

    def test_each_point_keeps_the_reading_time_of_its_own_deck(self):
        # One hold of the first request, which read at 3.5 us, beside the others at 6.
        point = self.PAIR[0]
        unit = f"hold-{point}"
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "o"
            shutil.copytree(self.work / "qualify-retimed", work)
            shutil.copy(self.work / "qualify" / f"{unit}.spice", work)
            shutil.copytree(self.work / "qualify/out" / unit, work / "out" / unit, dirs_exist_ok=True)
            shutil.copy(self.work / "qualify/report.json", work / "report-first.json")
            with contextlib.redirect_stdout(io.StringIO()):
                qualify.report(work, out)
            mixed = json.loads((out / "summary.json").read_text())
        retimed = json.loads((RECORD / "summary-retimed.json").read_text())
        self.assertEqual(mixed["units"], retimed["units"])
        self.assertIsNone(mixed["bisection_reads_from_us"])
        self.assertEqual(mixed["points"].pop(point), self.summary["points"][point])
        self.assertEqual(self.summary["points"][point]["bisection_reads_from_us"], 3.5)
        del retimed["points"][point]
        self.assertEqual(mixed["points"], retimed["points"])

    def test_two_units_of_one_point_that_disagree_lose_only_that_point(self):
        # The bank takes this point from the first request, whose plain unit read at 3.5 us.
        point = "fs-bcs-bcs-155-1.08-+025"
        unit, other = f"hold-{point}", "hold-fs-bcs-bcs-156-1.20-+025"
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "o"
            shutil.copytree(self.work / "qualify", work)
            shutil.copy(self.work / "qualify-retimed" / f"{unit}.spice", work)
            shutil.copytree(self.work / "qualify-retimed/out" / unit, work / "out" / unit, dirs_exist_ok=True)
            shutil.copy(self.work / "qualify-retimed/report-hold.json", work)
            shutil.rmtree(work / "out" / other)
            with contextlib.redirect_stderr(io.StringIO()):
                bank.report(self.work / "bank", work, out)
            summary = json.loads((out / "bank-summary.json").read_text())
        self.assertEqual(summary["known_units_without_a_row"],
                         {other: "not_run", point: "two units of this point disagree"})
        held = summary["corners"].pop("fs-bcs-bcs")["held"]
        self.assertEqual([(g["bounded"], g["not_run"]) for g in held],
                         [(23, [point]), (23, [other.removeprefix("hold-")])])
        for name, entry in summary["corners"].items():
            self.assertEqual(entry, self.bank["corners"][name], name)

    def test_an_unreadable_submitted_deck_fails_alone(self):
        unit, grid = f"hold-{self.PAIR[0]}", "fs-bcs-bcs-155-1.08--015"
        with tempfile.TemporaryDirectory() as tmp:
            work, grids, out = (Path(tmp) / name for name in ("work", "bank", "o"))
            shutil.copytree(self.work / "qualify-retimed", work)
            shutil.copytree(self.work / "bank", grids)
            (work / f"{unit}.spice").unlink()
            (grids / f"known/{grid}.spice").unlink()
            with contextlib.redirect_stdout(io.StringIO()):
                qualify.report(work, out)
            summary = json.loads((out / "summary.json").read_text())
            banked = self.bank_summary(grids, out)
        self.assertEqual(list(summary["units"]["failed"]), [unit])
        self.assertIn(f"'./{unit}.spice'", summary["units"]["failed"][unit])
        self.assertEqual((summary["units"]["measured"], summary["release"]["run"], summary["hold"]["run"]), (23, 12, 9))
        self.assertEqual(list(banked["known_units_without_a_row"]), [grid])
        self.assertEqual(banked["corners"]["fs-bcs-bcs"]["held"][0]["not_run"], [grid])
        self.assertEqual(banked["corners"]["tt-typ-typ"], self.bank["corners"]["tt-typ-typ"])

    def test_a_unit_no_report_names_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "bank"
            shutil.copytree(self.work / "bank", work)
            path = work / "cal/report.json"
            whole = json.loads(path.read_text())
            # As the failed first submission left it: units without a deck hash.
            units = [u if i % 2 else dict(u, status="error", deck_sha256=None) for i, u in enumerate(whole["units"])]
            path.write_text(json.dumps(dict(whole, units=units[:30])))
            summary = self.bank_summary(work, Path(tmp) / "o")
        self.assertEqual(summary, self.bank)

    def test_the_bank_report_pins_the_core_the_record_names(self):
        self.assertIn(f"`design/rcosc_core.spice`, sha256 `{bank.CORE_SHA256}`", (RECORD / "record.md").read_text())

    def test_malformed_unit_metadata_fails_only_that_unit(self):
        good, bad = (f"hold-{point}" for point in self.PAIR)
        for metadata in ([], {"result": None}, {"result": []}):
            with self.subTest(metadata=metadata):
                summary, rows = self.reported(metadata=metadata)
                self.assertEqual(list(summary["units"]["failed"]), [bad])
                self.assertEqual((summary["units"]["measured"], rows), (1, {good}))
                self.assertIn("hold", summary["points"][self.PAIR[0]])

    def stamped(self, unit, **stamp):
        metadata = json.loads((unit / "unit.json").read_text())
        return dict(metadata, worker_pdk=dict(metadata["worker_pdk"], **stamp))

    def test_a_unit_of_another_pdk_fails_alone(self):
        good, bad = (f"hold-{point}" for point in self.PAIR)
        unit = self.work / "qualify-retimed/out" / bad
        unstamped = {k: v for k, v in self.stamped(unit).items() if k != "worker_pdk"}
        for metadata, reason in ((self.stamped(unit, stamp_sha256="0" * 64), "worker PDK stamp_sha256"),
                                 (self.stamped(unit, variant="other"), "worker PDK variant"),
                                 (unstamped, "no worker PDK stamp")):
            with self.subTest(reason=reason):
                summary, rows = self.reported(metadata=metadata)
                self.assertEqual(list(summary["units"]["failed"]), [bad])
                self.assertIn(reason, summary["units"]["failed"][bad])
                self.assertEqual((rows, summary["ordering"]), ({good}, []))

    def test_a_grid_point_of_another_pdk_is_not_counted(self):
        bad = "fs-bcs-bcs-155-1.08--015"
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "bank", Path(tmp) / "o"
            shutil.copytree(self.work / "bank", work)
            unit = work / "known/out" / bad
            (unit / "unit.json").write_text(json.dumps(self.stamped(unit, stamp_sha256="0" * 64)))
            with contextlib.redirect_stderr(io.StringIO()):
                bank.report(work, self.work / "qualify", out)
            summary = json.loads((out / "bank-summary.json").read_text())
            self.assertEqual(list(summary["known_units_without_a_row"]), [bad])
            self.assertIn("worker PDK", summary["known_units_without_a_row"][bad])
            partial, whole = summary["corners"]["fs-bcs-bcs"]["held"]
            self.assertEqual((partial["code"], partial["bounded"], partial["not_run"]), (155, 23, [bad]))
            self.assertFalse(partial["0.025"]["all_24_inside"])
            self.assertEqual(whole, self.bank["corners"]["fs-bcs-bcs"]["held"][1])

    def test_a_release_whose_end_windows_coincide_orders_no_codes(self):
        whole, _ = self.reported(kind="rel")
        self.assertEqual(whole["units"]["failed"], {})
        self.assertIsNone(whole["points"][self.PAIR[1]]["release"]["settled"])
        last = len(qualify.window_starts(240)) - 1
        def collapse(text):
            for k in range(last - qualify.TAIL_WINDOWS + 1, last):
                for kind in "abcn":
                    line = re.search(rf"^q{kind}{last}(\s*=.*)$", text, re.MULTILINE)[1]
                    text = re.sub(rf"^q{kind}{k}\s*=.*$", f"q{kind}{k}{line}", text, flags=re.MULTILINE)
            return text
        summary, _ = self.reported(collapse, kind="rel")
        self.assertEqual(list(summary["units"]["failed"]), [f"rel-{self.PAIR[1]}"])
        self.assertIn("was not taken at 229.5 us", summary["units"]["failed"][f"rel-{self.PAIR[1]}"])
        self.assertNotIn("release", summary["points"][self.PAIR[1]])
        self.assertIsNone(summary["ordering"][0]["release"])
        self.assertEqual(summary["points"][self.PAIR[1]]["hold"], whole["points"][self.PAIR[1]]["hold"])

    def test_a_release_from_another_code_fails_alone(self):
        source = self.work / "qualify-retimed/out" / f"rel-{self.PAIR[0]}" / "stdout.bin"
        summary, rows = self.reported(lambda _: source.read_text(errors="replace"), kind="rel")
        bad = f"rel-{self.PAIR[1]}"
        self.assertEqual(list(summary["units"]["failed"]), [bad])
        self.assertIn("circuit title", summary["units"]["failed"][bad])
        self.assertEqual(summary["units"]["measured"], 3)
        self.assertEqual(rows, {f"hold-{point}" for point in self.PAIR})
        self.assertIn("release", summary["points"][self.PAIR[0]])
        self.assertNotIn("release", summary["points"][self.PAIR[1]])

    def test_a_returned_short_release_does_not_lose_the_other_units(self):
        # A request generated before the duration check. Its release measured
        # every window it was asked for, but none at the bisection's 6 us.
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "work", Path(tmp) / "o"
            shutil.copytree(self.work / "qualify-retimed", work)
            plan = json.loads((work / qualify.PLAN).read_text())
            point = next(p for p in plan["points"] if qualify.name_of(*p[:4]) == NAME)
            point[4] = 18
            (work / qualify.PLAN).write_text(json.dumps(plan))
            starts = [1, 3.5, 7.5, 9.5, 11.5, 13.5, 15.5]
            unit = "rel-" + NAME
            deck = (work / f"{unit}.spice").read_text().split("tran 0.1n 30u")[0]
            deck += ("tran 0.1n 18u 0 0.1n\necho LONG_RUN release 0\n"
                     + qualify.window_cards(starts, POINT[2]) + "echo LONG_DONE\n" + qualify.END)
            deck = h.signed(deck)
            log = (started(deck, POINT[2], POINT[3])
                   + long_log("release", 0, starts, [16e6] * 7, [0.13] * 7) + "LONG_DONE\n")
            install(work, unit, log, deck=deck.encode())
            with contextlib.redirect_stdout(io.StringIO()):
                qualify.report(work, out)
            summary = json.loads((out / "summary.json").read_text())
            self.assertEqual(summary["units"]["measured"], 23)
            self.assertEqual(list(summary["units"]["failed"]), [unit])
            self.assertIn("6 us", summary["units"]["failed"][unit])
            self.assertEqual(summary["points"][NAME]["status"], "starts_met")
            self.assertNotIn("release", summary["points"][NAME])
            self.assertNotIn(unit, (out / "long-runs.csv").read_text())
            self.assertEqual(summary["hold"]["run"], 10)

    def test_a_hold_with_wrong_bisection_starts_cannot_order_codes(self):
        good, bad = (f"hold-{point}" for point in self.PAIR)
        summary, rows = self.reported(lambda text: text.replace("STEADY_RUN 2 -0.5 ", "STEADY_RUN 2 -0.6 "))
        self.assertEqual((summary["units"]["measured"], rows), (1, {good}))
        self.assertIn("start voltages", summary["units"]["failed"][bad])
        self.assertEqual(list(summary["deck_agreement"]["disagreeing"]), [bad])
        self.assertEqual(list(summary["points"]), [self.PAIR[0]])
        self.assertEqual(summary["ordering"], [])

    def check_missing_grid_point(self, bad, replacement):
        """Fail just the edited qualification unit and withdraw it from code 156's grid.

        `replacement` is the unit's new transcript, or a function that edits the request.
        """
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "qualify", Path(tmp) / "o"
            shutil.copytree(self.work / "qualify", work)
            if callable(replacement):
                replacement(work)
            else:
                (work / "out" / bad / "stdout.bin").write_bytes(replacement)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                qualify.report(work, out)
                bank.report(self.work / "bank", work, out)
            summary = json.loads((out / "summary.json").read_text())
            self.assertEqual(summary["units"]["measured"], 35)
            self.assertEqual(list(summary["units"]["failed"]), [bad])
            self.assertNotIn(bad, summary["points"])
            self.assertNotIn(bad, (out / "bisections.csv").read_text())
            corners = json.loads((out / "bank-summary.json").read_text())["corners"]
            good, partial = corners["fs-bcs-bcs"]["held"]
            self.assertEqual(good, self.bank["corners"]["fs-bcs-bcs"]["held"][0])
            self.assertEqual((partial["code"], partial["bounded"], partial["not_run"]), (156, 23, [bad]))
            self.assertFalse(partial["0.025"]["all_24_inside"])
            self.assertFalse(partial["0.012"]["all_24_inside"])
            return summary

    def test_a_truncated_bisection_is_missing_from_the_bank_grid(self):
        bad = "fs-bcs-bcs-156-1.08--040"
        log = self.work / "qualify/out" / bad / "stdout.bin"
        start, _ = log.read_bytes().split(b"STEADY_RUN 9 -0.309375 56")
        summary = self.check_missing_grid_point(bad, start + b"STEADY_DONE\n")
        reason = summary["units"]["failed"][bad]
        self.assertIn("continue at -0.309375 V", reason)
        self.assertEqual(summary["deck_agreement"]["disagreeing"], {bad: [reason]})

    def test_a_copied_transcript_cannot_hide_a_stretch_miss(self):
        bad = "fs-bcs-bcs-156-1.08-+125"
        source = self.work / "qualify/out/fs-bcs-bcs-156-1.08-+025/stdout.bin"
        summary = self.check_missing_grid_point(bad, source.read_bytes())
        self.assertIn("circuit title", summary["units"]["failed"][bad])

    def test_a_start_that_is_no_number_is_not_counted(self):
        bad = "fs-bcs-bcs-155-1.08--015"
        with tempfile.TemporaryDirectory() as tmp:
            work, out = Path(tmp) / "bank", Path(tmp) / "o"
            shutil.copytree(self.work / "bank", work)
            log = work / "known/out" / bad / "stdout.bin"
            edited = log.read_bytes().replace(b"STEADY_RUN 2 -0.5 56", b"STEADY_RUN 2 nan 56")
            self.assertNotEqual(edited, log.read_bytes())
            log.write_bytes(edited)
            with contextlib.redirect_stderr(io.StringIO()):
                bank.report(work, self.work / "qualify", out)
            summary = json.loads((out / "bank-summary.json").read_text())
            self.assertEqual(list(summary["known_units_without_a_row"]), [bad])
            self.assertIn("no finite start", summary["known_units_without_a_row"][bad])
            partial, whole = summary["corners"]["fs-bcs-bcs"]["held"]
            self.assertEqual((partial["bounded"], partial["not_run"]), (23, [bad]))
            self.assertFalse(partial["0.025"]["all_24_inside"])
            self.assertEqual(whole, self.bank["corners"]["fs-bcs-bcs"]["held"][1])

    def test_an_archived_run_without_full_swing_names_no_code(self):
        weaken = lambda text: re.sub(r"^qhi19( +)=  \S+", r"qhi19\1=  0.9", text, flags=re.MULTILINE)
        # This pair already has gaps in its minima. Check the high threshold
        # separately on a release and a hold whose original swing is verified.
        for unit, length in (("rel-fs-bcs-bcs-155-1.08-+125", 30), ("hold-fs-bcs-bcs-156-1.20-+025", 80)):
            log = (self.work / "qualify-retimed/out" / unit / "stdout.bin").read_text(errors="replace")
            vdd = h.parse_id(unit.split("-", 1)[1])[2]
            starts = qualify.window_starts(length)
            runs = qualify.long_runs(log, starts)
            self.assertTrue(runs and all(qualify.swings(r, vdd) for r in runs))
            weak = qualify.long_runs(weaken(log), starts)
            self.assertTrue(all(not qualify.swings(r, vdd) for r in weak))
        for kind in ("rel", "hold"):
            with self.subTest(kind=kind):
                summary, _ = self.reported(weaken, kind=kind)
                self.assertEqual(summary["units"]["failed"], {})
                part = {"rel": "release", "hold": "hold"}[kind]
                self.assertIs(summary["points"][self.PAIR[1]][part]["swing"], False)
                entry, = [p for p in summary["ordering"] if p["corner"] == "ff-wcs-typ"]
                self.assertIsNone(entry[part])
                self.assertEqual(entry["estimate_raw"]["nearest"], [53])

    def test_the_bank_checks_its_own_units_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "known"
            shutil.copytree(self.work / "bank/known", work)
            bad, malformed = "fs-bcs-bcs-155-1.08--015", "fs-bcs-bcs-155-1.08-+000"
            log = work / "out" / bad / "stdout.bin"
            log.write_bytes(log.read_bytes().replace(b"STEADY_RUN 2 -0.5 ", b"STEADY_RUN 2 -0.6 "))
            (work / "out" / malformed / "unit.json").write_text('{"result":null}')
            rows, missing = bank.collected(work)
            self.assertEqual(set(missing), {bad, malformed})
            self.assertIn("start voltages", missing[bad])
            self.assertEqual(len(rows), 32)

    def test_a_hold_that_is_not_its_bisections_fails_alone(self):
        good, bad = (f"hold-{point}" for point in self.PAIR)
        summary, rows = self.reported(str)
        pair, = [p for p in summary["ordering"] if p["corner"] == "ff-wcs-typ"]
        self.assertEqual((summary["units"]["failed"], rows), ({}, {good, bad}))
        self.assertTrue(all(summary["points"][name]["hold"]["consistent"] for name in self.PAIR))
        self.assertIsNone(pair["hold"])

        def final_crossing(text):
            last = re.findall(r"^qr20 .*$", text, re.MULTILINE)[0]
            return text.replace(last, f"qr20  =  {float(last.split()[-1]) + 2e-6!r}")
        edits = {
            "starts at -0.9 V": lambda text: text.replace("LONG_RUN below -0.35", "LONG_RUN below -0.90"),
            "not those of its frequency": final_crossing,
            "expected held runs": lambda text: text[:text.index("LONG_RUN below")] + "LONG_DONE\n",
            # The 16-digit period of the first run; the seven-digit print stays.
            "expected one measured period": lambda text: re.sub(r"^period .* targ=.*\n", "", text, count=1,
                                                                flags=re.MULTILINE),
        }
        for reason, edit in edits.items():
            with self.subTest(reason=reason):
                summary, rows = self.reported(edit)
                self.assertEqual(list(summary["units"]["failed"]), [bad])
                self.assertIn(reason, summary["units"]["failed"][bad])
                # Nothing of the failed unit is kept and the other is complete.
                self.assertEqual((summary["units"]["measured"], rows, list(summary["points"])),
                                 (1, {good}, [self.PAIR[0]]))
                self.assertIn("hold", summary["points"][self.PAIR[0]])
                self.assertEqual(summary["deck_agreement"]["units_checked"], 1)
                self.assertEqual(summary["ordering"], [])

    def test_the_record_quotes_the_generated_tables(self):
        tables = load_held_script(RECORD / "tables.py")
        text = (RECORD / "record.md").read_text()
        self.assertEqual(tables.fill(text), text)
        quoted = [(name, int(index)) for _, name, index, _ in tables.MARK.findall(text)]
        self.assertEqual(len(quoted), len(set(quoted)))
        self.assertEqual({name for name, _ in quoted}, {"first", "retimed", "bank"})
        self.assertNotIn("@@", text)

    def test_the_plan_in_the_archive_is_the_records(self):
        self.assertEqual((self.work / "qualify" / qualify.PLAN).read_bytes(),
                         (RECORD / qualify.PLAN).read_bytes())
        self.assertEqual((self.work / "qualify-retimed" / qualify.PLAN).read_bytes(),
                         (RECORD / "points-retimed.json").read_bytes())

    def test_the_second_request_ran_the_decks_this_revision_writes(self):
        plan = qualify.load_plan(RECORD / "points-retimed.json")
        made = dict(qualify.entries(h.BASE_CORE.read_text(), plan))
        self.assertEqual(len(made), 24)
        for name, text in made.items():
            # Only the digest in the title is newer than the request.
            self.assertEqual(h.signed(text), text)
            self.assertEqual((self.work / "qualify-retimed" / f"{name}.spice").read_text(), h.unsigned(text), name)
        # A release deck holds no bisection, so the first request's are the same files.
        # Their units were copied, and the first request's report names them.
        reported = h.reported_decks(self.work / "qualify")
        for name in (n for n in made if n.startswith("rel-")):
            digest = h.collector.sha((self.work / "qualify-retimed" / f"{name}.spice").read_bytes())
            self.assertEqual(reported[name], {digest}, name)
            self.assertEqual((self.work / "qualify" / f"{name}.spice").read_text(), h.unsigned(made[name]), name)

    def test_every_deck_holds_the_committed_core_and_bank_revision(self):
        core = h.BASE_CORE.read_text()
        named = set(re.findall(r"sha256 `([0-9a-f]{64})`", (RECORD / "record.md").read_text()))
        self.assertIn(hashlib.sha256(core.encode()).hexdigest(), named)
        self.assertIn(hashlib.sha256((h.core.HERE / h.core.BANK).read_bytes()).hexdigest(), named)
        decks = [d for d in self.work.glob("*/**/*.spice") if "probe" not in d.parts]
        self.assertGreater(len(decks), 100)
        for deck in decks:
            self.assertIn(core, deck.read_text(), deck.name)

    def test_hold_units_ran_the_plain_bisection_deck(self):
        with (RECORD / "bisections.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        plain = {r["id"]: r for r in rows if r["unit"] == r["id"]}
        both = [r for r in rows if r["unit"].startswith("hold-") and r["id"] in plain]
        self.assertGreaterEqual(len(both), 3)
        for row in both:
            self.assertEqual(row["bisection_deck_sha256"], plain[row["id"]]["deck_sha256"], row["id"])
            for field in ("status", "f_low", "f_high", "node_low", "node_high"):
                self.assertEqual(row[field], plain[row["id"]][field], row["id"])
        self.assertEqual([r["identical_runs"] for r in self.summary["repeated_bisections"]],
                         [True] * len(both))

    def test_probe_transcripts_are_the_hot_point_cases(self):
        probe = self.work / "probe"
        cases = {"legacy-ff-wcs-typ-052-1.32-+125": ("starts_met", 2, True),
                 "legacy-ff-wcs-bcs-052-1.32-+125": ("unbracketed", 1, True),
                 "ff-wcs-bcs-052-1.32-+125": ("starts_met", 2, False)}
        for name, (status, count, legacy) in cases.items():
            with self.subTest(name=name):
                log, deck = ((probe / f"{name}.{kind}").read_text(errors="replace") for kind in ("log", "spice"))
                runs = h.steady.read_runs(log, h.steady.window_starts(deck))
                self.assertEqual((h.steady.bound(runs, 1.32)["status"], len(runs)), (status, count))
                self.assertEqual(h.steady.LEGACY_STOP in deck, legacy)
                self.assertEqual(qualify.deck_agreement(log, deck), [])
        # The same netlist and point, old stop rule and new: only that statement differs.
        old, new = ((probe / f"{name}ff-wcs-bcs-052-1.32-+125.spice").read_text().splitlines()
                    for name in ("legacy-", ""))
        changed = [(a, b) for a, b in zip(old, new) if a != b]
        self.assertEqual(len(old), len(new))
        self.assertEqual([a.strip() for a, _ in changed], [h.steady.LEGACY_STOP])
        inverted = h.steady.read_runs((probe / "legacy-ff-wcs-typ-052-1.32-+125.log").read_text(errors="replace"))
        self.assertGreater(inverted[0]["late"], inverted[1]["late"])


if __name__ == "__main__":
    unittest.main()
