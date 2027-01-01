"""Loop-delay probe of rcosc_core at one corner (#48). Orientation, not a grade.

    python3 delay_probe.py CORE.spice MOS-RES-CAP CEXT > deck.spice
    ngspice -b deck.spice > deck.log        # one local process, PDK_ROOT set

The bench is the ideal-capacitor screen's: the trim bank is one ideal capacitor
CEXT (the value the screen trimmed to at this corner). At seven supply and
temperature points it echoes one DLY line: the frequency, the ladder taps and
the extremes of the timing node as fractions of the supply, and the delay in ns
from the timing node crossing a tap to the comparator output (`cmp`) and to the
drive node (`tot`), for the high (`dh`) and low (`dl`) thresholds.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import core_campaign as core

POINTS = [(1.08, 25), (1.2, 25), (1.32, 25), (1.08, -40), (1.32, -40), (1.08, 125), (1.32, 125)]


def deck(core_text, corner, cext, points, nodes="oh ol q drv vh vl"):
    saves = " ".join(f"v(xcore.{n})" for n in nodes.split())
    t = f"""* delay probe {"/".join(corner)}
.temp 25
.option reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15
{core.model_cards(corner, False)}
{core_text}
Vdd vdd 0 1.2
Xcore vdd 0 out vc rcosc_core ctim_l=9.5u
Cload out 0 20f
Cext vc 0 {cext:g}
.ic v(vc)=0
.save v(out) v(vc) i(vdd) {saves}
.control
{core.PRELOADS}
set num_threads=1
"""
    for vdd, temp in points:
        h = vdd / 2
        t += f"""set temp={temp}
alter vdd dc = {vdd}
tran 0.05n 1.2u 0 0.05n
meas tran a WHEN v(out)={h} RISE=4
meas tran b WHEN v(out)={h} RISE=14
let f = 10/(b-a)
meas tran mvl AVG v(xcore.vl) FROM=0.5u TO=1.1u
meas tran mvh AVG v(xcore.vh) FROM=0.5u TO=1.1u
meas tran vmax MAX v(vc) FROM=0.5u TO=1.1u
meas tran vmin MIN v(vc) FROM=0.5u TO=1.1u
meas tran idd AVG i(vdd) FROM=0.5u TO=1.1u
* high event: vc rises through vh -> oh falls -> drv falls
meas tran th0 WHEN v(vc)=$&mvh RISE=1 TD=0.5u
meas tran th1 WHEN v(xcore.oh)={h} FALL=1 TD=$&th0
meas tran th2 WHEN v(xcore.q)={h} RISE=1 TD=$&th0
meas tran th3 WHEN v(xcore.drv)={h} FALL=1 TD=$&th0
* low event: vc falls through vl -> ol falls -> drv rises
meas tran tl0 WHEN v(vc)=$&mvl FALL=1 TD=0.5u
meas tran tl1 WHEN v(xcore.ol)={h} FALL=1 TD=$&tl0
meas tran tl2 WHEN v(xcore.q)={h} FALL=1 TD=$&tl0
meas tran tl3 WHEN v(xcore.drv)={h} RISE=1 TD=$&tl0
let dh1 = (th1-th0)*1e9
let dh3 = (th3-th0)*1e9
let dl1 = (tl1-tl0)*1e9
let dl3 = (tl3-tl0)*1e9
let rl = mvl/{vdd}
let rh = mvh/{vdd}
let nmax = vmax/{vdd}
let nmin = vmin/{vdd}
echo DLY {vdd} {temp} f=$&f rl=$&rl rh=$&rh nmin=$&nmin nmax=$&nmax dh_cmp=$&dh1 dh_tot=$&dh3 dl_cmp=$&dl1 dl_tot=$&dl3 idd=$&idd
destroy $curplot
"""
    return t + "quit\n.endc\n.end\n"

if __name__ == "__main__":
    sys.stdout.write(deck(Path(sys.argv[1]).read_text(), tuple(sys.argv[2].split("-")),
                          float(sys.argv[3]), POINTS))
