"""The #49 span campaign: what a configuration changes in a deck, and the
measured-neighbour rule behind each selected code."""

import sys
import unittest
from unittest import mock

from sim.tests.test_trim_bank import load_script

# Another bench also has a script named analyze.py, and these import by name.
loaded = {}
for script in ("analyze", "make_requests", "core_campaign", "collect_core", "span_campaign",
               "span_grade"):
    with mock.patch.dict(sys.modules, loaded):
        loaded[script] = load_script(script)
span, span_grade = loaded["span_campaign"], loaded["span_grade"]


def deck(config, **kwargs):
    return span.deck(config, span.core.TYP, 40, "5u", **kwargs).splitlines()


class Deck(unittest.TestCase):
    def test_unit_size_touches_only_the_trim_units(self):
        for expanded, units in ((False, 2), (True, 511)):
            lines = deck(span.Config(unit=1.6), expanded=expanded)
            sized = [l for l in lines if "w=1.60u l=1.60u" in l]
            self.assertEqual(len(sized), units)
            self.assertTrue(all(l.startswith("X") and " cap_cmim " in l for l in sized))
            # The divider's decoupling capacitors keep their own size.
            self.assertEqual(sum("cap_cmim w=40u l=40u" in l for l in lines), 2)

    def test_series_resistance_separates_every_load_from_the_core_pin(self):
        lines = deck(span.Config(series=33.8))
        self.assertIn("Rser vc vcb 33.8", lines)
        loads = [l for l in lines if l.startswith(("Vson ", "Vsoff ", "Fon ", "Foff ", "Cpar "))]
        self.assertEqual(len(loads), 5)
        self.assertTrue(all(l.split()[1] == "vcb" for l in loads))


class Selection(unittest.TestCase):
    def test_nearest_code_with_lower_tie(self):
        self.assertEqual(span_grade.selection({4: 16.03e6, 5: 16.01e6, 6: 15.99e6, 7: 15.97e6}), 5)

    def test_unmeasured_neighbour_is_rejected(self):
        with self.assertRaises(ValueError):
            span_grade.selection({5: 16.01e6, 6: 15.98e6})

    def test_end_code_is_selected_but_fails_c4(self):
        row = span_grade.grade_corner({0: 15.99e6, 255: 9e6}, {1: 15.96e6})
        self.assertEqual(row["code"], 0)
        self.assertFalse(row["c4"])


if __name__ == "__main__":
    unittest.main()
