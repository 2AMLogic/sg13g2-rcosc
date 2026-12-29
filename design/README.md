# design

xschem schematics on `sg13g2` and the netlists `klt netlist` makes from them.

| Schematic | Contents |
|---|---|
| `rcosc_bias.sch` | `EN` input inverters, beta-multiplier current source, its startup circuit, disable clamps |
| `rcosc_standin_core.sch` | **Stand-in core** until #4 has one: RC relaxation between two divider taps, two comparators, SR latch |
| `rcosc_div2.sch` | Divide-by-two (transmission-gate flip-flop with reset), output gate and driver |
| `rcosc_trim.sch` | Trim bank (#5): 511 unit cells (MIM, trim node, NMOS switch) on 46 thermometer lines, 15 fine and 31 blocks of 16; see `spec/decision-records/0005-trim-bank.md` |

The `.sch` files are drawn by `gen_schematics.py` from one device table (every
pin carries a net label, there are no wires). Change the table, then run
`design/netlist.sh`; `design/netlist.sh --check` reports netlist drift.

The core's interface to the rest is `eni enb pbias nbias` in and `vc clk` out.
The 50 fF parasitic allowance on `vc` is in the simulation deck, not in the
schematic.

## State while disabled

Every node or element that can hold state with `EN` low. 1 means VDD, 0 means
ground; `xb`, `xc`, `xd` are the bias, core and divider instances. The evidence
for each level is the state check in the records under
[`../sim/enable-startup/`](../sim/enable-startup/): every node here is sampled
in the long-disabled operating point and at the end of four 20 ns disables, at
all 45 points. Internal nodes of series transistor stacks in the logic gates
have no feedback and are not listed.

| Block | Node: disabled level | What drives it |
|---|---|---|
| bias | `enb` 1, `eni` 0, `pbias` 1, `nbias` 0, `xb.rs` 0, `xb.st` 0, `xb.st_p` 1 | `eni`/`enb` from the input inverters; `MPOFF`, `MNOFF` clamp the diode nodes; `RS` ties `rs`; `MNSTOFF` holds `st`; `MPST2` holds `st_p` |
| core timing | `vc` 0, `xc.vtop` 0, `xc.vh` 0, `xc.vl` 0 | `MNDIS` discharges `vc` (also through `RT` to the low driver); `MPDIV` opens and `RD1..3` pull the taps down |
| comparators | `xc.tail_h` 0, `xc.a_h` 1, `xc.o_h` 1, `xc.x_h` 1, `xc.tail_l` 0, `xc.a_l` 0, `xc.o_l` 0, `xc.x_l` 1 | one clamp device per node (`MPK*`, `MNK*`) |
| latch and driver | `xc.lob` 0, `xc.lo` 1, `xc.rst` 0, `xc.q` 1, `xc.qb` 0, `xc.db` 1, `xc.d` 0, `clk` 0 | `enb` forces the set input, `x_h` clamp and `enb` hold reset low; `eni` gates the driver |
| divider | `xd.clkb` 1, `xd.clkp` 0, `xd.m1` 1, `xd.m2` 0, `xd.mfb` 1, `xd.s1` 1, `xd.q` 0, `xd.qb` 1, `xd.qb_fb` 1, `xd.y` 1, `out` 0 | `enb` resets both NOR stages; `clk` is low so the master is transparent; `eni` gates the output |

## Known limits

- `EN` is asynchronous: disabling while the output is high cuts that pulse
  short.
- The core is a stand-in. Its frequency is not trimmed or centred on 16 MHz and
  its active current is not sized; #4 and #5 own both.
- The divide-by-two hides the core's duty cycle; with the #4 core the duty runs
  must be repeated.
