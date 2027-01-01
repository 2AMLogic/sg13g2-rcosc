"""Ideal-capacitor PVT screen of rcosc_core variants (#48). Not a grade.

    python3 screen.py requests OUT          # OUT/request.json: base and final cores
    python3 screen.py table DIR... > x.csv  # parse completed klt sim outputs

The trim bank is replaced by one ideal capacitor, trimmed per corner to 16 MHz
at 1.2 V / 25 C, so there is no floating node and no settling question.
Variants are edits of the core at 9fb587c; "final" is the committed netlist.
"""
import csv
import json
import math
import subprocess
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import collect_core as collector
import core_campaign as core

CORNERS = [("tt","typ","typ"),("ss","wcs","typ"),("ss","bcs","wcs"),("fs","wcs","wcs"),("sf","typ","typ")]
# Fields in the per-point echo lines: PT vdd temp f vl vh cx, IDD vdd temp idd.
LINES = {"PT": 7, "IDD": 4}
REFERENCE = (1.2, 25)
POINTS = [(1.08,-40),(1.32,-40),(1.08,25),(1.32,25),(1.08,125),(1.20,125),(1.32,125),(1.20,-40)]


@cache
def base_core():
    """Only deck generation needs the historical checkout in Git."""
    return subprocess.check_output(["git", "show", "9fb587c:design/rcosc_core.spice"],
                                   cwd=ROOT, text=True)


def sub(t, old, new):
    assert t.count(old) == 1, old
    return t.replace(old, new)

def variant(spec):
    """spec: dict nd=(w,l) diode across bottom, pd=(w,l) across top, edits=[(old,new)]"""
    t = (ROOT / "design/rcosc_core.spice").read_text() if spec.get("final") else base_core()
    extra = []
    if spec.get("nd"):
        w,l = spec["nd"]; extra.append(f"XXDn vl vl vss vss sg13_lv_nmos w={w}u l={l}u ng=1 m=1")
    if spec.get("pd"):
        w,l = spec["pd"]; extra.append(f"XXDp vh vh vdd vdd sg13_lv_pmos w={w}u l={l}u ng=1 m=1")
    if extra:
        t = sub(t, "XXCdh vh vss", "\n".join(extra)+"\nXXCdh vh vss")
    for old,new in spec.get("edits",[]):
        t = sub(t, old, new)
    return t

def deck(spec, corner, cext=0.7e-12):
    """One corner: trim an ideal lumped cap to 16 MHz at 1.2 V/25 C, then walk the PVT points."""
    # Preserve the original trailing space on RISE=4 for byte-identical decks.
    run = """tran 0.2n 2u 0 0.2n
meas tran a WHEN v(out)=$&half RISE=4\x20
meas tran b WHEN v(out)=$&half RISE=20
"""
    t = f"""* screen {"/".join(corner)}
.temp 25
.option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15
{core.model_cards(corner, False)}
{variant(spec)}
Vdd vdd 0 1.2
Xcore vdd 0 out vc rcosc_core ctim_l=9.5u
Cload out 0 20f
Cext vc 0 {cext:g}
.ic v(vc)=0
.save v(out) v(xcore.vl) v(xcore.vh) i(vdd)
.control
{core.PRELOADS}
set num_threads=1
let cx = {cext:g}
let half = 0.6
"""
    # secant-free trim: T is close to linear in total capacitance (C_tim 1 pF + cext)
    for i in range(3):
        t += "alter cext = $&cx\n" + run + "let const.cx = const.cx + (62.5n/((b-a)/16) - 1)*(const.cx+0.45e-12)\n"
    t += "alter cext = $&const.cx\n"
    for vdd, temp in [REFERENCE, *POINTS]:
        t += f"""set temp={temp}
alter vdd dc = {vdd}
let const.half = {vdd/2}
""" + run + f"""let f = 16/(b-a)
meas tran mvl AVG v(xcore.vl) FROM=1u TO=1.6u
meas tran mvh AVG v(xcore.vh) FROM=1u TO=1.6u
meas tran idd AVG i(vdd) FROM=1u TO=1.6u
echo IDD {vdd} {temp} $&idd
echo PT {vdd} {temp} $&f $&mvl $&mvh $&const.cx
destroy $curplot
setplot const
"""
    return t + "quit\n.endc\n.end\n"

UNITS = [f"{name}--{'-'.join(corner)}" for name in ("base", "final") for corner in CORNERS]


def parse(log, key):
    """Require one valid echo per point, retaining the printed current verbatim."""
    pts, duplicates = {}, set()
    for line in log.splitlines():
        fields = line.split()
        if not fields or fields[0] != key:
            continue
        if len(fields) != LINES[key]:
            raise ValueError(f"malformed echo: {line}")
        try:
            point = (float(fields[1]), int(fields[2]))
            values = tuple(map(float, fields[3:]))
        except ValueError as error:
            raise ValueError(f"nonnumeric echo: {line}") from error
        if point in pts:
            duplicates.add(point)
        if not all(map(math.isfinite, values)):
            raise ValueError(f"nonfinite measurement: {line}")
        if key == "PT":
            frequency, _, _, cx = values
            if frequency <= 0 or cx <= 0:
                raise ValueError(f"expected positive frequency and capacitance: {line}")
            pts[point] = frequency, cx
        else:
            pts[point] = fields[3]
    wanted = set(POINTS) | {REFERENCE}
    if duplicates or set(pts) != wanted:
        raise ValueError(f"{key}: {sorted(wanted - set(pts))} missing, "
                         f"{sorted(set(pts) - wanted)} unexpected, {sorted(duplicates)} repeated")
    return pts


def read_unit(root, name, digest):
    """Validate a complete held-capacitance sweep before returning its table rows."""
    stdout, _ = collector.checked_streams(root, name, digest)
    log = stdout.decode(errors="replace")
    try:
        points = parse(log, "PT")
        idd = parse(log, "IDD")
    except ValueError as error:
        raise ValueError(f"{name}: {error}") from error
    f0, held_cx = points[REFERENCE]
    rows = {}
    for point, (frequency, cx) in points.items():
        if cx != held_cx:
            raise ValueError(f"{name} {point}: capacitance changed from {held_cx} to {cx}")
        error_pct = 100 * (frequency / f0 - 1)
        if not math.isfinite(error_pct):
            raise ValueError(f"{name} {point}: nonfinite frequency error")
        rows[point] = frequency, f"{error_pct:.3f}", cx, idd[point]
    return rows


def read_units(directory):
    """Every unit the generated request expected, read through the shared collector."""
    root = Path(directory)
    entries = json.loads((root / "request.json").read_text())["decks"]
    for entry in entries:
        name = entry["id"]
        digest = collector.sha((root / entry["deck"]).read_bytes())
        yield name, read_unit(root / "out" / name, name, digest)


def main():
    if sys.argv[1] == "requests":
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); decks = []
        for name, spec in (("base", {}), ("final", {"final": True})):
            for corner in CORNERS:
                unit = f"{name}--{'-'.join(corner)}"
                (out / f"{unit}.spice").write_text(deck(spec, corner))
                decks.append({"id": unit, "deck": f"{unit}.spice", "timeout_s": 1500})
        (out / "request.json").write_text(json.dumps(
            {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": decks,
             "batch": {"job_timeout_s": 3600}, "options": {"max_workers": 16}}, indent=1))
        return
    found = {}
    for directory in sys.argv[2:]:
        for unit, points in read_units(directory):
            if unit in found:
                raise ValueError(f"{unit}: read twice")
            found[unit] = points
    if set(found) != set(UNITS):
        raise ValueError(f"units {sorted(set(UNITS) - set(found))} missing, "
                         f"{sorted(set(found) - set(UNITS))} unexpected")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("variant corner vdd temp f_hz error_pct cext_f idd_a".split())
    for unit, points in sorted(found.items()):
        for point, values in sorted(points.items()):
            writer.writerow([*unit.split("--"), *point, *values])


if __name__ == "__main__":
    main()
