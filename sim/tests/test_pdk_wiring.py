"""SG13G2 wiring: pins, corner sections, OSDI preload, dropped-device check.

Run from ``sim/``: ``python3 -m unittest discover -s tests -t .``
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import os
import shutil
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from harness import cli, runner, toolchain
from harness.corners import (
    CORNERS, JOINT_CORNER_NAMES, PvtPoint, resolve_corners, sabotage,
)
from harness.pdk import Pdk, PdkConfigError, PdkNotFound, find_pdk
from harness.testbench import load

SIM = Path(__file__).resolve().parent.parent
BENCH = SIM / "smoke-rc"

try:
    PDK: Pdk | None = find_pdk(SIM)
    NO_PDK = ""
except PdkNotFound as exc:
    PDK, NO_PDK = None, f"SG13G2 PDK not installed: {str(exc).splitlines()[0]}"

NO_NGSPICE = "" if shutil.which("ngspice") else "ngspice not on PATH"
# A batch host (the dispatch workers) keeps multi-corner runs off the machine.
BATCH_HOST = os.environ.get("KLT_SIM_BACKEND") == "batch"


def _point(name: str) -> PvtPoint:
    return PvtPoint(corner=CORNERS[name], temp_c=27.0, vdd=1.2)


def _fake_pdk(root: Path, version: str = "0.3.0") -> Pdk:
    """A variant directory with just enough files to satisfy the harness."""
    models = root / "libs.tech/ngspice/models"
    models.mkdir(parents=True)
    for lib, family, procs in (
        ("cornerMOSlv.lib", "mos", ("tt", "ff", "ss", "fs", "sf")),
        ("cornerRES.lib", "res", ("typ", "bcs", "wcs")),
        ("cornerCAP.lib", "cap", ("typ", "bcs", "wcs")),
    ):
        (models / lib).write_text(
            "".join(f".LIB {family}_{p}\n.ENDL {family}_{p}\n" for p in procs))
    osdi = root / "libs.tech/ngspice/osdi"
    osdi.mkdir()
    for name in ("psp103.osdi", "psp103_nqs.osdi", "r3_cmc.osdi"):
        (osdi / name).write_text("")
    (root / ".fetched-version").write_text(version + "\n")
    with mock.patch.dict(os.environ, {"SG13G2_PDK_PATH": str(root)}):
        return find_pdk(SIM)


class Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.tb = load(BENCH)

    def stub_ngspice(self, log_line: str = "") -> Path:
        """An ngspice that exits 0, reports every measurement, and marks
        that a simulation (not just ``--version``) was launched."""
        exe = self.tmp / "bin" / "ngspice"
        exe.parent.mkdir(exist_ok=True)
        exe.write_text(
            "#!/bin/sh\n"
            'if [ "$1" = --version ]; then echo "** ngspice-47 : stub"; exit 0; fi\n'
            f'touch "{self.tmp}/launched"\n'
            f"echo '{log_line}'\n"
            "echo 'm_t_rc_s = 1.5e-08'\n")
        exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
        return exe


class Wiring(Tmp):
    def test_version_is_read_from_fetched_version(self):
        self.assertEqual(_fake_pdk(self.tmp / "pdk").version, "0.3.0")

    def test_mismatched_pdk_pin_refuses_to_simulate(self):
        _fake_pdk(self.tmp / "pdk", version="9.9.9")
        exe = self.stub_ngspice()
        err = io.StringIO()
        env = {"SG13G2_PDK_PATH": str(self.tmp / "pdk"), "PATH": f"{exe.parent}:/usr/bin:/bin"}
        with mock.patch.dict(os.environ, env), contextlib.redirect_stderr(err):
            rc = cli.main(["run", str(BENCH), "--no-write", "--workdir", str(self.tmp / "w")])
        self.assertEqual(rc, 3, err.getvalue())
        self.assertIn("9.9.9", err.getvalue())
        self.assertFalse((self.tmp / "launched").exists())

    def test_pins_name_the_release_and_engine_floor(self):
        pins = toolchain.load_pins(SIM)
        self.assertEqual(pins["pdk_version"], "0.3.0")
        self.assertEqual(pins["ngspice_min_major"], 46)

    def test_all_45_combinations_exist(self):
        sections = {c.sections for c in resolve_corners(["joint"])}
        self.assertEqual(len(JOINT_CORNER_NAMES), 45)
        self.assertEqual(len(sections), 45)

    def test_deck_takes_each_family_from_its_own_library(self):
        pdk = _fake_pdk(self.tmp / "pdk")
        deck = runner.compose_deck(self.tb, pdk, _point("ss-wcs-bcs"))
        for lib, section in (("cornerMOSlv", "mos_ss"), ("cornerRES", "res_wcs"),
                             ("cornerCAP", "cap_bcs")):
            self.assertRegex(deck, rf'\.lib "[^"]*{lib}\.lib" {section}\n')
        self.assertEqual(deck.count("\npre_osdi "), 3)

    def test_sabotage_removes_the_passive_difference(self):
        corners = resolve_corners(["tt", "tt-wcs-typ", "tt-typ-wcs"])
        self.assertEqual(len({c.sections for c in corners}), 3)
        self.assertEqual({c.sections for c in sabotage(corners)}, {CORNERS["tt"].sections})

    def _refused(self, pdk: Pdk, pattern: str):
        exe = self.stub_ngspice()
        with mock.patch.object(runner, "NGSPICE", str(exe)):
            with self.assertRaisesRegex(PdkConfigError, pattern):
                runner.run_point(self.tb, pdk, _point("tt"), self.tmp / "w")
        self.assertFalse((self.tmp / "launched").exists())

    def test_missing_section_fails_before_launch(self):
        pdk = _fake_pdk(self.tmp / "pdk")
        pdk.lib_for("res").write_text(".LIB res_bcs\n.ENDL\n")
        self._refused(pdk, "res_typ")

    def test_missing_corner_library_fails_before_launch(self):
        pdk = _fake_pdk(self.tmp / "pdk")
        pdk.lib_for("cap").unlink()
        self._refused(pdk, "corner library not found")

    def test_missing_osdi_library_fails_before_launch(self):
        pdk = _fake_pdk(self.tmp / "pdk")
        pdk.osdi_paths[2].unlink()
        self._refused(pdk, "r3_cmc")

    def test_ignored_model_line_fails_despite_exit_0(self):
        pdk = _fake_pdk(self.tmp / "pdk")
        for line, status in (("", "ok"), ("Unknown model type psp103va - ignored", "failed")):
            exe = self.stub_ngspice(line)
            with mock.patch.object(runner, "NGSPICE", str(exe)):
                result = runner.run_point(self.tb, pdk, _point("tt"), self.tmp / "w")
            self.assertEqual(result.status, status, result.message)
            self.assertEqual(result.measurements, {"t_rc_s": 1.5e-08})
        self.assertIn("dropped a device model", result.message)


@unittest.skipIf(PDK is None, NO_PDK)
class InstalledPdk(unittest.TestCase):
    def test_every_named_section_exists_at_the_pin(self):
        self.assertEqual(PDK.version, toolchain.load_pins(SIM)["pdk_version"])
        PDK.check_models(CORNERS.values())


@unittest.skipIf(PDK is None, NO_PDK)
@unittest.skipIf(NO_NGSPICE, NO_NGSPICE)
class RealSimulation(Tmp):
    def run_point(self, name: str, pdk: Pdk | None = None):
        return runner.run_point(self.tb, pdk or PDK, _point(name), self.tmp / "w")

    def test_typical_point(self):
        result = self.run_point("tt")
        self.assertEqual(result.status, "ok", result.message)
        # Order of magnitude only: about 26 kohm x 600 fF.
        self.assertTrue(5e-9 < result.measurements["t_rc_s"] < 50e-9)

    def test_unloaded_osdi_library_fails(self):
        result = self.run_point("tt", dataclasses.replace(PDK, osdi=()))
        self.assertNotEqual(result.status, "ok")

    @unittest.skipIf(BATCH_HOST, "multi-corner: run sim/smoke-rc/klt on the batch fleet")
    def test_each_passive_corner_moves_the_time_and_sabotage_removes_it(self):
        names = ["tt", "tt-wcs-typ", "tt-typ-wcs"]
        for corners, moved in ((resolve_corners(names), True),
                               (sabotage(resolve_corners(names)), False)):
            times = []
            for corner in corners:
                result = runner.run_point(
                    self.tb, PDK, PvtPoint(corner, 27.0, 1.2), self.tmp / "w")
                self.assertEqual(result.status, "ok", result.message)
                times.append(result.measurements["t_rc_s"])
            for other in times[1:]:
                self.assertEqual(abs(other / times[0] - 1) > 0.05, moved, times)


if __name__ == "__main__":
    unittest.main()
