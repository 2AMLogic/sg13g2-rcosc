# design

xschem schematics on `sg13g2` and the netlists `klt netlist` makes from them.
`design/netlist.sh` regenerates both sets of netlists described below and
`design/netlist.sh --check` reports netlist drift.

The standalone core uses the four-pin `rcosc_core_bias`. The integrated
oscillator uses the seven-pin `rcosc_bias` for enable, startup and comparator bias.

## Oscillator core sheets

Everything for the core is generated:
`gen_rcosc.py` writes the five sheets (four cells under `cells/`, each with
its symbol, and the top sheet `rcosc_core.sch` with `rcosc_core.sym`) from
one sizing table, and `netlist.sh` netlists the top sheet through
`klt netlist --block` into the committed `rcosc_core.spice`.

```sh
python3 design/gen_rcosc.py     # rewrite the sheets after editing SIZING
./design/netlist.sh             # rewrite all committed netlists, core and #6
./design/netlist.sh --check     # non-zero if a committed netlist is stale
```

### Core (issue #4, decision record 0002)

A 555-type ratiometric RC relaxation core on `sg13_lv` devices. The
timing node `cap` charges toward VDD and discharges toward ground through
`R_tim` from a push-pull drive. Two comparators compare `cap` with the
`vh` and `vl` taps of a three-segment `rhigh` divider. A NAND latch holds
the direction and drives the timing resistor through two inverters.

The tap voltages are `3/4 VDD` and `1/4 VDD` (decision record 0011; record
0002 used `2/3` and `1/3`). Instantaneous switching at those ratios
gives an RC period of `2 R C ln 3`, independent of VDD. Both comparators have
a common-source second stage, and the bias is a peaking source whose mirrored
current is nearly flat against supply (record 0011, "Two-stage low comparator").
In the simulated core the comparator trip points move relative to the taps,
and each RC interval includes recovery from the previous overshoot or
undershoot. For the #4 sizing of record 0002, at tt, 27 °C, typical R and C
and 14.44 fF timing-node
parasitic, raising VDD from 1.08 to 1.32 V shortens the RC time from 58.29
to 55.04 ns. Direct latency accounts for 37% of the period change. The
sweep measures the combined effect of trip-point motion and recovery within
the RC interval. See decision record 0002 and `sim/core-period-split/`.

| Cell | Contents | Pins |
|---|---|---|
| `rcosc_core_bias` | `rppd` (0.5 x 80 um) into an NMOS peaking source: a 5u/0.5u device whose gate is at the top and whose drain (`nb`) is at the bottom of a second `rppd` (0.5 x 7 um); a 10u/0.5u NMOS copy feeds a 10u/0.5u PMOS diode (`nbp`) | `vdd vss nb nbp` |
| `rcosc_refdiv` | 1:2:1 `rhigh` ladder (0.5 um wide, 66 / 132 / 66 um) and a 2.4 pF `cap_cmim` (40 x 40 um) on each tap | `vdd vss vh vl` |
| `rcosc_cmp_n` | NMOS input pair 4/0.25, PMOS mirror load 2/0.5, NMOS tail 10/1, PMOS common-source second stage 2/0.5 on an NMOS sink 5/0.5, two inverters 1n/2p; the moving input is on the diode side | `vdd vss in ref nb out` |
| `rcosc_cmp_p` | PMOS input pair 4/0.25, NMOS mirror load 2/0.5, PMOS tail 10/1, NMOS common-source second stage 2/0.5 on a PMOS source 5/0.5, one inverter 1n/2p; the moving input is on the diode side | `vdd vss in ref nbp out` |
| `rcosc_core` | the four cells above, the NAND latch (2/1, 0.13 um), the drive (1u/2u then 8n/16p), `R_tim` `rppd` 0.5 x 46.5 um in series with `rsil` 0.5 x 37 um, `C_tim` `cap_cmim` 25.8 x 25.8 um (1.0 pF), the output buffer (2n/4p then 4n/8p) | `vdd vss out cap` |

The optional `ctim_l` instance parameter sets the length of the fixed MIM
on `cap`. Its default is 25.8 µm for standalone core measurements. The
trimmed bench uses `Xcore vdd 0 out vc rcosc_core ctim_l=9.5u` and wires
the trim bank's `vc` pin to the same timing node. This gives one fixed
MIM of about 370 fF at the typical capacitor corner (record 0010), in parallel with the
bank. See the [integrated trim runbook](../sim/trim-bank/README.md).

The `cap` pin is the timing node, brought out so the trim bank (issue #5)
and the testbenches can attach to it. The core has no ideal parts: the
timing-node parasitic allowance and the 20 fF pin load are testbench
elements.

Netlist `design/rcosc_core.spice` (sha256 `d6f2a5c9850a79bd7b43b2865a2260bb22df6442381f5ae0803aadb30fade023`):

```
XB  vdd vss nb nbp rcosc_core_bias
XR  vdd vss vh vl rcosc_refdiv
XCH vdd vss cap vh nb oh rcosc_cmp_n      high comparator: oh low when cap > vh
XCL vdd vss cap vl nbp ol rcosc_cmp_p     low comparator:  ol low when cap < vl
NAND latch: q = nand(ol, qb); qb = nand(oh, q)
drive: d1 = inv(q); drv = inv(d1)
XRt  drv rtm rppd
XRtc rtm cap rsil
XCt  cap vss cap_cmim
buffer: o1 = inv(q); out = inv(o1)
```

### Netlist provenance

`netlist.sh` passes `--relative-paths` (repository-relative `sch_path` /
`sym_path` comments) and `--pdk` / `--pdk-root` (a fixed PDK variant in the
provenance header), so the committed file does not depend on the checkout
location or on whether `$PDK` is exported. Earlier records cite sha256
`e99c15a3…`: the same circuit with earlier path comments and the internal
bias cell named `rcosc_bias`. Sizing lives in one place
(`SIZING` in `gen_rcosc.py`); the sheets, the symbol pin order and the
netlist are rebuilt together.

## Integrated oscillator

The comparator, divider and timing changes of decision record 0011 apply to
the standalone core only. `rcosc_enabled` keeps the earlier comparators,
divider and skewed high-comparator inverter.

`rcosc_enabled.sch` is the five-pin top sheet. Its generated netlist
`netlist/rcosc_enabled.spice` includes all three child cells. Instantiate
`Xosc vdd 0 en out cap rcosc_enabled` and attach the timing-node allowance
and output load to the two pins. The top, its clamped comparators, and the
standalone core share the device tables and drawing code in `gen_rcosc.py`.
Record 0006 gives the direct-output choice, R/C dimensions and test conditions.

With EN low, each node in the following table has a path to its declared
level. H and L denote VDD and VSS. Names are relative to `Xosc`, except
for its external pins. For each simulated point the startup bench compares
the long-disabled operating point and four samples after running, just before
re-enable, to these levels with the record's 0.1 × VDD tolerance.

| Nodes | Disabled level | Drive path |
|---|---|---|
| `en`, `eni`, `enb` | L, L, H | Input source and the two enable inverters |
| `nbias`, `pbias`, bias-cell `xb.rs` | L, H, L | Disable clamps on both diode nodes and the source resistor to VSS |
| `xb.st`, `xb.st_p` | L, H | NMOS disable clamp and weak always-on PMOS respectively |
| `vh`, `vl`, `vbot` | H, H, H | PMOS pull-ups charge both tap capacitors and the switched end of the ladder. The NMOS footer opens. |
| MIM internal plates `xxcdh.1`, `xxcdl.1`, `xxct.1` | H, H, L | Each plate connects through the PDK model’s 55 mΩ series resistance to its clamped schematic pin. |
| High comparator `xch.tn`, `xch.oa`, `xch.ob`, and `oh` | H, H, H, L | PMOS clamps and the inverting second stage |
| Low comparator `xcl.tp`, `xcl.ob`, and `ol` | L, L, H | NMOS tail and mirror-node clamps plus a PMOS output clamp |
| `q`, `qb`, NAND stack nodes `n1`, `n2` | L, H, L, L | Low `oh` resets the latch, `qb` grounds `n1`, and a dedicated NMOS discharges `n2`. |
| `d1`, `drv`, `cap` | H, L, L | Driver inverters, timing resistor to low `drv`, and direct discharge of the timing MIM and pin capacitance |
| `o1`, `out` | H, L | Two CMOS inverters drive the output load. |

The direct supply pins and grounded resistor bodies are tied to their rails.
The recording procedure and per-node evidence are under
[`sim/enable-startup/`](../sim/enable-startup/).

## Enable, startup and divider sheets (issue #6)

The earlier stand-in experiment used the following sheets and the divider.
The integrated oscillator reuses its enable and startup bias cell.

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

### Stand-in state while disabled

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

### Stand-in limits

- `EN` is asynchronous: disabling while the output is high cuts that pulse
  short.
- The core is a stand-in. Its frequency is not trimmed or centred on 16 MHz and
  its active current is not sized; #4 and #5 own both.
- The divide-by-two hides the core's duty cycle; with the #4 core the duty runs
  must be repeated.
