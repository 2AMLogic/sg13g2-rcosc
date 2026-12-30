#!/usr/bin/env python3
"""Generate the xschem schematics of the rcosc core (issue #4).

The schematic is written rather than drawn because it is regular: every
device pin carries a `devices/lab_pin.sym` label at the pin's own
coordinate, so no wire routing is needed and the netlist is exactly the
net table below. Five sheets are written under design/cells/ (four
cells, each with its symbol) and the core top sheet design/rcosc_core.sch
(+ symbol). Re-run after changing SIZING and commit the schematics with
the netlist:

    python3 design/gen_rcosc.py && ./design/netlist.sh

Everything the core instantiates is an `sg13g2_pr` primitive:
sg13_lv_nmos, sg13_lv_pmos, rppd, rhigh and cap_cmim. There are no
behavioural sources, ideal switches or ideal capacitors in the core; the
timing-node parasitic allowance is a testbench element (sim/), never a
schematic one.

Hierarchy (see design/README.md for the net table):
    rcosc_core_bias R into an NMOS diode, PMOS diode fed by an NMOS copy
    rcosc_refdiv   three equal rhigh segments: vh = 2/3 vdd, vl = 1/3 vdd
    rcosc_cmp_n    NMOS-input pair, PMOS mirror load, inverter (high threshold)
    rcosc_cmp_p    PMOS-input pair, NMOS mirror load, first stage only (low)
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
    "cap_cmim": {"c0": (0, -30), "c1": (0, 30)},
}
SYMBOL = {k: f"sg13g2_pr/{k}.sym" for k in PINS}
SYMBOL["nmos"] = "sg13g2_pr/sg13_lv_nmos.sym"
SYMBOL["pmos"] = "sg13g2_pr/sg13_lv_pmos.sym"

#: Sizing (m). One table, read by the schematic generator and quoted by
#: the decision record.
SIZING = {
    # bias: 10 uA at 1.2 V nominal through a 10u/0.5u diode
    "rb": {"w": 0.5e-6, "l": 170e-6},          # rppd, 88.4 kOhm
    "mnb": {"w": 10e-6, "l": 0.5e-6},          # NMOS diode (tail bias nb)
    "mnp": {"w": 10e-6, "l": 0.5e-6},          # NMOS copy into the PMOS diode
    "mpb": {"w": 10e-6, "l": 0.5e-6},          # PMOS diode (tail bias nbp)
    # reference divider: three equal rhigh segments, 1.7 uA
    "rdiv": {"w": 0.5e-6, "l": 88e-6},         # rhigh, 239 kOhm each
    "cdec": {"w": 40e-6, "l": 40e-6},          # cap_cmim, 2.4 pF on each tap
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
    # timing network: R_tim 39.8 kOhm (rppd 78u/0.5u), C_tim 1.0 pF MIM
    "rtim": {"w": 0.5e-6, "l": 78e-6},         # rppd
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
                 parameter: str = "", default: str = "") -> None:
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
    (CELLS / f"{cell}.sym").write_text("\n".join(lines) + "\n")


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


def gen_bias() -> None:
    s = SIZING
    w = Sch()
    w.res("rppd", "XRb", s["rb"], "vdd", "nb")
    w.fet("nmos", "XMnb", s["mnb"], "nb", "nb", "vss", "vss")
    w.fet("nmos", "XMnp", s["mnp"], "nbp", "nb", "vss", "vss")
    w.fet("pmos", "XMpb", s["mpb"], "nbp", "nbp", "vdd", "vdd")
    w.pin("ipin", "vdd", 0, -400)
    w.pin("opin", "nb", 200, -400)
    w.pin("opin", "nbp", 400, -400)
    w.pin("iopin", "vss", 600, -400)
    w.write(CELLS / "rcosc_core_bias.sch")
    write_symbol("rcosc_core_bias", ["vdd", "vss", "nb", "nbp"],
                 CELL_PINS["rcosc_core_bias"], CELL_BOX["rcosc_core_bias"])


def gen_refdiv() -> None:
    s = SIZING
    w = Sch()
    w.res("rhigh", "XR1", s["rdiv"], "vdd", "vh")
    w.res("rhigh", "XR2", s["rdiv"], "vh", "vl")
    w.res("rhigh", "XR3", s["rdiv"], "vl", "vss")
    w.cap("XCdh", s["cdec"], "vh", "vss")
    w.cap("XCdl", s["cdec"], "vl", "vss")
    w.pin("ipin", "vdd", 0, -400)
    w.pin("opin", "vh", 200, -400)
    w.pin("opin", "vl", 400, -400)
    w.pin("iopin", "vss", 600, -400)
    w.write(CELLS / "rcosc_refdiv.sch")
    write_symbol("rcosc_refdiv", ["vdd", "vss", "vh", "vl"], CELL_PINS["rcosc_refdiv"], CELL_BOX["rcosc_refdiv"])


def _pair(w: Sch, kind: str, s: dict, pre: str, inp: str, ref: str, bias: str,
          vdd: str, vss: str, inverter: bool) -> None:
    """A mirror-loaded pair with the moving input on the diode side.

    NMOS pair (kind nmos): sources at `tn`, tail NMOS to vss gated by `bias`
    (nb), PMOS mirror load to vdd. PMOS pair: the complement. `inp` drives
    the diode-side device, `ref` the output-side one; `oa` is the
    first-stage output and `out` the inverter's output when `inverter` is
    set, else `oa` itself.
    """
    # With the inverter the pair's output is the internal node `oa`; without
    # it the pair drives the cell pin `out` directly.
    oa = "oa" if inverter else "out"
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
    if inverter:
        w.fet("pmos", f"XM{pre}6", s["inv_p"], "out", "oa", vdd, vdd)
        w.fet("nmos", f"XM{pre}7", s["inv_n"], "out", "oa", vss, vss)


def gen_cmp(cell: str, kind: str, pre: str, bias: str, inverter: bool) -> None:
    s = SIZING
    w = Sch()
    _pair(w, kind, s, pre, "in", "ref", bias, "vdd", "vss", inverter)
    w.pin("ipin", "vdd", 0, -400)
    w.pin("ipin", "in", 200, -400)
    w.pin("ipin", "ref", 400, -400)
    w.pin("ipin", bias, 600, -400)
    w.pin("opin", "out", 800, -400)
    w.pin("iopin", "vss", 1000, -400)
    w.write(CELLS / f"{cell}.sch")
    write_symbol(cell, ["vdd", "vss", "in", "ref", bias, "out"], CELL_PINS[cell], CELL_BOX[cell])


def _nand_latch(w: Sch) -> None:
    """Cross-coupled NAND latch: q = nand(ol, qb); qb = nand(oh, q).

    `ol` is the low comparator's first-stage output (low when cap < vl:
    active-low set, driving the NAND's PMOS directly); `oh` is the high
    comparator's inverter output (low when cap > vh: active-low reset).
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


def gen_core() -> None:
    s = SIZING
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
    _nand_latch(w)
    _inverter(w, "d1", "d1", "q", s["drv1_p"], s["drv1_n"])
    _inverter(w, "d2", "drv", "d1", s["drv2_p"], s["drv2_n"])
    w.res("rppd", "XRt", s["rtim"], "drv", "cap")
    w.cap("XCt", s["ctim"], "cap", "vss", length="ctim_l")
    _inverter(w, "o1", "o1", "q", s["buf1_p"], s["buf1_n"])
    _inverter(w, "o2", "out", "o1", s["buf2_p"], s["buf2_n"])
    # top pins
    w.pin("ipin", "vdd", -400, -600)
    w.pin("iopin", "vss", -200, -600)
    w.pin("opin", "out", 0, -600)
    w.pin("iopin", "cap", 200, -600)
    # xschem exports symbol defaults for nested cells. Its top-level block
    # export emits only the pins, so supply the same default there.
    w.lines.append('C {devices/code_shown.sym} -400 -800 0 0 {name=CTIM_DEFAULT '
                   f'only_toplevel=true value=".param ctim_l={u(s["ctim"]["l"])}"}}')
    w.write(DESIGN / "rcosc_core.sch")
    write_symbol("rcosc_core", ["vdd", "vss", "out", "cap"], CELL_PINS["rcosc_core"], CELL_BOX["rcosc_core"],
                 parameter="ctim_l", default=u(s["ctim"]["l"]))
    # the top symbol lives beside its sheet, not under cells/
    (DESIGN / "rcosc_core.sym").write_text((CELLS / "rcosc_core.sym").read_text())
    (CELLS / "rcosc_core.sym").unlink()


def main() -> None:
    CELLS.mkdir(exist_ok=True)
    gen_bias()
    gen_refdiv()
    gen_cmp("rcosc_cmp_n", "nmos", "h", "nb", inverter=True)
    gen_cmp("rcosc_cmp_p", "pmos", "l", "nbp", inverter=False)
    gen_core()
    print("wrote", CELLS, "and", DESIGN / "rcosc_core.sch")


if __name__ == "__main__":
    main()
