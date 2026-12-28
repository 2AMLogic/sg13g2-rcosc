# design

Schematics (xschem) of the oscillator core. Everything here is generated:
`gen_rcosc.py` writes the five sheets (four cells under `cells/`, each with
its symbol, and the top sheet `rcosc_core.sch` with `rcosc_core.sym`) from
one sizing table, and `netlist.sh` netlists the top sheet through
`klt netlist --block` into the committed `rcosc_core.spice`.

```sh
python3 design/gen_rcosc.py     # rewrite the sheets after editing SIZING
./design/netlist.sh             # rewrite design/rcosc_core.spice
./design/netlist.sh --check     # non-zero if the committed netlist is stale
```

## Core (issue #4, decision record 0002)

A 555-type ratiometric RC relaxation core on `sg13_lv` devices. The
timing node `cap` charges toward VDD and discharges toward ground through
`R_tim` from a push-pull drive; two comparators trip when `cap` reaches
`vh = 2/3 VDD` and `vl = 1/3 VDD`, taps of a three-segment `rhigh`
divider; a NAND latch holds the direction and drives the timing resistor
through two inverters. Every threshold scales with the supply, so the RC
time is `2 R C ln 2` to first order and does not depend on VDD; the
comparators' latency is the only supply-dependent term (recorded in
`sim/core-period-split/`).

| Cell | Contents | Pins |
|---|---|---|
| `rcosc_bias` | `rppd` 88 kOhm into an NMOS diode (`nb`, 10 uA at 1.2 V); an NMOS copy feeds a PMOS diode (`nbp`); 10u/0.5u devices | `vdd vss nb nbp` |
| `rcosc_refdiv` | three equal `rhigh` segments (0.5 x 88 um, 239 kOhm) and a 2.4 pF `cap_cmim` (40 x 40 um) on each tap | `vdd vss vh vl` |
| `rcosc_cmp_n` | NMOS input pair 4/0.5, PMOS mirror load 2/1, NMOS tail 10/1, inverter 1.5n/0.5p; the moving input is on the diode side | `vdd vss in ref nb out` |
| `rcosc_cmp_p` | PMOS input pair 4/0.5, NMOS mirror load 2/1, PMOS tail 10/1; the first stage drives the latch directly | `vdd vss in ref nbp out` |
| `rcosc_core` | the four cells above, the NAND latch (2/1, 0.13 um), the drive (1u/2u then 8n/16p), `R_tim` `rppd` 0.5 x 78 um (39.8 kOhm), `C_tim` `cap_cmim` 25.8 x 25.8 um (1.0 pF), the output buffer (2n/4p then 4n/8p) | `vdd vss out cap` |

The `cap` pin is the timing node, brought out so the trim bank (issue #5)
and the testbenches can attach to it. The core has no ideal parts: the
timing-node parasitic allowance and the 20 fF pin load are testbench
elements.

Netlist `design/rcosc_core.spice` (sha256 `8d538c457083a6cdf1666fe4fd63fffa5d9a0a74505fc52e930d04358e30c0b2`):

```
XB  vdd vss nb nbp rcosc_bias
XR  vdd vss vh vl rcosc_refdiv
XCH vdd vss cap vh nb oh rcosc_cmp_n      high comparator: oh low when cap > vh
XCL vdd vss cap vl nbp ol rcosc_cmp_p     low comparator:  ol low when cap < vl
NAND latch: q = nand(ol, qb); qb = nand(oh, q)
drive: d1 = inv(q); drv = inv(d1); XRt drv cap rppd; XCt cap vss cap_cmim
buffer: o1 = inv(q); out = inv(o1)
```

## Netlist provenance

`netlist.sh` passes `--relative-paths` (repository-relative `sch_path` /
`sym_path` comments) and `--pdk` / `--pdk-root` (a fixed PDK variant in the
provenance header), so the committed file does not depend on the checkout
location or on whether `$PDK` is exported. Earlier records cite sha256
`e99c15a3…`: the same circuit, differing from this file in comment lines
only. Sizing lives in one place
(`SIZING` in `gen_rcosc.py`); the sheets, the symbol pin order and the
netlist are rebuilt together.
