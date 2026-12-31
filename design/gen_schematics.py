#!/usr/bin/env python3
"""Draw the xschem schematics of the #6 circuits from one device table.

    python3 design/gen_schematics.py          # writes design/*.sch

The .sch files are the design source; netlist them with `klt netlist` (see
design/README.md). Every pin carries a net label, so there are no wires.
"""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
SYM = "sg13g2_pr"

N_PINS = [(20, -30), (-20, 0), (20, 30), (20, 0)]  # D G S B
P_PINS = [(20, 30), (-20, 0), (20, -30), (20, 0)]  # D G S B
TWO_PINS = [(0, -30), (0, 30)]

# trim bank: the unit MIM is 1.50 x 1.50 um (record 0010; 1.35 um in record 0005);
# 16 units per coarse block give 511 units on 46 thermometer lines, one switch
# per unit so that every trim node carries the same loading (record 0005)
BLOCK = 16
NFINE = BLOCK - 1
NCOARSE = 31
UNIT = "1.50u"
# control pins, in subcircuit port order; the benches drive the bank by these
COARSE_PINS = [f"tc{k}" for k in range(NCOARSE)]
FINE_PINS = [f"tf{j}" for j in range(NFINE)]
CONTROL_PINS = COARSE_PINS + FINE_PINS


def trim_units() -> list[tuple[str, str, str, str]]:
    """The bank's units as (capacitor, switch, trim node, control pin), in
    placement order: the coarse blocks, then the fine units. The benches take
    their per-node parasitics from this list."""
    coarse = [(f"CC{k}_{u}", f"MNC{k}_{u}", f"nc{k}_{u}", pin)
              for k, pin in enumerate(COARSE_PINS) for u in range(BLOCK)]
    fine = [(f"CF{j}", f"MNF{j}", f"nf{j}", pin) for j, pin in enumerate(FINE_PINS)]
    return coarse + fine


class Block:
    def __init__(self, name: str, ports: list[tuple[str, str]]):
        self.name = name
        self.ports = ports  # (direction, net), in subcircuit port order
        self.devices: list[tuple[str, str, list[str], dict]] = []

    def add(self, sym: str, name: str, nets: list[str], **props) -> None:
        self.devices.append((sym, name, nets, props))

    # --- primitives (d g s, bulk tied to the rail) ---
    def nmos(self, name, d, g, s, w, l="0.13u"):
        self.add("sg13_lv_nmos", name, [d, g, s, "vss"], w=w, l=l)

    def pmos(self, name, d, g, s, w, l="0.13u"):
        self.add("sg13_lv_pmos", name, [d, g, s, "vdd"], w=w, l=l)

    def res(self, name, p, m, l, w="0.5u"):
        self.add("rppd", name, [p, m], w=w, l=l, body="vss")

    # --- static logic ---
    def inv(self, n, a, y, wp="1u", wn="0.5u"):
        self.pmos(f"MP{n}", y, a, "vdd", wp)
        self.nmos(f"MN{n}", y, a, "vss", wn)

    def nand(self, n, inputs, y, wp="1u", wn="1u"):
        low = "vss"
        for i, a in enumerate(reversed(inputs)):
            high = y if i == len(inputs) - 1 else f"{n.lower()}_s{i}"
            self.pmos(f"MP{n}_{i}", y, a, "vdd", wp)
            self.nmos(f"MN{n}_{i}", high, a, low, wn)
            low = high

    def nor(self, n, inputs, y, wp="2u", wn="0.5u"):
        high = "vdd"
        for i, a in enumerate(inputs):
            low = y if i == len(inputs) - 1 else f"{n.lower()}_s{i}"
            self.pmos(f"MP{n}_{i}", low, a, high, wp)
            self.nmos(f"MN{n}_{i}", y, a, "vss", wn)
            high = low

    def tgate(self, n, a, b, on_h, on_l):
        self.nmos(f"MN{n}", a, on_h, b, "0.5u")
        self.pmos(f"MP{n}", a, on_l, b, "1u")


def bias() -> Block:
    b = Block("rcosc_bias", [("io", "vdd"), ("io", "vss"), ("in", "en"),
                             ("out", "eni"), ("out", "enb"),
                             ("out", "pbias"), ("out", "nbias")])
    b.inv("EN1", "en", "enb")
    b.inv("EN2", "enb", "eni", wp="2u", wn="1u")
    # beta multiplier: ratio 4, source resistor
    b.pmos("MP1", "pbias", "pbias", "vdd", "4u", "0.5u")
    b.pmos("MP2", "nbias", "pbias", "vdd", "4u", "0.5u")
    b.nmos("MN1", "nbias", "nbias", "vss", "2u", "0.5u")
    b.nmos("MN2", "pbias", "nbias", "rs", "8u", "0.5u")
    b.res("RS", "rs", "vss", l="36u", w="1u")
    # disable clamps
    b.pmos("MPOFF", "pbias", "eni", "vdd", "2u")
    b.nmos("MNOFF", "nbias", "enb", "vss", "2u")
    # startup: a weak pull-up raises st until the NMOS branch carries current
    b.pmos("MPST2", "st_p", "vss", "vdd", "0.3u", "10u")
    b.pmos("MPST1", "st", "enb", "st_p", "1u")
    b.nmos("MNDET", "st", "nbias", "vss", "5u", "0.5u")
    b.nmos("MNSTOFF", "st", "enb", "vss", "1u")
    b.nmos("MNINJ", "pbias", "st", "vss", "1u", "0.5u")
    return b


def core() -> Block:
    """Stand-in core: RC relaxation between two divider taps (not the #4 core)."""
    b = Block("rcosc_standin_core", [("io", "vdd"), ("io", "vss"), ("in", "eni"),
                                     ("in", "enb"), ("in", "pbias"),
                                     ("in", "nbias"), ("io", "vc"), ("out", "clk")])
    # threshold divider, switched off when disabled
    b.pmos("MPDIV", "vtop", "enb", "vdd", "20u")
    b.res("RD1", "vtop", "vh", l="60u")
    b.res("RD2", "vh", "vl", l="60u")
    b.res("RD3", "vl", "vss", l="60u")
    # upper comparator, NMOS inputs: x_h low when vc > vh
    b.nmos("MNTH", "tail_h", "nbias", "vss", "8u", "0.5u")
    b.nmos("MN1H", "a_h", "vc", "tail_h", "6u", "0.2u")
    b.nmos("MN2H", "o_h", "vh", "tail_h", "6u", "0.2u")
    b.pmos("MP1H", "a_h", "a_h", "vdd", "4u", "0.2u")
    b.pmos("MP2H", "o_h", "a_h", "vdd", "4u", "0.2u")
    b.pmos("MP3H", "x_h", "o_h", "vdd", "4u", "0.13u")
    b.nmos("MN3H", "x_h", "nbias", "vss", "4u", "0.5u")
    # lower comparator, PMOS inputs: x_l high when vc < vl
    b.pmos("MPTL", "tail_l", "pbias", "vdd", "16u", "0.5u")
    b.pmos("MP1L", "a_l", "vc", "tail_l", "16u", "0.2u")
    b.pmos("MP2L", "o_l", "vl", "tail_l", "16u", "0.2u")
    b.nmos("MN1L", "a_l", "a_l", "vss", "2u", "0.2u")
    b.nmos("MN2L", "o_l", "a_l", "vss", "2u", "0.2u")
    b.nmos("MN3L", "x_l", "o_l", "vss", "2u", "0.13u")
    b.pmos("MP3L", "x_l", "pbias", "vdd", "8u", "0.5u")
    # disable clamps on every comparator node
    b.pmos("MPKAH", "a_h", "eni", "vdd", "1u")
    b.pmos("MPKOH", "o_h", "eni", "vdd", "1u")
    b.nmos("MNKTH", "tail_h", "enb", "vss", "1u")
    b.pmos("MPKXH", "x_h", "eni", "vdd", "1u")
    b.nmos("MNKAL", "a_l", "enb", "vss", "1u")
    b.nmos("MNKOL", "o_l", "enb", "vss", "1u")
    b.nmos("MNKTL", "tail_l", "enb", "vss", "1u")
    b.pmos("MPKXL", "x_l", "eni", "vdd", "1u")
    # SR latch; q = 1 means "charge"
    b.inv("XL", "x_l", "lob")
    b.inv("LO", "lob", "lo")
    b.nor("R", ["x_h", "enb"], "rst", wp="3u", wn="1u")
    b.nor("Q", ["rst", "qb"], "q", wp="3u", wn="1u")
    b.nor("QB", ["lo", "enb", "q"], "qb", wp="4u", wn="1u")
    # timing driver and RC
    b.nand("D", ["q", "eni"], "db", wp="2u", wn="2u")
    b.inv("DRV", "db", "d", wp="16u", wn="8u")
    b.res("RT", "d", "vc", l="62u")
    b.add("cap_cmim", "CT", ["vc", "vss"], w="18u", l="18u")
    b.nmos("MNDIS", "vc", "enb", "vss", "4u")
    # clock to the divider
    b.inv("CK", "db", "clk", wp="4u", wn="2u")
    return b


def divider() -> Block:
    b = Block("rcosc_div2", [("io", "vdd"), ("io", "vss"), ("in", "eni"),
                             ("in", "enb"), ("in", "clk"), ("out", "out")])
    b.inv("CKB", "clk", "clkb")
    b.inv("CKP", "clkb", "clkp")
    # master: transparent while clk is low
    b.tgate("T1", "qb", "m1", "clkb", "clkp")
    b.nor("M", ["m1", "enb"], "m2")
    b.inv("MFB", "m2", "mfb")
    b.tgate("T2", "mfb", "m1", "clkp", "clkb")
    # slave: transparent while clk is high; reset forces q = 0
    b.tgate("T3", "m2", "s1", "clkp", "clkb")
    b.nor("S", ["s1", "enb"], "q")
    b.inv("QB", "q", "qb")
    b.tgate("T4", "qb_fb", "s1", "clkb", "clkp")
    b.inv("SFB", "q", "qb_fb")
    # output gate and driver
    b.nand("O", ["q", "eni"], "y", wp="2u", wn="2u")
    b.inv("OUT", "y", "out", wp="4u", wn="2u")
    return b


def trim() -> Block:
    """Trim bank (#5): 511 unit cells, thermometer-coded, switched to ground by
    NMOS. 15 fine units (one each) and 31 coarse blocks of 16 units. Every
    unit is the same cell (one MIM, its own trim node, its own switch); a
    block's 16 switches share one gate line, so a block steps by exactly 16
    fine steps whatever loads a trim node. Code N closes the first N units:
    fine unit j at N % 16 > j, block k at N // 16 > k. More code is more
    timing capacitance, so a lower frequency."""
    ports = [("io", "vc"), ("io", "vss")]
    ports += [("in", pin) for pin in CONTROL_PINS]
    b = Block("rcosc_trim", ports)
    for cap, switch, node, pin in trim_units():
        b.add("cap_cmim", cap, ["vc", node], w=UNIT, l=UNIT)
        b.nmos(switch, node, pin, "vss", "0.5u")
    return b


def render(block: Block) -> str:
    lines = ["v {xschem version=3.4.8RC file_version=1.3}",
             "G {}", "K {}", "V {}", "S {}", "E {}"]
    label = 0

    def pin(x, y, net):
        nonlocal label
        label += 1
        lines.append(f"C {{devices/lab_pin.sym}} {x} {y} 0 0 {{name=l{label} lab={net}}}")

    kinds = {"io": "iopin", "in": "ipin", "out": "opin"}
    for i, (direction, net) in enumerate(block.ports):
        lines.append(f"C {{devices/{kinds[direction]}.sym}} -200 {i * 40} 0 0 "
                     f"{{name=p{i} lab={net}}}")
    for i, (sym, name, nets, props) in enumerate(block.devices):
        x, y = (i % 8) * 200, (i // 8) * 160
        if sym.endswith("mos"):
            offsets = N_PINS if sym.endswith("nmos") else P_PINS
            attrs = [f"l={props['l']}", f"w={props['w']}", "ng=1", "m=1"]
        elif sym == "rppd":
            offsets = TWO_PINS
            attrs = [f"w={props['w']}", f"l={props['l']}", f"body={props['body']}",
                     "b=0", "m=1"]
        else:
            offsets = TWO_PINS
            attrs = [f"w={props['w']}", f"l={props['l']}", "m=1"]
        body = "\n".join([f"name={name}", *attrs, f"model={sym}", "spiceprefix=X"])
        lines.append(f"C {{{SYM}/{sym}.sym}} {x} {y} 0 0 {{{body}\n}}")
        for (dx, dy), net in zip(offsets, nets):
            pin(x + dx, y + dy, net)
    return "\n".join(lines) + "\n"


BLOCKS = (bias, core, divider, trim)

if __name__ == "__main__":
    for make in BLOCKS:
        block = make()
        (HERE / f"{block.name}.sch").write_text(render(block), encoding="utf-8")
        print(f"design/{block.name}.sch: {len(block.devices)} devices")
