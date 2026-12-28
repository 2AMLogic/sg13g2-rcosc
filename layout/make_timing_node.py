#!/usr/bin/env python3
"""Draw layout/timing_node.gds: the timing node of the rcosc core and what
hangs on it, for one parasitic extraction (issue #4).

    uvx --from "$KLT" python layout/make_timing_node.py layout/timing_node.gds

Contents (sg13g2 layer numbers, dbu 1 nm), all drawn by hand with
klayout.db -- no PDK pcells, no DRC clean-up:

  * the two comparator input devices whose gates are the timing node:
    sg13_lv_nmos 4.0/0.5 (XMh2) and sg13_lv_pmos 4.0/0.5 (XMl2), one
    finger each;
  * the drive inverter's two switches, sg13_lv_pmos 16/0.13 (XMd2p) and
    sg13_lv_nmos 8/0.13 (XMd2n), whose drains are the `drv` node;
  * the timing resistor rppd 0.5 x 78 um as one straight salicide-blocked
    p+ poly strip from `drv` to `cap` (PolyRes body with EXTBlock, pSD and
    SalBlock, GatPoly only at the two abutting heads, as the deck's rppd
    recognition requires);
  * the timing capacitor cap_cmim 25.8 x 25.8 um: Metal5 bottom plate on
    `vss`, MIM marker, Vmim, TopMetal1 top-plate strip brought down to
    Metal1 through the full via stack;
  * the `cap` wiring on Metal1 joining the resistor end, the two gates
    and the capacitor top plate.

Labels on Metal1 name the nets (`cap`, `drv`, `vss`, and the other
terminals) so `klt extract --parasitics --parasitics-net cap` reports the
interconnect capacitance of the timing node. The file is byte-reproducible
(no timestamps).
"""

from __future__ import annotations

import sys

import klayout.db as db

# sg13g2 layers (layer, datatype)
ACTIV, GATE, NSD, PSD, CONT = (1, 0), (5, 0), (7, 0), (14, 0), (6, 0)
NWELL, SALBLOCK, EXTBLOCK, POLYRES = (31, 0), (28, 0), (111, 0), (128, 0)
M1PIN = (8, 25)  # Metal1 pin-label layer this deck scans for names
M1, V1, M2, V2, M3, V3, M4, V4, M5 = (8, 0), (19, 0), (10, 0), (29, 0), (30, 0), (49, 0), (50, 0), (66, 0), (67, 0)
MIM, VMIM, TV1, TM1 = (36, 0), (129, 0), (125, 0), (126, 0)


class L:
    def __init__(self) -> None:
        self.ly = db.Layout()
        self.ly.dbu = 0.001
        self.top = self.ly.create_cell("timing_node")
        self.n = 0

    def box(self, layer, x0, y0, x1, y1):
        self.top.shapes(self.ly.layer(*layer)).insert(db.Box(int(x0 * 1000), int(y0 * 1000), int(x1 * 1000), int(y1 * 1000)))

    def conts(self, layer, x0, y0, x1, y1, size, pitch):
        """A grid of square cuts covering [x0,x1]x[y0,y1] with `size` and `pitch`."""
        x = x0
        while x + size <= x1 + 1e-9:
            y = y0
            while y + size <= y1 + 1e-9:
                self.box(layer, x, y, x + size, y + size)
                y += pitch
            x += pitch

    def label(self, layer, text, x, y):
        self.top.shapes(self.ly.layer(*layer)).insert(db.Text(text, db.Vector(int(x * 1000), int(y * 1000))))

    def name(self, text, x, y):
        """A net name: a label on Metal1 (drawing) and on the Metal1 pin layer."""
        self.label(M1, text, x, y)
        self.label(M1PIN, text, x, y)

    def mos(self, x0, y0, w, l, pmos, net_s, net_d, net_g, gate_left=True):
        """One-finger MOS: Active strip of width w (x) and height l + 2*0.5 (y),
        horizontal gate, source below, drain above. Returns gate pad (x, y)."""
        h = l + 1.0
        if pmos:
            self.box(NWELL, x0 - 0.6, y0 - 0.6, x0 + w + 0.6, y0 + h + 0.6)
        self.box(ACTIV, x0, y0, x0 + w, y0 + h)
        self.box(PSD if pmos else NSD, x0, y0, x0 + w, y0 + h)
        # gate: over the active plus 0.25 each side; pad at the left end
        gy0, gy1 = y0 + 0.5, y0 + 0.5 + l
        gx0 = x0 - 1.3 if gate_left else x0 - 0.25
        self.box(GATE, gx0, gy0, x0 + w + 0.25, gy1)
        self.box(GATE, gx0, gy0 - 0.1, gx0 + 0.7, gy1 + 0.1)  # pad for the gate contact
        self.box(CONT, gx0 + 0.2, (gy0 + gy1) / 2 - 0.1, gx0 + 0.4, (gy0 + gy1) / 2 + 0.1)
        # source/drain contacts and Metal1
        for (a, b, net) in ((y0 + 0.08, y0 + 0.42, net_s), (y0 + 0.58 + l, y0 + 0.92 + l, net_d)):
            self.conts(CONT, x0 + 0.1, a, x0 + w - 0.1, b, 0.19, 0.4)
            self.box(M1, x0 - 0.05, a - 0.1, x0 + w + 0.05, b + 0.1)
            self.name(net, x0 + 0.1, (a + b) / 2)
        self.box(M1, gx0 + 0.1, gy0 - 0.05, gx0 + 0.5, gy1 + 0.05)
        self.name(net_g, gx0 + 0.3, gy1 + 0.15)
        return (gx0 + 0.3, (gy0 + gy1) / 2)

    def resistor(self, x0, y0, w, length, net_top, net_bot):
        """rppd: p+ poly under salicide block, vertical strip.

        The deck's rppd recognition (`topology="abutting_heads"`): the body
        is the PolyRes marker (128/0) carrying pSD, SalBlock and EXTBlock;
        GatPoly is drawn only at the two abutting end heads, where the
        poly contacts sit. No Activ, no nSD."""
        self.box(POLYRES, x0, y0, x0 + w, y0 + length)
        self.box(PSD, x0, y0, x0 + w, y0 + length)
        self.box(SALBLOCK, x0 - 0.2, y0 - 0.2, x0 + w + 0.2, y0 + length + 0.2)
        self.box(EXTBLOCK, x0, y0, x0 + w, y0 + length)
        for (y, net) in ((y0 - 0.3, net_bot), (y0 + length, net_top)):
            self.box(GATE, x0 - 0.15, y, x0 + w + 0.15, y + 0.3)
            self.box(SALBLOCK, x0 - 0.2, y - 0.1, x0 + w + 0.2, y + 0.4)
            self.conts(CONT, x0, y + 0.02, x0 + w, y + 0.28, 0.19, 0.26)
            self.box(M1, x0 - 0.1, y - 0.1, x0 + w + 0.1, y + 0.4)
            self.label(M1PIN, net, x0 + w / 2, y + 0.15)

    def via_stack(self, x, y, layers, size, pitch):
        """Vertical via stack: [(via), (metal)] from Metal1 upward; pads on each metal."""
        half = max(0.45, size * 1.5)
        for i, (via, metal) in enumerate(layers):
            self.box(via, x - size / 2, y - size / 2, x + size / 2, y + size / 2)
            self.box(metal, x - half, y - half, x + half, y + half)

    def mim(self, x0, y0, s, net_top, net_bot):
        """cap_cmim s x s um: Metal5 bottom plate (net_bot), MIM marker, Vmim cuts,
        TopMetal1 top strip (net_top) led out of the plate area."""
        self.box(M5, x0, y0, x0 + s, y0 + s)
        self.box(MIM, x0, y0, x0 + s, y0 + s)
        # Vmim cuts in a column near the right edge, on TopMetal1 strip
        tx = x0 + s - 1.2
        self.box(TM1, tx, y0 + 0.2, tx + 1.0, y0 + s - 0.2)
        yy = y0 + 0.5
        while yy + 0.5 <= y0 + s - 0.5:
            self.box(VMIM, tx + 0.25, yy, tx + 0.75, yy + 0.5)
            yy += 1.0
        # bottom-plate tab below the plate and its via stack down to Metal1
        self.box(M5, x0 + 0.5, y0 - 1.6, x0 + 2.0, y0)
        self.via_stack(x0 + 1.25, y0 - 1.0, [(V4, M4), (V3, M3), (V2, M2), (V1, M1)], 0.26, 0.5)
        self.box(M1, x0 + 0.8, y0 - 1.45, x0 + 1.7, y0 - 0.55)
        self.name(net_bot, x0 + 1.25, y0 - 1.0)
        # top-plate strip led down past the plate, TopVia1 to Metal5, stack down to Metal1
        self.box(TM1, tx, y0 - 3.2, tx + 1.0, y0 + 0.5)  # overlaps the plate strip
        self.box(TV1, tx + 0.2, y0 - 2.9, tx + 0.8, y0 - 2.3)
        self.box(M5, tx - 0.4, y0 - 3.4, tx + 1.4, y0 - 1.8)
        self.via_stack(tx + 0.5, y0 - 2.6, [(V4, M4), (V3, M3), (V2, M2), (V1, M1)], 0.26, 0.5)
        self.box(M1, tx + 0.05, y0 - 3.05, tx + 0.95, y0 - 2.15)
        self.name(net_top, tx + 0.5, y0 - 2.6)
        return (tx + 0.5, y0 - 2.6)  # Metal1 landing of the top plate

    def write(self, path):
        opts = db.SaveLayoutOptions()
        opts.gds2_write_timestamps = False
        self.ly.write(path, opts)


def main() -> int:
    out = sys.argv[1]
    L_ = L()
    # comparator input devices: NMOS 4/0.5 (gate = cap), PMOS 4/0.5 below it
    g_n = L_.mos(0.0, 0.0, 4.0, 0.5, False, "tn", "ob", "cap")
    g_p = L_.mos(0.0, -3.2, 4.0, 0.5, True, "tp", "ob2", "cap")
    # drive inverter switches: NMOS 8/0.13 (drain drv above), PMOS 16/0.13 (drain drv below)
    L_.mos(6.0, 0.0, 8.0, 0.13, False, "vss", "drv", "d1")
    L_.mos(6.0, 3.5, 16.0, 0.13, True, "vdd", "drv", "d1")
    # resistor from drv (bottom) up to cap (top), right of the switches
    rx, ry, rl = 24.0, 2.0, 78.0
    L_.resistor(rx, ry, 0.5, rl, "cap", "drv")
    # MIM capacitor to the right of the resistor top
    cx, cy, cs = 30.0, 68.0, 25.8
    top = L_.mim(cx, cy, cs, "cap", "vss")
    # cap wiring on Metal1: gate pads -> trunk at y = -4.0 -> up at x = 26.5 -> resistor top -> MIM top
    L_.box(M1, -0.9, -4.2, 26.9, -3.7)                        # trunk
    L_.box(M1, g_n[0] - 0.2, -4.0, g_n[0] + 0.2, g_n[1])      # up to the NMOS gate pad
    L_.box(M1, g_p[0] - 0.2, g_p[1], g_p[0] + 0.2, -4.0)      # PMOS gate pad to trunk
    L_.box(M1, 26.4, -4.0, 26.9, ry + rl + 0.5)               # vertical run
    L_.box(M1, rx, ry + rl - 0.05, 26.9, ry + rl + 0.4)       # into the resistor top pad
    L_.box(M1, 26.4, top[1] - 0.25, top[0] + 0.5, top[1] + 0.25)  # branch to the MIM top landing
    L_.name("cap", 10.0, -3.95)
    L_.name("vss", 10.0, 0.25)
    # drv wiring: NMOS drain (top strip) right to x = 22.8, up past the PMOS,
    # across to the resistor bottom pad. It stays clear of the vdd (PMOS bottom)
    # and vss (NMOS bottom) strips.
    L_.box(M1, 14.0, 0.75, 22.8, 1.05)
    L_.box(M1, 22.5, 0.75, 22.8, 4.55)
    L_.box(M1, 22.0, 4.25, 22.8, 4.55)
    L_.box(M1, 22.5, 1.95, rx + 0.5, 2.25)
    L_.name("drv", 18.0, 0.9)
    L_.name("vdd", 10.0, 3.75)
    L_.write(out)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
