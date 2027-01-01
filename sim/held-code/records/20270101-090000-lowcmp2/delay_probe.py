"""Loop-delay probe of rcosc_core at one corner (#48). Orientation, not a grade.

    python3 delay_probe.py CORE.spice MOS-RES-CAP CEXT > deck.spice
    ngspice -b deck.spice > deck.log        # one local process, PDK_ROOT set

The bench is the ideal-capacitor screen's: the trim bank is one ideal capacitor
CEXT (the value the screen trimmed to at this corner). At seven supply and
temperature points it echoes one DLY line: the frequency, the ladder taps and
the extremes of the timing node as fractions of the supply, and the delay in ns
from the timing node crossing a tap to the comparator output (`cmp`) and to the
drive node (`tot`), for the high (`dh`) and low (`dl`) thresholds. A negative
delay means the edge led the crossing of the mean tap voltage. An edge
outside the pairing window is reported as missing, multiple edges as ambiguous.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "sim/trim-bank"))
import core_campaign as core

POINTS = [(1.08, 25), (1.2, 25), (1.32, 25), (1.08, -40), (1.32, -40), (1.08, 125), (1.32, 125)]


def transition(side, half_supply):
    """Require one edge of each expected polarity within ±T/4 of the tap crossing."""
    tap, drive = ("RISE", "FALL") if side == "h" else ("FALL", "RISE")
    ref = f"t{side}0"
    commands = f"""let {ref} = 0
meas tran {ref} WHEN v(vc)=$&mv{side} {tap}=1 TD=0.5u
if {ref} <= 0
  echo Missing v{side} crossing
  quit 1
end
let start = {ref} - quarter
"""
    for label, node, edge in (("cmp", f"o{side}", "FALL"), ("tot", "drv", drive)):
        event = f"t{side}_{label}"
        # Seed both measurements outside the window so a failed meas cannot
        # reuse a previous edge. A second edge inside the window is ambiguous.
        commands += f"""let {event} = 0
let following = 0
meas tran {event} WHEN v(xcore.{node})={half_supply} {edge}=1 TD=$&start
meas tran following WHEN v(xcore.{node})={half_supply} {edge}=2 TD=$&start
if abs({event} - {ref}) >= quarter
  set d{side}_{label} = missing
else
  if following <= {ref} + quarter
    set d{side}_{label} = ambiguous
  else
    let delay_ns = ({event} - {ref})*1e9
    set d{side}_{label} = $&delay_ns
  end
end
"""
    return commands.rstrip()


def deck(core_text, corner, cext, points):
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
.save v(out) v(vc) i(vdd) v(xcore.oh) v(xcore.ol) v(xcore.drv) v(xcore.vh) v(xcore.vl)
.control
{core.PRELOADS}
set num_threads=1
"""
    for vdd, temp in points:
        h = vdd / 2
        t += f"""set temp={temp}
alter vdd dc = {vdd}
tran 0.05n 1.2u 0 0.05n
let a = 0
let b = 0
meas tran a WHEN v(out)={h} RISE=4
meas tran b WHEN v(out)={h} RISE=14
if (a <= 0) | (b <= a)
  echo Cannot measure the oscillator period
  quit 1
end
let f = 10/(b-a)
let quarter = (b-a)/40
meas tran mvl AVG v(xcore.vl) FROM=0.5u TO=1.1u
meas tran mvh AVG v(xcore.vh) FROM=0.5u TO=1.1u
meas tran vmax MAX v(vc) FROM=0.5u TO=1.1u
meas tran vmin MIN v(vc) FROM=0.5u TO=1.1u
meas tran idd AVG i(vdd) FROM=0.5u TO=1.1u
{transition("h", h)}
{transition("l", h)}
let rl = mvl/{vdd}
let rh = mvh/{vdd}
let nmax = vmax/{vdd}
let nmin = vmin/{vdd}
echo DLY {vdd} {temp} f=$&f rl=$&rl rh=$&rh nmin=$&nmin nmax=$&nmax dh_cmp=$dh_cmp dh_tot=$dh_tot dl_cmp=$dl_cmp dl_tot=$dl_tot idd=$&idd
destroy $curplot
"""
    return t + "quit\n.endc\n.end\n"

if __name__ == "__main__":
    sys.stdout.write(deck(Path(sys.argv[1]).read_text(), tuple(sys.argv[2].split("-")),
                          float(sys.argv[3]), POINTS))
