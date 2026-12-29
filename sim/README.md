# sim

Testbenches and PVT corner results (ngspice). harness/ carries the generic sim-harness-core scaffold (see harness/README.md); PDK and tool pins are in `pdk.json` and `toolchain.json`.

`smoke-rc/` is the plumbing bench: one `rppd` charging one `cap_cmim`, released by one `sg13_lv_nmos`. It is not an oscillator result.

```sh
cd sim
python3 -m harness.cli run smoke-rc --no-write        # typical corner
python3 -m unittest discover -s tests -t .
```

`res-tc/` is the compensated timing-resistor study (#3, decision record 0007).

Corners: `tt ff ss fs sf` move MOS only (R and C typical). Any of the 45 joint combinations is `<mos>-<res>-<cap>`, e.g. `ss-wcs-bcs`; the set `joint` selects all of them. On the dispatch workers, run multi-corner sweeps through `klt sim` (see `smoke-rc/klt/`), not the harness.
