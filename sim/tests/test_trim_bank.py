"""The #5 trim bank: unit count, switches and the code-to-lines mapping."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NETLIST = ROOT / "design/netlist/rcosc_trim.spice"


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
        lines = NETLIST.read_text().splitlines()
        units = [l for l in lines if " cap_cmim " in l]
        switches = [l for l in lines if " sg13_lv_nmos " in l]
        self.assertEqual(len(units), 511)
        self.assertEqual(len(switches), 46)
        self.assertTrue(all(f"w={gen.UNIT} l={gen.UNIT}" in l for l in units))
        for k in range(gen.NCOARSE):
            self.assertEqual(sum(f" vc nc{k} " in l for l in units), gen.BLOCK)
            self.assertIn(f"XMNC{k} nc{k} tc{k} vss vss sg13_lv_nmos", NETLIST.read_text())
        for j in range(gen.NFINE):
            self.assertEqual(sum(f" vc nf{j} " in l for l in units), 1)
            self.assertIn(f"MNF{j} nf{j} tf{j} vss vss sg13_lv_nmos", NETLIST.read_text())

    def test_unit_is_a_legal_mim(self):
        gen = load_design()
        side = float(gen.UNIT.rstrip("u"))
        self.assertGreaterEqual(side, 1.14)        # MIM minimum width
        self.assertGreaterEqual(side * side, 1.3)  # MIM minimum area, um2


if __name__ == "__main__":
    unittest.main()
