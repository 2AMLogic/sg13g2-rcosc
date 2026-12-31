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
