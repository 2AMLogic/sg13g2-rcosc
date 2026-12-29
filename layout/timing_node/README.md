# timing_node

One parasitic extraction of the oscillator's timing node (issue #4): the
two comparator input devices whose gates are the node, the drive
inverter's two switches, the timing resistor and the timing capacitor,
joined by the `cap` wiring. It is a hand-drawn cell (`make_timing_node.py`,
klayout.db, byte-reproducible), not DRC-clean and not the core's layout;
its purpose is the interconnect capacitance of the node.

| Item | Value |
|---|---|
| Input | `timing_node.gds`, sha256 `14218cb8c364f891126c9482bb59689b082020fcd8caf18d0285c2775e6ce9d7` (regenerate: `uvx --from "$KLT" python layout/make_timing_node.py layout/timing_node/timing_node.gds`) |
| Tool | klt 0.10.14 at the pinned commit (`layout/toolchain.json`, `06e558f0…`), `klt extract --deck sg13g2 --parasitics --parasitics-net cap --critical-net cap` |
| Deck | `sg13g2`, parasitic model revision 4 (deck's curated coefficients; no coefficient file) |
| Devices extracted | 2 nfet 4/0.5 and 8/0.13, 2 pfet 4/0.5 and 16/0.13, 1 `cap_cmim` 1.0026 pF (665.64 um²), 1 `rppd` 40.22 kOhm (78 x 0.5 um) |
| **`cap` net** | **C = 17.37 fF to substrate, R = 33.8 Ohm series** (14.4 fF on Metal1, 2.4 fF on Metal5, the rest on the other layers of the capacitor's stack). All four node devices (two gates, MIM top plate, resistor end) are terminals of `cap`; `sim/tests/` checks this |
| Output | `extract/timing_node.spice` (sha256 `573f4e9c…`), `extract/report.json` |

Re-extract (from the repository root, against the pinned install):

```sh
K="$(python3 -c 'import json; print(json.load(open("layout/toolchain.json"))["klt_install"])')"
(cd layout/timing_node/extract && uvx --from "$K" klt extract ../timing_node.gds --deck sg13g2 \
    --parasitics --parasitics-net cap --critical-net cap -o timing_node.spice --format json > report.json)
```

What the extraction replaces: the 150 fF testbench allowance on the
timing node (`sim/core-period-split/testbench/tb.json`, `cpar`) is replaced
by 17.37 fF; the period re-simulated with it is in
`sim/core-period-split/runs/`. Only the capacitance is substituted: the
series resistance is not in any simulation. An earlier extraction (15.31 fF)
had the MIM top plate disconnected by a 0.2 um gap in the TopMetal1 strip. The switch and comparator-input
capacitances are device-model terms and stay in the simulation; the
extracted junction areas (2 µm² for the 4 µm devices) are within 1.5x of
the model defaults. The trim bank (issue #5) is not drawn; its node
capacitance is a later extraction.

Extractor warnings on this cell, none affecting the `cap` figure: the
`vss` label sits on two unstrapped nets (the NMOS source and the MIM
bottom plate), the two PMOS bodies have no well tie, the MIM is written as
a fixed-value capacitor (no PDK corners), and the gates `d1` and the
diode nodes are single-terminal nets. All are consequences of drawing the
node and not the core.
