"""Check the public target table against the specification it mirrors."""

import unittest
from pathlib import Path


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
