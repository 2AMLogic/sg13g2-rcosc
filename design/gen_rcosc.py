#!/usr/bin/env python3
"""Generate the #4 standalone and #6 enable-controlled RC oscillator sheets.

The schematic is written rather than drawn because it is regular: every
device pin carries a `devices/lab_pin.sym` label at the pin's own
coordinate, so no wire routing is needed and the netlist is exactly the
net table below. Five sheets are written under design/cells/ (four
cells, each with its symbol) and the core top sheet design/rcosc_core.sch
(+ symbol). Re-run after changing SIZING and commit the schematics with
the netlist:

    python3 design/gen_rcosc.py && ./design/netlist.sh

Everything the core instantiates is an `sg13g2_pr` primitive:
sg13_lv_nmos, sg13_lv_pmos, rppd, rhigh, rsil and cap_cmim. There are no
behavioural sources, ideal switches or ideal capacitors in the core; the
timing-node parasitic allowance is a testbench element (sim/), never a
schematic one.

Hierarchy (see design/README.md for the net table):
    rcosc_core_bias R into an NMOS peaking source (a small resistor between
                   the diode's gate and drain), PMOS diode fed by an NMOS copy
    rcosc_refdiv   1:2:1 rhigh ladder: vh = 3/4 vdd, vl = 1/4 vdd
    rcosc_cmp_n    NMOS-input pair, PMOS mirror load, common-source second
                   stage and two inverters (high threshold)
    rcosc_cmp_p    PMOS-input pair, NMOS mirror load, common-source second
                   stage and one inverter (low threshold)
    rcosc_core     bias + refdiv + both comparators + NAND latch + drive
                   + rppd/cap_cmim timing network + output buffer
"""

from __future__ import annotations

from pathlib import Path

DESIGN = Path(__file__).resolve().parent
CELLS = DESIGN / "cells"

HEADER = """v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
"""

#: Pin coordinates per sg13g2_pr symbol (dx, dy) in xschem units,
#: relative to the instance origin.
PINS = {
    "nmos": {"D": (20, -30), "G": (-20, 0), "S": (20, 30), "B": (20, 0)},
    "pmos": {"D": (20, 30), "G": (-20, 0), "S": (20, -30), "B": (20, 0)},
    "rppd": {"P": (0, -30), "M": (0, 30)},
    "rhigh": {"P": (0, -30), "M": (0, 30)},
    "rsil": {"P": (0, -30), "M": (0, 30)},
    "cap_cmim": {"c0": (0, -30), "c1": (0, 30)},
}
SYMBOL = {k: f"sg13g2_pr/{k}.sym" for k in PINS}
SYMBOL["nmos"] = "sg13g2_pr/sg13_lv_nmos.sym"
SYMBOL["pmos"] = "sg13g2_pr/sg13_lv_pmos.sym"

#: Sizing (m). One table, read by the schematic generator and quoted by
#: the decision record.
SIZING = {
    # bias: a resistor from the supply into an NMOS diode
    "rb": {"w": 0.5e-6, "l": 80e-6},           # rppd, standalone core bias (#48)
    # Standalone core (#48): peaking source. The drop across `rpk` holds the
    # mirrored current near its maximum, where it is flat against supply.
    "rpk": {"w": 0.5e-6, "l": 7e-6},           # rppd between the diode's gate and drain
    "mnb": {"w": 5e-6, "l": 0.5e-6},           # NMOS diode (tail bias nb)
    "mnp": {"w": 10e-6, "l": 0.5e-6},          # NMOS copy into the PMOS diode
    "mpb": {"w": 10e-6, "l": 0.5e-6},          # PMOS diode (tail bias nbp)
    # reference divider: three equal rhigh segments, 1.7 uA
    "rdiv": {"w": 0.5e-6, "l": 88e-6},         # rhigh, 239 kOhm each
    "cdec": {"w": 40e-6, "l": 40e-6},          # cap_cmim, 2.4 pF on each tap
    # Standalone core (#48): 1:2:1 ladder (vh = 3/4, vl = 1/4 vdd), shorter
    # comparator channels and a second stage on the high comparator.
    "rdiv_outer": {"w": 0.5e-6, "l": 66e-6},
    "rdiv_mid": {"w": 0.5e-6, "l": 132e-6},
    "pair_core": {"w": 4e-6, "l": 0.25e-6},
    "mirror_core": {"w": 2e-6, "l": 0.5e-6},
    "ptail_core": {"w": 10e-6, "l": 1e-6},     # low comparator tail
    "stage2_p": {"w": 2e-6, "l": 0.5e-6},
    "stage2_n": {"w": 5e-6, "l": 0.5e-6},
    # Standalone core (#48): the low comparator's second stage, the
    # complement of the high one (NMOS common source on a PMOS source).
    "stage2l_n": {"w": 2e-6, "l": 0.5e-6},
    "stage2l_p": {"w": 5e-6, "l": 0.5e-6},
    "buf_h_p": {"w": 2e-6, "l": 0.13e-6},
    "buf_h_n": {"w": 1e-6, "l": 0.13e-6},
    # Integrated variant: reduced tap capacitance for startup, new RC and bias.
    "cdec_en": {"w": 4e-6, "l": 4e-6},
    "rtim_en": {"w": 0.5e-6, "l": 60e-6},
    "ntail_en": {"w": 2e-6, "l": 1e-6},
    "ptail_en": {"w": 4e-6, "l": 1e-6},
    # comparators (both)
    "pair": {"w": 4e-6, "l": 0.5e-6},
    "mirror": {"w": 2e-6, "l": 1e-6},
    "tail": {"w": 10e-6, "l": 1e-6},
    "inv_p": {"w": 0.5e-6, "l": 0.13e-6},
    "inv_n": {"w": 1.5e-6, "l": 0.13e-6},
    # NAND latch
    "nand_p": {"w": 2e-6, "l": 0.13e-6},
    "nand_n": {"w": 1e-6, "l": 0.13e-6},
    # drive: q -> inverter -> strong inverter -> drv (R_on << R_tim)
    "drv1_p": {"w": 2e-6, "l": 0.13e-6},
    "drv1_n": {"w": 1e-6, "l": 0.13e-6},
    "drv2_p": {"w": 16e-6, "l": 0.13e-6},
    "drv2_n": {"w": 8e-6, "l": 0.13e-6},
    # timing network: R_tim rppd 46.5u/0.5u + rsil 37u/0.5u, C_tim 1.0 pF MIM
    "rtim": {"w": 0.5e-6, "l": 46.5e-6},       # rppd
    # Standalone core (#48): series rsil, whose positive tempco offsets the
    # speed-up with temperature that the peaking bias adds.
    "rtim_tc": {"w": 0.5e-6, "l": 37e-6},      # rsil
    "ctim": {"w": 25.8e-6, "l": 25.8e-6},      # cap_cmim, 1.0 pF
    # output buffer, 20 fF load at the pin
    "buf1_p": {"w": 4e-6, "l": 0.13e-6},
    "buf1_n": {"w": 2e-6, "l": 0.13e-6},
    "buf2_p": {"w": 8e-6, "l": 0.13e-6},
    "buf2_n": {"w": 4e-6, "l": 0.13e-6},
}


def u(v: float) -> str:
    """Metres to a xschem size literal in microns."""
    return f"{v * 1e6:g}u"


class Sch:
    """One sheet: primitives on a grid, every pin labelled with its net."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.x = 0
        self.y = 0

    def _advance(self) -> None:
        self.x += 200
        if self.x > 1800:
            self.x = 0
            self.y += 200

    def place(self, symbol: str, name: str, params: str, nets: dict[str, str]) -> None:
        x, y = self.x, self.y
        self.lines.append(f"C {{{SYMBOL[symbol]}}} {x} {y} 0 0 {{name={name} {params}}}")
        for pin, net in nets.items():
            dx, dy = PINS[symbol][pin]
            self.lines.append(
                f"C {{devices/lab_pin.sym}} {x + dx} {y + dy} 0 1 {{name=p{name}_{pin} lab={net}}}"
            )
        self._advance()

    def fet(self, kind: str, name: str, s: dict, d: str, g: str, src: str, b: str) -> None:
        # sg13g2_pr symbols take lowercase l=/w= (their format is w=@w l=@l)
        model = "sg13_lv_nmos" if kind == "nmos" else "sg13_lv_pmos"
        self.place(kind, name, f"l={u(s['l'])} w={u(s['w'])} ng=1 m=1 model={model}",
                   {"D": d, "G": g, "S": src, "B": b})

    def res(self, kind: str, name: str, s: dict, plus: str, minus: str) -> None:
        self.place(kind, name, f"w={u(s['w'])} l={u(s['l'])} m=1 b=0 body=0 model={kind}",
                   {"P": plus, "M": minus})

    def cap(self, name: str, s: dict, top: str, bot: str, length: str | None = None) -> None:
        self.place("cap_cmim", name, f"w={u(s['w'])} l={length or u(s['l'])} m=1 model=cap_cmim",
                   {"c0": top, "c1": bot})

    def pin(self, kind: str, net: str, x: int, y: int) -> None:
        self.lines.append(f"C {{devices/{kind}.sym}} {x} {y} 0 0 {{name=p{net} lab={net}}}")

    def cell(self, symbol: str, name: str, pins: dict[str, str], pin_pos: dict[str, tuple],
             x: int, y: int) -> None:
        """Instantiate a subcircuit by its symbol with a label on each pin."""
        self.lines.append(f"C {{{symbol}.sym}} {x} {y} 0 0 {{name={name}}}")
        for pin, net in pins.items():
            dx, dy = pin_pos[pin]
            self.lines.append(
                f"C {{devices/lab_pin.sym}} {x + dx} {y + dy} 0 1 {{name=p{name}_{pin} lab={net}}}"
            )

    def write(self, path: Path) -> None:
        path.write_text(HEADER + "\n".join(self.lines) + "\n")


def write_symbol(cell: str, pins: list[str], pin_pos: dict[str, tuple], box: tuple,
                 directory: Path | None = None, *, parameter: str = "", default: str = "") -> None:
    """A block symbol: a box with the pins as `B` entries."""
    x0, y0, x1, y1 = box
    assignment = f" {parameter}=@{parameter}" if parameter else ""
    template = f" {parameter}={default}" if parameter else ""
    lines = [HEADER.rstrip("\n"), "K {type=subcircuit", f'format="@name @pinlist @symname{assignment}"',
             f'template="name=x1{template}"', "}"]
    lines.append(f"T {{{cell}}} {x0 + 10} {y0 - 40} 0 0 0.3 0.3 {{}}")
    lines.append(f"T {{@name}} {x1 - 120} {y1 + 20} 0 0 0.2 0.2 {{}}")
    lines.append(f"L 4 {x0} {y0} {x1} {y0} {{}}")
    lines.append(f"L 4 {x0} {y1} {x1} {y1} {{}}")
    lines.append(f"L 4 {x0} {y0} {x0} {y1} {{}}")
    lines.append(f"L 4 {x1} {y0} {x1} {y1} {{}}")
    for p in pins:
        dx, dy = pin_pos[p]
        lines.append(f"B 5 {dx - 2.5} {dy - 2.5} {dx + 2.5} {dy + 2.5} {{name={p} dir=inout}}")
        side = "0 0" if dx == x0 else "0 1"
        lines.append(f"T {{{p}}} {dx + (10 if side == '0 0' else -10)} {dy - 15} 0 {1 if side == '0 0' else 0} 0.15 0.15 {{layer=7}}")
    ((directory or CELLS) / f"{cell}.sym").write_text("\n".join(lines) + "\n")


#: Pin coordinates of each cell symbol (xschem units, relative to the
#: instance origin). Left pins at x = -100, right pins at x = +100.
CELL_PINS = {
    "rcosc_core_bias": {"vdd": (-100, -40), "vss": (-100, 40), "nb": (100, 40), "nbp": (100, -40)},
    "rcosc_refdiv": {"vdd": (-100, -40), "vss": (-100, 40), "vh": (100, -40), "vl": (100, 40)},
    "rcosc_cmp_n": {"vdd": (-100, -60), "vss": (-100, -20), "in": (-100, 20), "ref": (-100, 60),
                    "nb": (100, 60), "out": (100, -20)},
    "rcosc_cmp_p": {"vdd": (-100, -60), "vss": (-100, -20), "in": (-100, 20), "ref": (-100, 60),
                    "nbp": (100, 60), "out": (100, -20)},
    "rcosc_core": {"vdd": (-100, -40), "vss": (-100, 40), "out": (100, -40), "cap": (100, 40)},
}
CELL_BOX = {"rcosc_core_bias": (-100, -60, 100, 60), "rcosc_refdiv": (-100, -60, 100, 60),
            "rcosc_cmp_n": (-100, -80, 100, 80), "rcosc_cmp_p": (-100, -80, 100, 80),
            "rcosc_core": (-100, -60, 100, 60)}
CELL_PINS["rcosc_cmp_n_en"] = dict(CELL_PINS["rcosc_cmp_n"], eni=(100, 20))
CELL_PINS["rcosc_cmp_p_en"] = dict(CELL_PINS["rcosc_cmp_p"], eni=(100, 20), enb=(100, -60))



def gen_bias() -> None:
    s = SIZING
    w = Sch()
    w.res("rppd", "XRb", s["rb"], "vdd", "nbx")
    w.res("rppd", "XRp", s["rpk"], "nbx", "nb")
    w.fet("nmos", "XMnb", s["mnb"], "nb", "nbx", "vss", "vss")
    w.fet("nmos", "XMnp", s["mnp"], "nbp", "nb", "vss", "vss")
    w.fet("pmos", "XMpb", s["mpb"], "nbp", "nbp", "vdd", "vdd")
    w.pin("ipin", "vdd", 0, -400)
    w.pin("opin", "nb", 200, -400)
    w.pin("opin", "nbp", 400, -400)
    w.pin("iopin", "vss", 600, -400)
    w.write(CELLS / "rcosc_core_bias.sch")
    write_symbol("rcosc_core_bias", ["vdd", "vss", "nb", "nbp"],
                 CELL_PINS["rcosc_core_bias"], CELL_BOX["rcosc_core_bias"])


def _ladder(w: Sch, bottom: str, decap: dict, outer: dict, mid: dict) -> None:
    w.res("rhigh", "XR1", outer, "vdd", "vh")
    w.res("rhigh", "XR2", mid, "vh", "vl")
    w.res("rhigh", "XR3", outer, "vl", bottom)
    w.cap("XCdh", decap, "vh", "vss")
    w.cap("XCdl", decap, "vl", "vss")


def gen_refdiv() -> None:
    w = Sch()
    _ladder(w, "vss", SIZING["cdec"], SIZING["rdiv_outer"], SIZING["rdiv_mid"])
    w.pin("ipin", "vdd", 0, -400)
    w.pin("opin", "vh", 200, -400)
    w.pin("opin", "vl", 400, -400)
    w.pin("iopin", "vss", 600, -400)
    w.write(CELLS / "rcosc_refdiv.sch")
    write_symbol("rcosc_refdiv", ["vdd", "vss", "vh", "vl"], CELL_PINS["rcosc_refdiv"], CELL_BOX["rcosc_refdiv"])


def _pair(w: Sch, kind: str, s: dict, pre: str, inp: str, ref: str, bias: str,
          vdd: str, vss: str, inverter: bool, stage2: bool = False) -> None:
    """A mirror-loaded pair with the moving input on the diode side.

    NMOS pair (kind nmos): sources at `tn`, tail NMOS to vss gated by `bias`
    (nb), PMOS mirror load to vdd. PMOS pair: the complement. `inp` drives
    the diode-side device, `ref` the output-side one; `oa` is the
    first-stage output and `out` the output of the inverter or second stage
    when `inverter` or `stage2` is set, else `oa` itself.
    """
    # With an inverter or second stage the pair's output is the internal node
    # `oa`; without either the pair drives the cell pin `out` directly.
    oa = "oa" if inverter or stage2 else "out"
    if kind == "nmos":
        w.fet("nmos", f"XM{pre}1", s["pair"], oa, ref, "tn", vss)       # output side
        w.fet("nmos", f"XM{pre}2", s["pair"], "ob", inp, "tn", vss)     # diode side
        w.fet("nmos", f"XM{pre}3", s["tail"], "tn", bias, vss, vss)
        w.fet("pmos", f"XM{pre}4", s["mirror"], "ob", "ob", vdd, vdd)
        w.fet("pmos", f"XM{pre}5", s["mirror"], oa, "ob", vdd, vdd)
    else:
        w.fet("pmos", f"XM{pre}1", s["pair"], oa, ref, "tp", vdd)
        w.fet("pmos", f"XM{pre}2", s["pair"], "ob", inp, "tp", vdd)
        w.fet("pmos", f"XM{pre}3", s["tail"], "tp", bias, vdd, vdd)
        w.fet("nmos", f"XM{pre}4", s["mirror"], "ob", "ob", vss, vss)
        w.fet("nmos", f"XM{pre}5", s["mirror"], oa, "ob", vss, vss)
    if stage2 and kind == "pmos":
        # The complement of the stage below. `oa` falls when the input drops
        # below the reference, so one inverter gives the active-low output.
        w.fet("nmos", f"XM{pre}6", s["stage2l_n"], "s2", "oa", vss, vss)
        w.fet("pmos", f"XM{pre}7", s["stage2l_p"], "s2", bias, vdd, vdd)
        w.fet("pmos", f"XM{pre}8", s["buf_h_p"], "out", "s2", vdd, vdd)
        w.fet("nmos", f"XM{pre}9", s["buf_h_n"], "out", "s2", vss, vss)
    elif stage2:
        # Common-source second stage: its trip point is where `oa` equals the
        # mirror diode's voltage, so it follows the mirror over PVT. Two
        # inverters restore the edge and the polarity.
        w.fet("pmos", f"XM{pre}6", s["stage2_p"], "s2", "oa", vdd, vdd)
        w.fet("nmos", f"XM{pre}7", s["stage2_n"], "s2", bias, vss, vss)
        w.fet("pmos", f"XM{pre}8", s["buf_h_p"], "s3", "s2", vdd, vdd)
        w.fet("nmos", f"XM{pre}9", s["buf_h_n"], "s3", "s2", vss, vss)
        w.fet("pmos", f"XM{pre}10", s["buf_h_p"], "out", "s3", vdd, vdd)
        w.fet("nmos", f"XM{pre}11", s["buf_h_n"], "out", "s3", vss, vss)
    elif inverter:
        w.fet("pmos", f"XM{pre}6", s["inv_p"], "out", "oa", vdd, vdd)
        w.fet("nmos", f"XM{pre}7", s["inv_n"], "out", "oa", vss, vss)


def gen_cmp(cell: str, kind: str, pre: str, bias: str, inverter: bool,
            enabled: bool = False) -> None:
    s = SIZING
    w = Sch()
    if enabled:
        s = {**s, "tail": s["ntail_en" if kind == "nmos" else "ptail_en"]}
    else:
        s = {**s, "pair": s["pair_core"], "mirror": s["mirror_core"]}
        if kind == "pmos":
            s["tail"] = s["ptail_core"]
    # Both standalone comparators have a second stage; the enabled cells do not.
    stage2 = not enabled
    _pair(w, kind, s, pre, "in", "ref", bias, "vdd", "vss", inverter, stage2)
    w.pin("ipin", "vdd", 0, -400)
    w.pin("ipin", "in", 200, -400)
    w.pin("ipin", "ref", 400, -400)
    w.pin("ipin", bias, 600, -400)
    w.pin("opin", "out", 800, -400)
    w.pin("iopin", "vss", 1000, -400)
    box = CELL_BOX[cell]
    if enabled:
        if kind == "nmos":
            # oa high asserts active-low reset through the comparator inverter.
            for node in ("tn", "oa", "ob"):
                _clamp(w, node, high=True)
        else:
            for node in ("tp", "ob"):
                _clamp(w, node, high=False)
            _clamp(w, "out", high=True)
        w.pin("ipin", "eni", 1200, -400)
        if kind == "pmos":
            w.pin("ipin", "enb", 1400, -400)
        cell += "_en"
    w.write(CELLS / f"{cell}.sch")
    write_symbol(cell, list(CELL_PINS[cell]), CELL_PINS[cell], box)


def _nand_latch(w: Sch) -> None:
    """Cross-coupled NAND latch: q = nand(ol, qb); qb = nand(oh, q).

    `ol` is the low comparator's output (low when cap < vl: active-low set;
    the first-stage output in the enabled cell, the inverter's in the
    standalone core); `oh` is the high comparator's inverter output (low
    when cap > vh: active-low reset).
    Four PMOS in parallel (2 per gate) and four NMOS (2 per gate),
    minimum length.
    """
    s = SIZING
    p, n = s["nand_p"], s["nand_n"]
    w.fet("pmos", "XMq1", p, "q", "ol", "vdd", "vdd")
    w.fet("pmos", "XMq2", p, "q", "qb", "vdd", "vdd")
    w.fet("nmos", "XMq3", n, "q", "ol", "n1", "vss")
    w.fet("nmos", "XMq4", n, "n1", "qb", "vss", "vss")
    w.fet("pmos", "XMq5", p, "qb", "oh", "vdd", "vdd")
    w.fet("pmos", "XMq6", p, "qb", "q", "vdd", "vdd")
    w.fet("nmos", "XMq7", n, "qb", "oh", "n2", "vss")
    w.fet("nmos", "XMq8", n, "n2", "q", "vss", "vss")


def _inverter(w: Sch, name: str, out: str, inp: str, sp: dict, sn: dict) -> None:
    w.fet("pmos", f"XM{name}p", sp, out, inp, "vdd", "vdd")
    w.fet("nmos", f"XM{name}n", sn, out, inp, "vss", "vss")


def _timing_and_drive(w: Sch, rtim: dict, *, ctim_length: str | None = None,
                      rtim_tc: dict | None = None) -> None:
    s = SIZING
    _nand_latch(w)
    _inverter(w, "d1", "d1", "q", s["drv1_p"], s["drv1_n"])
    _inverter(w, "d2", "drv", "d1", s["drv2_p"], s["drv2_n"])
    w.res("rppd", "XRt", rtim, "drv", "rtm" if rtim_tc else "cap")
    if rtim_tc:
        w.res("rsil", "XRtc", rtim_tc, "rtm", "cap")
    w.cap("XCt", s["ctim"], "cap", "vss", length=ctim_length)
    _inverter(w, "o1", "o1", "q", s["buf1_p"], s["buf1_n"])
    _inverter(w, "o2", "out", "o1", s["buf2_p"], s["buf2_n"])


def _clamp(w: Sch, node: str, *, high: bool, width_um: float = 1) -> None:
    kind, rail, gate = ("pmos", "vdd", "eni") if high else ("nmos", "vss", "enb")
    w.fet(kind, f"XMoff_{node}", {"w": width_um * 1e-6, "l": 0.13e-6},
          node, gate, rail, rail)


def gen_enabled() -> None:
    """Integrate the enabled bias and #4 timing path into one netlist."""
    w = Sch()
    bias = {"vdd": (-100, -40), "vss": (-100, 40), "en": (-100, 0),
            "eni": (100, -60), "enb": (100, -20), "pbias": (100, 20), "nbias": (100, 60)}
    write_symbol("rcosc_bias", list(bias), bias, (-100, -80, 100, 80), DESIGN)
    w.cell("rcosc_bias", "XB", {pin: pin for pin in bias}, bias, 0, -250)
    w.cell("rcosc_cmp_n_en", "XCH", {"vdd": "vdd", "vss": "vss", "in": "cap", "ref": "vh",
           "nb": "nbias", "out": "oh", "eni": "eni"}, CELL_PINS["rcosc_cmp_n_en"], 400, -250)
    w.cell("rcosc_cmp_p_en", "XCL", {"vdd": "vdd", "vss": "vss", "in": "cap", "ref": "vl",
           "nbp": "pbias", "out": "ol", "eni": "eni", "enb": "enb"},
           CELL_PINS["rcosc_cmp_p_en"], 800, -250)
    # Open the bottom branch and reset all three ladder nodes high.
    _ladder(w, "vbot", SIZING["cdec_en"], SIZING["rdiv"], SIZING["rdiv"])
    w.fet("nmos", "XMfoot", SIZING["drv2_n"], "vbot", "eni", "vss", "vss")
    for node in ("vbot", "vl", "vh"):
        _clamp(w, node, high=True)
    _timing_and_drive(w, SIZING["rtim_en"])
    _clamp(w, "cap", high=False, width_um=4)
    _clamp(w, "n2", high=False)
    for i, (kind, pin) in enumerate((("ipin", "vdd"), ("iopin", "vss"), ("ipin", "en"),
                                     ("opin", "out"), ("iopin", "cap"))):
        w.pin(kind, pin, i * 200, -600)
    w.write(DESIGN / "rcosc_enabled.sch")
    pins = {"vdd": (-100, -40), "vss": (-100, 40), "en": (-100, 0),
            "out": (100, -40), "cap": (100, 40)}
    write_symbol("rcosc_enabled", list(pins), pins, (-100, -60, 100, 60), DESIGN)


def gen_core() -> None:
    w = Sch()
    # cells
    w.cell("rcosc_core_bias", "XB", {"vdd": "vdd", "vss": "vss", "nb": "nb", "nbp": "nbp"},
           CELL_PINS["rcosc_core_bias"], 0, 0)
    w.cell("rcosc_refdiv", "XR", {"vdd": "vdd", "vss": "vss", "vh": "vh", "vl": "vl"}, CELL_PINS["rcosc_refdiv"], 400, 0)
    w.cell("rcosc_cmp_n", "XCH", {"vdd": "vdd", "vss": "vss", "in": "cap", "ref": "vh", "nb": "nb", "out": "oh"},
           CELL_PINS["rcosc_cmp_n"], 0, 400)
    w.cell("rcosc_cmp_p", "XCL", {"vdd": "vdd", "vss": "vss", "in": "cap", "ref": "vl", "nbp": "nbp", "out": "ol"},
           CELL_PINS["rcosc_cmp_p"], 400, 400)
    # latch, drive, timing network, output buffer
    _timing_and_drive(w, SIZING["rtim"], ctim_length="ctim_l", rtim_tc=SIZING["rtim_tc"])
    # top pins
    w.pin("ipin", "vdd", -400, -600)
    w.pin("iopin", "vss", -200, -600)
    w.pin("opin", "out", 0, -600)
    w.pin("iopin", "cap", 200, -600)
    # xschem exports symbol defaults for nested cells. Its top-level block
    # export emits only the pins, so supply the same default there.
    default_length = u(SIZING["ctim"]["l"])
    w.lines.append('C {devices/code_shown.sym} -400 -800 0 0 {name=CTIM_DEFAULT '
                   f'only_toplevel=true value=".param ctim_l={default_length}"}}')
    w.write(DESIGN / "rcosc_core.sch")
    write_symbol("rcosc_core", list(CELL_PINS["rcosc_core"]), CELL_PINS["rcosc_core"],
                 CELL_BOX["rcosc_core"], DESIGN, parameter="ctim_l", default=default_length)


def main() -> None:
    CELLS.mkdir(exist_ok=True)
    gen_bias()
    gen_refdiv()
    gen_cmp("rcosc_cmp_n", "nmos", "h", "nb", inverter=True)
    gen_cmp("rcosc_cmp_p", "pmos", "l", "nbp", inverter=False)
    gen_core()
    gen_cmp("rcosc_cmp_n", "nmos", "h", "nb", inverter=True, enabled=True)
    gen_cmp("rcosc_cmp_p", "pmos", "l", "nbp", inverter=False, enabled=True)
    gen_enabled()
    print("wrote", CELLS, "and", DESIGN / "rcosc_core.sch")


if __name__ == "__main__":
    main()
