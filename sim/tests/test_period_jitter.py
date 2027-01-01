"""Unit checks for the period-jitter analysis (issue #9): no simulator needed."""

import cmath
import importlib.util
import math
import sys
import unittest
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "period-jitter"
sys.path.insert(0, str(STUDY))

import jitter as J  # noqa: E402

# other studies have an analyze.py too, so load this one by path
_SPEC = importlib.util.spec_from_file_location("period_jitter_analyze",
                                               STUDY / "analyze.py")
A = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(A)


class Netlist(unittest.TestCase):
    def test_flattening_reaches_the_subcircuits(self):
        devices = {d["name"]: d for d in J.noisy_devices()}
        self.assertEqual(len(devices), 60)
        self.assertEqual(devices["xosc.xxrt"]["nodes"][:2], ["xosc.drv", "cap"])
        self.assertIn("xosc.xch.tn", J.injection_nodes())
        self.assertNotIn("vdd", J.injection_nodes())
        self.assertFalse(any(d["model"] == "cap_cmim" for d in devices.values()))

    def test_device_response_is_b_minus_a(self):
        dev = {"model": "rppd", "nodes": ["cap", "0", "0"]}
        h = A.device_h({"cap": [[2.0]] * 4}, dev, 1)
        self.assertEqual(h, [[-2.0]] * 4)


class InjectionUnits(unittest.TestCase):
    """The ids and slices are fixed: existing work directories use them."""

    def test_regular_case_is_one_unit_per_node(self):
        phases = list(range(120))
        self.assertEqual(list(J.injection_units("tt_27_1p20", 3, phases)),
                         [("inj__tt_27_1p20__03__0", phases)])

    def test_refined_case_is_four_units_in_phase_order(self):
        phases = list(range(240))
        self.assertEqual(
            list(J.injection_units("fine", 11, phases)),
            [(f"inj__fine__11__{c}", phases[60 * c:60 * (c + 1)])
             for c in range(4)])


class Spectrum(unittest.TestCase):
    def test_fit_recovers_white_flicker_and_f2(self):
        w, k, c = 1e-23, 8e-17, 2e-41
        asd = [math.sqrt(w + k / 10.0 ** i + c * 100.0 ** i)
               for i in range(10)]
        got = A.fit_spectrum(asd)
        self.assertAlmostEqual(got[0] / w, 1, places=3)
        self.assertAlmostEqual(got[1] / k, 1, places=3)
        self.assertAlmostEqual(got[2], 1, places=3)
        self.assertLess(got[3], 1e-3)


class Integrals(unittest.TestCase):
    def test_flicker_integral_of_a_boxcar(self):
        """h = 1 over [0, T]: |H(f)|^2 = (sin(pi f T)/(pi f))^2, and the
        1/f integral is T^2 (3/2 - gamma - ln(2 pi fmin T))."""
        T, n = 60e-9, 600
        phases = [((i + 0.5) * T / n, T / n) for i in range(n)]
        fs = A.freq_grid()
        table = [[cmath.exp(-2j * math.pi * f * p) for p, _ in phases]
                 for f in fs]
        got, _ = A.flicker_integral([[w for _, w in phases]], 1.0, fs, table)
        exact = T * T * (1.5 - 0.5772156649 - math.log(2 * math.pi * A.FMIN * T))
        self.assertAlmostEqual(got / exact, 1, delta=0.01)

    def test_phase_grid_covers_one_period(self):
        wave = {"time": [0.0, 0.5, 1.0], "a": [0.0, 1.0, 0.0]}
        grid = J.phase_grid(wave, 0.0, 1.0, 20, 1.0)
        self.assertEqual(len(grid), 20)
        self.assertAlmostEqual(sum(w for _, w in grid), 1.0)


if __name__ == "__main__":
    unittest.main()
