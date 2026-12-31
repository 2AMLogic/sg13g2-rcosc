"""Check the public target table against the specification it mirrors."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.test_pdk_wiring import NO_NGSPICE, NO_PDK, PDK


ROOT = Path(__file__).resolve().parents[2]


def target_rows(path, heading):
    text = path.read_text(encoding="utf-8")
    section = text.split(heading, 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in section.splitlines():
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if cells[0].isdecimal():
                rows.append(cells[:5])  # number, parameter, target, stretch, status
    return rows


class TargetSpec(unittest.TestCase):
    def test_readme_mirrors_every_target_row(self):
        spec = target_rows(ROOT / "spec/target-spec.md", "## Rows")
        readme = target_rows(ROOT / "README.md", "## Target specification")
        self.assertTrue(spec, "The specification must contain numbered targets")
        self.assertEqual(readme, spec)

    def test_initial_ratification_covers_only_the_calibration_reference(self):
        spec = target_rows(ROOT / "spec/target-spec.md", "## Rows")
        self.assertEqual(
            {number for number, _, _, _, status in spec if status == "RATIFIED"},
            {"2"},
        )
        pending_extraction = {
            number: status for number, _, _, _, status in spec if number in ("1", "4")
        }
        self.assertEqual(pending_extraction, {"1": "PROPOSED", "4": "PROPOSED"})

    def test_startup_and_duty_require_the_full_held_code_grid(self):
        spec = (ROOT / "spec/target-spec.md").read_text()
        startup = spec.split("**C6 —", 1)[1].split("**C7 —", 1)[0]
        duty = spec.split("**C7 —", 1)[1].split("**C8 —", 1)[0]
        for rule in (startup, duty):
            self.assertIn("full C5 grid of 1,080 held-code points", rule)
            self.assertIn("missing point", rule)
        self.assertIn("incomplete segment", startup)
        self.assertIn("at least one complete cycle", duty)
        self.assertIn("truncated window", duty)

    @unittest.skipIf(PDK is None, NO_PDK)
    @unittest.skipIf(NO_NGSPICE, NO_NGSPICE)
    def test_record_0001_mirror_branch_headroom(self):
        record = (ROOT / "spec/decision-records/0001-initial-target-spec.md").read_text()
        probe = record.split("### Comparator headroom", 1)[1]
        deck = probe.split("```spice\n", 1)[1].split("```", 1)[0]
        deck = deck.replace("$P", str(PDK.model_lib.parent.parent))
        fixed = deck.replace("mos_ss", "mos_tt").replace(
            "XMP d d vdd vdd sg13_lv_pmos w=10u l=0.5u", "Vdrain d 0 0.589094")
        pmos_cards = probe.split("```spice\n", 2)[2].split("```", 1)[0]
        pmos = deck[:deck.index("XMP ")] + pmos_cards + deck[deck.index(".control"):]
        pmos = pmos.replace("n.xmn.nsg13_lv_nmos", "n.xmp.nsg13_lv_pmos")
        pmos = pmos.replace("dc Vcm 0.4 0.97", "dc Vcm 0 0.49")
        pmos = pmos.replace("v(d)-v(s)", "v(s)-v(d)").replace(
            "let vdss = @n.xmp.nsg13_lv_pmos[vdss]", "let vdss = abs(@n.xmp.nsg13_lv_pmos[vdss])")
        for branch, circuit, lower, upper in (
            ("slow NMOS", deck, 487, 935),
            ("fixed drain", fixed, 438, 884),
            ("slow PMOS", pmos, 0, 472),
        ):
            with self.subTest(branch=branch), tempfile.TemporaryDirectory() as td:
                subprocess.run(["ngspice", "-b"], input=circuit, cwd=td, capture_output=True,
                               text=True, check=True, timeout=60)
                rows = (Path(td) / "headroom.dat").read_text().splitlines()
                passing = []
                for row in rows:
                    gate, source, _, vds, vdss, margin = map(float, row.split())
                    self.assertAlmostEqual(margin, vds - vdss, places=7)
                    tail = 1.08 - source if branch == "slow PMOS" else source
                    if tail >= 0.1 and margin >= 0:
                        passing.append(round(gate * 1000))
                self.assertEqual(passing, list(range(lower, upper + 1)))

    def test_initial_performance_targets_keep_the_draft_limits(self):
        spec = target_rows(ROOT / "spec/target-spec.md", "## Rows")
        targets = {
            number: (target, stretch, status)
            for number, _, target, stretch, status in spec
            if number in ("5", "6", "7", "8")
        }
        self.assertEqual(
            targets,
            {
                "5": ("± 2.5 % over supply and temperature", "± 1.2 %", "PROPOSED"),
                "6": ("≤ 2.0 µs", "≤ 0.8 µs", "PROPOSED"),
                "7": ("48 % to 52 %, 20 fF load", "49 % to 51 %", "PROPOSED"),
                "8": ("≤ 0.1 % of the period", "≤ 0.04 %", "PROPOSED"),
            },
        )
