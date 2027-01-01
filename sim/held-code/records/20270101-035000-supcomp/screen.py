"""Ideal-capacitor PVT screen of rcosc_core variants (#48). Not a grade.

    python3 screen.py requests OUT          # OUT/request.json: base and final cores
    python3 screen.py table DIR... > x.csv  # parse completed klt sim outputs

The trim bank is replaced by one ideal capacitor, trimmed per corner to 16 MHz
at 1.2 V / 25 C, so there is no floating node and no settling question.
Variants are edits of the core at 9fb587c; "final" is the committed netlist.
"""
import csv, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import core_campaign as core

BASE = subprocess.run(["git", "show", "9fb587c:design/rcosc_core.spice"], cwd=ROOT, check=True,
                      capture_output=True, text=True).stdout
CORNERS = [("tt","typ","typ"),("ss","wcs","typ"),("ss","bcs","wcs"),("fs","wcs","wcs"),("sf","typ","typ")]
POINTS = [(1.08,-40),(1.32,-40),(1.08,25),(1.32,25),(1.08,125),(1.20,125),(1.32,125),(1.20,-40)]

def sub(t, old, new):
    assert t.count(old) == 1, old
    return t.replace(old, new)

def variant(spec):
    """spec: dict nd=(w,l) diode across bottom, pd=(w,l) across top, edits=[(old,new)]"""
    t = (ROOT / "design/rcosc_core.spice").read_text() if spec.get("final") else BASE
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
    run = """tran 0.2n 2u 0 0.2n
meas tran a WHEN v(out)=$&half RISE=4 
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
    for i in range(3):
        t += "alter cext = $&const.cx\n" + run + """let per = (b-a)/16
destroy $curplot
"""  if False else ""
    # secant-free trim: T is close to linear in total capacitance (C_tim 1 pF + cext)
    for i in range(3):
        t += "alter cext = $&cx\n" + run + "let const.cx = const.cx + (62.5n/((b-a)/16) - 1)*(const.cx+0.45e-12)\n"
    t += "alter cext = $&const.cx\n"
    for vdd,temp in [(1.2,25)]+POINTS:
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

def parse(log):
    pts = {}
    for l in log.splitlines():
        if l.startswith("PT ") and len(l.split())==7:
            _,v,T,f,vl,vh,cx = l.split()
            pts[(float(v),int(T))] = (float(f),float(vl),float(vh),float(cx))
    return pts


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
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("variant corner vdd temp f_hz error_pct cext_f idd_a".split())
    found = {}
    for directory in sys.argv[2:]:
        for log in Path(directory).glob("**/stdout.bin"):
            found[log.parent.name] = log.read_text(errors="replace")
    for unit, text in sorted(found.items()):
        points = parse(text)
        if len(points) != len(POINTS) + 1:
            continue
        idd = {(float(l.split()[1]), int(l.split()[2])): l.split()[3]
               for l in text.splitlines() if l.startswith("IDD ") and len(l.split()) == 4}
        f0 = points[(1.2, 25)][0]
        for (vdd, temp), (f, _, _, cx) in sorted(points.items()):
            writer.writerow([*unit.split("--"), vdd, temp, f, f"{100 * (f / f0 - 1):.3f}", cx,
                             idd.get((vdd, temp), "")])


if __name__ == "__main__":
    main()
