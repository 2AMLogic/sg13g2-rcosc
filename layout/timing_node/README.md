# timing_node

One parasitic extraction of the oscillator's timing node (issue #4): the
two comparator input devices whose gates are the node, the drive
inverter's two switches, the timing resistor and the timing capacitor,
joined by the `cap` wiring. It is a hand-drawn cell (`make_timing_node.py`,
klayout.db, byte-reproducible), not DRC-clean and not the core's layout;
its purpose is the interconnect capacitance of the node.

| Item | Value |
|---|---|
| Input | `timing_node.gds`, sha256 `7ff6964f460d4a9a09b23711cecf1b52ebcc927e6827ce6e3eb8bae8f892356c` (regenerate: `uvx --from "$KLT" python layout/make_timing_node.py layout/timing_node/timing_node.gds`) |
| Tool | klt 0.10.14 at the pinned commit (`layout/toolchain.json`, `06e558f0…`), `klt extract --deck sg13g2 --parasitics --parasitics-net cap --critical-net cap` |
| Deck | `sg13g2`, parasitic model revision 4 (deck's curated coefficients; no coefficient file) |
| Devices extracted | 2 nfet 4/0.5 and 8/0.13, 2 pfet 4/0.5 and 16/0.13, 1 `cap_cmim` 1.0026 pF (665.64 um²), 1 `rppd` 40.22 kOhm (78 x 0.5 um) |
| **`cap` net** | **C = 15.31 fF to substrate, R = 33.4 Ohm series** (14.4 fF of it on Metal1, the rest on the via stack up to Metal5 and TopMetal1) |
| Output | `extract/timing_node.spice` (sha256 `a63728f5…`), `extract/report.json` |

Re-extract (from the repository root, against the pinned install):

```sh
K="$(python3 -c 'import json; print(json.load(open("layout/toolchain.json"))["klt_install"])')"
(cd layout/timing_node/extract && uvx --from "$K" klt extract ../timing_node.gds --deck sg13g2 \
    --parasitics --parasitics-net cap --critical-net cap -o timing_node.spice --format json > report.json)
```

What the extraction replaces: the 150 fF testbench allowance on the
timing node (`sim/core-period-split/testbench/tb.json`, `cpar`) is replaced
by 15.3 fF; the period re-simulated with it is in
`sim/core-period-split/records/`. The switch and comparator-input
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
