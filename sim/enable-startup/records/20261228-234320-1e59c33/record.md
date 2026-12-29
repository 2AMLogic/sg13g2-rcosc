# Record 20261228-234320-1e59c33: enable, startup, duty, standby

Schematic stage. **Stand-in core**, not the #4 core. MOS corners × temperature × supply with `res_typ` / `cap_typ` held; no trim code. Rules: decision record 0006. No figure here is a ratified bound.

## Provenance

| Run | ngspice | PDK | Backend | Jobs | Completed |
|---|---|---|---|---|---|
| start-s1 | 47 | fetched:0.3.0 | batch | `klt-sim-6499915e4f57` | 29 of 45 |
| start-s0 | 47 | fetched:0.3.0 | batch | `klt-sim-239a3c1d8365` | 27 of 45 |
| start-s2 | 47 | fetched:0.3.0 | batch | `klt-sim-b01cebd9ceff` | 4 of 6 |
| start-s4 | 47 | fetched:0.3.0 | batch | `klt-sim-842ca3f36d54` | 4 of 6 |
| ramp-s1 | 47 | fetched:0.3.0 | batch | `klt-sim-20d17d577712` | 37 of 45 |
| ramp-s0 | 47 | fetched:0.3.0 | batch | `klt-sim-b5fca371e3db` | 30 of 45 |
| ramp-s2 | 47 | fetched:0.3.0 | batch | `klt-sim-9e9a1dea40f7` | 3 of 3 |
| ramp-s3 | 47 | fetched:0.3.0 | batch | `klt-sim-277ddbd9e51f` | 2 of 3 |
| ramp-s4 | 47 | fetched:0.3.0 | batch | `klt-sim-ed2533b225e7` | 2 of 3 |
| ramp-s5 | 47 | fetched:0.3.0 | batch | `klt-sim-66bcefdb940a` | 3 of 3 |
| noinj-s1 | 47 | fetched:0.3.0 | batch | `klt-sim-01321e018bd3` | 30 of 45 |
| noinj-s0 | 47 | fetched:0.3.0 | batch | `klt-sim-6950b1cdb633` | 32 of 45 |
| noinj-s2 | 47 | fetched:0.3.0 | batch | `klt-sim-0530fd78b3d1` | 4 of 5 |
| noinj-s5 | 47 | fetched:0.3.0 | batch | `klt-sim-2e51c2d989f8` | 5 of 5 |
| standby_hot | 47 | fetched:0.3.0 | local | local single point | 1 of 1 |
| standby_typ | 47 | fetched:0.3.0 | local | local single point | 1 of 1 |

klt 0.10.15.dev615+ga14b44f11295.

| Netlist or deck | SHA-256 |
|---|---|
| `rcosc_bias.spice` | `4e0d4198d71ac3f43f187ee9b31386741236fb0062f8df483aa9d88d0cd5cf41` |
| `rcosc_div2.spice` | `1549c3f3a70f8b5a89e91f5d1fd190bd9631d243439bd6024649bbe30fbc501b` |
| `rcosc_standin_core.spice` | `9f232ef0f9744d668a8d257c7aa36e54c170f1e9d8aa566e250e2aae3ad453e4` |
| `start.spice` | `4e3d504d66e395b968cd547234982f6ad37bc820e20922ed6111c709681a018e` |
| `ramp.spice` | `cfa03ef0ad9600ed7ccb498a270ae9cf9fd6636d254cd3163bead482bc9ac9e1` |
| `noinj.spice` | `076497154e2b22f33710a20c6b6116b39c92f860e4ff478936d7e1d563872062` |
| `standby.spice` | `a23c0485bfa516ea7f6b100ecb19fda0f7ede3c195ac4c1a80578d6cb7e883a8` |
| `retry/noinj-s2.spice` | `5dd06130a2e47c208d55d70414d84b029dc18c364e898f807a157a8fc74b73a2` |
| `retry/noinj-s3.spice` | `1df5027ec74e659005fabb8c5f2ab298fbb18c60be0deede2f1a20fe706d64c7` |
| `retry/noinj-s4.spice` | `d706370622c5a61d75fb102e1e5039aca650d14251dd1109263a8e3ad28e4877` |
| `retry/noinj-s5.spice` | `66d5bb4babb01f1f46476502daec1d0036174626b276f9ba494b24ff3d3d5951` |
| `retry/ramp-s2.spice` | `c2c5be4c5c7179b6109dd246a56997da856732c2c965be2d9b3e87da7106487d` |
| `retry/ramp-s3.spice` | `a41c9a692dea5102cc967ed6ef6510fa1bfb39beb5e13ef8cb24fccba71a89ae` |
| `retry/ramp-s4.spice` | `4df8120802e21cbf5a868ff10e104b5aaf70e88ddd5227340cdcf1cbaf7842e3` |
| `retry/ramp-s5.spice` | `8f80c2a5ac0a517e8b57850996d823634da48f19e34103c97baa1831c731755c` |
| `retry/start-s2.spice` | `3e5add35bb6a87e7a59a478650890de7628fdbe9e120016061bf770f2f13682d` |
| `retry/start-s3.spice` | `f7415584b222bc83c3f50762a8dd65656b09b6cec46a49db9f3fcb71a336738d` |
| `retry/start-s4.spice` | `de0a3decf7a72bae0a419d4cea61c32f4a6a298465ea933289d67beccd8ffbda` |
| `retry/start-s5.spice` | `28085a45a168fc497d8be9ed032bb389af3d6911f5babb8ec389672b25fae7ec` |

## Solver settings and cross-check

ngspice aborted part of every grid run with "timestep too small", at different points under different settings. Each point below is graded from the first setting, in this order, that ran it to the end. A point that a setting aborted was not graded under it.

| Setting | Added to the deck |
|---|---|
| s1 | `.option abstol=1e-11 vntol=1e-5 chgtol=1e-15` |
| s0 | nothing (`cshunt` only) |
| s2 | `.option trtol=1 itl4=100` |
| s3 | `.option method=gear abstol=1e-11 vntol=1e-5 chgtol=1e-15` |
| s4 | `.option xmu=0.48 itl4=100` |
| s5 | `.option reltol=1e-4` |

Where a second setting also completed a point, both were graded:

- `start`: 19 points compared, 0 verdict disagreements; largest difference: startup_ns 0.743, f_mhz 0.0903, duty_min_pct 0.166, duty_max_pct 0.278.
- `ramp`: 28 points compared, 1 verdict disagreements; largest difference: f_mhz 0.621.
- `noinj`: 26 points compared, 0 verdict disagreements; largest difference: f_mhz 0.0699.

## Summary

- Points graded: 45 of 45.
- Startup pass after the long disable: 44 of 45; after the four short disables: 177 of 180.
- Startup time: 134.1 to 628.5 ns. Final frequency (stand-in, untrimmed): 15.08 to 15.70 MHz.
- Short pulses: 220 of 225 segments pass; smallest pulse 0.140 × T_final; partial swings 0.
- Duty cycle over all points: 22.74 to 50.41 %.
- State nodes off their declared level: long disable 0 points; short disables 0 of 180 samples.
- Disabled supply current at the operating point, all points: 0.21 to 1798.45 nA.
- Supply ramp with `EN` tied to VDD: 44 of 45 points oscillate.
- Negative control, startup injector removed: 44 of 45 points still oscillate after the ramp.
- Disables that fell while the output was high: 108 of 180; width of the cut high pulse 1.2 to 32.7 ns (not graded).

## Standby

| Corner | T (°C) | VDD (V) | R / C | Settled | Supply current, last window | Spread of last 3 | Max v(out) |
|---|---|---|---|---|---|---|---|
| ff-typ-typ | 125 | 1.32 | res_typ / cap_typ | yes | 1798.452 nA | 0.0001 pA | 18.6 µV |
| tt-typ-typ | 27 | 1.2 | res_typ / cap_typ | yes | 11.483 nA | 0.00015 pA | 0.0604 µV |

Windows (ff-typ-typ, 100 µs each, nA): 1798.5, 1798.5, 1798.5, 1798.5, 1798.5, 1798.5, 1798.5, 1798.5, 1798.5.

Windows (tt-typ-typ, 100 µs each, nA): 11.483, 11.483, 11.483, 11.483, 11.483, 11.483, 11.483, 11.483, 11.483.

## Per point

`startup` is after the long disable; `worst short` is the largest of the four. Duty is over every complete cycle of the steady window.

| MOS | T | VDD | f (MHz) | startup (ns) | worst short (ns) | min pulse / T | duty min (%) | duty max (%) | ramp | solver (start, ramp) |
|---|---|---|---|---|---|---|---|---|---|---|
| ff | -40 | 1.08 | 15.44 | 136.8 | 136.7 | 0.498 | 49.98 | 50.06 | ok | s1, s1 |
| ff | -40 | 1.2 | 15.52 | 135.4 | 135.7 | 0.496 | 49.95 | 50.08 | ok | s1, s1 |
| ff | -40 | 1.32 | 15.60 | 134.7 | 135.0 | 0.497 | 49.84 | 50.19 | ok | s1, s1 |
| ff | 27 | 1.08 | 15.37 | 137.3 | 137.3 | 0.498 | 49.99 | 50.06 | ok | s1, s1 |
| ff | 27 | 1.2 | 15.51 | 136.3 | 628.5 | 0.140 | 49.98 | 50.32 | ok | s0, s1 |
| ff | 27 | 1.32 | 16.15 | nan | NON-START | 0.141 | 22.74 | 50.41 | ok | s0, s1 |
| ff | 125 | 1.08 | 15.14 | 139.4 | 139.6 | 0.498 | 49.98 | 50.07 | ok | s1, s1 |
| ff | 125 | 1.2 | 15.24 | 137.8 | 138.5 | 0.495 | 49.92 | 50.16 | ok | s0, s1 |
| ff | 125 | 1.32 | 15.28 | 138.2 | 138.0 | 0.494 | 49.94 | 50.37 | ok | s0, s1 |
| fs | -40 | 1.08 | 15.40 | 137.0 | 137.2 | 0.499 | 49.94 | 50.04 | ok | s1, s0 |
| fs | -40 | 1.2 | 15.53 | 135.7 | 135.9 | 0.497 | 49.96 | 50.06 | ok | s1, s1 |
| fs | -40 | 1.32 | 15.60 | 135.0 | 135.0 | 0.500 | 50.00 | 50.02 | ok | s2, s1 |
| fs | 27 | 1.08 | 15.34 | 137.7 | 137.6 | 0.499 | 49.96 | 50.03 | ok | s1, s1 |
| fs | 27 | 1.2 | 15.45 | 136.5 | 136.5 | 0.499 | 49.97 | 50.04 | ok | s1, s1 |
| fs | 27 | 1.32 | 15.51 | 135.8 | 135.9 | 0.500 | 50.00 | 50.02 | ok | s2, s0 |
| fs | 125 | 1.08 | 15.09 | 140.0 | 140.1 | 0.499 | 49.94 | 50.09 | ok | s1, s1 |
| fs | 125 | 1.2 | 15.19 | 139.0 | 139.0 | 0.499 | 49.98 | 50.06 | ok | s1, s1 |
| fs | 125 | 1.32 | 15.25 | 138.2 | 138.3 | 0.496 | 49.97 | 50.22 | ok | s1, s1 |
| sf | -40 | 1.08 | 15.48 | 136.6 | 136.6 | 0.497 | 49.86 | 50.15 | ok | s4, s1 |
| sf | -40 | 1.2 | 15.55 | 135.8 | 135.7 | 0.498 | 49.99 | 50.10 | ok | s1, s1 |
| sf | -40 | 1.32 | 15.67 | 134.2 | NON-START | 0.140 | 49.88 | 50.39 | FAIL | s0, s0 |
| sf | 27 | 1.08 | 15.39 | 137.4 | 137.5 | 0.498 | 50.00 | 50.09 | ok | s1, s2 |
| sf | 27 | 1.2 | 15.48 | 136.3 | 136.4 | 0.498 | 49.99 | 50.12 | ok | s1, s1 |
| sf | 27 | 1.32 | 15.68 | 134.4 | 134.5 | 0.496 | 49.90 | 50.31 | ok | s4, s2 |
| sf | 125 | 1.08 | 15.20 | 139.3 | 139.2 | 0.498 | 50.05 | 50.11 | ok | s1, s1 |
| sf | 125 | 1.2 | 15.26 | 138.4 | 138.4 | 0.499 | 50.06 | 50.06 | ok | s2, s1 |
| sf | 125 | 1.32 | 15.34 | 137.1 | 137.5 | 0.496 | 49.79 | 50.30 | ok | s0, s1 |
| ss | -40 | 1.08 | 15.27 | 138.4 | 138.6 | 0.497 | 49.90 | 50.18 | ok | s0, s1 |
| ss | -40 | 1.2 | 15.52 | 136.0 | 136.1 | 0.499 | 49.95 | 50.08 | ok | s1, s1 |
| ss | -40 | 1.32 | 15.69 | 134.2 | 134.6 | 0.494 | 49.71 | 50.31 | ok | s0, s1 |
| ss | 27 | 1.08 | 15.23 | 139.0 | 139.0 | 0.497 | 49.83 | 50.26 | ok | s0, s0 |
| ss | 27 | 1.2 | 15.44 | 136.7 | 136.9 | 0.498 | 50.02 | 50.09 | ok | s1, s1 |
| ss | 27 | 1.32 | 15.53 | 135.7 | 135.8 | 0.499 | 49.99 | 50.10 | ok | s1, s1 |
| ss | 125 | 1.08 | 15.13 | 139.8 | 140.0 | 0.499 | 49.99 | 50.10 | ok | s1, s1 |
| ss | 125 | 1.2 | 15.23 | 138.8 | 138.9 | 0.498 | 50.01 | 50.08 | ok | s1, s1 |
| ss | 125 | 1.32 | 15.30 | 138.0 | 138.0 | 0.499 | 50.04 | 50.05 | ok | s2, s1 |
| tt | -40 | 1.08 | 15.41 | 137.0 | 137.1 | 0.499 | 49.98 | 50.07 | ok | s1, s1 |
| tt | -40 | 1.2 | 15.53 | 135.7 | 136.0 | 0.498 | 49.99 | 50.07 | ok | s1, s0 |
| tt | -40 | 1.32 | 15.60 | 134.8 | 135.0 | 0.495 | 49.92 | 50.09 | ok | s1, s2 |
| tt | 27 | 1.08 | 15.34 | 137.7 | 137.7 | 0.499 | 49.95 | 50.08 | ok | s1, s1 |
| tt | 27 | 1.2 | 15.45 | 136.5 | 136.4 | 0.498 | 49.99 | 50.07 | ok | s1, s1 |
| tt | 27 | 1.32 | 15.53 | 135.8 | 135.9 | 0.497 | 49.93 | 50.14 | ok | s1, s1 |
| tt | 125 | 1.08 | 15.13 | 139.6 | 139.7 | 0.499 | 49.99 | 50.10 | ok | s1, s1 |
| tt | 125 | 1.2 | 15.21 | 138.9 | 138.9 | 0.498 | 49.97 | 50.06 | ok | s1, s1 |
| tt | 125 | 1.32 | 15.30 | 137.9 | 137.9 | 0.494 | 49.96 | 50.21 | ok | s0, s1 |

## Finer-step rerun of the three points with runt pulses

`trap` is setting s1 with a 0.05 ns maximum step; `gear` is setting s3 with 0.1 ns. The graded runs above allow 0.25 ns. Jobs: trap `klt-sim-ddfc86320e14`, gear `klt-sim-25068c58808c`.

| Run | MOS | T | VDD | startup (ns) | worst short (ns) | min pulse / T | short-pulse segments passing | duty min (%) | duty max (%) |
|---|---|---|---|---|---|---|---|---|---|
| trap | ff | 27 | 1.2 | 136.6 | 136.6 | 0.500 | 5 of 5 | 50.02 | 50.03 |
| trap | ff | 27 | 1.32 | 136.2 | 136.2 | 0.500 | 5 of 5 | 50.02 | 50.03 |
| trap | sf | -40 | 1.32 | 135.1 | 135.1 | 0.499 | 5 of 5 | 50.04 | 50.05 |
| gear | ff | 27 | 1.2 | 136.5 | 136.5 | 0.500 | 5 of 5 | 50.02 | 50.03 |
| gear | ff | 27 | 1.32 | 136.1 | 136.1 | 0.500 | 5 of 5 | 50.02 | 50.02 |
| gear | sf | -40 | 1.32 | 135.0 | 135.0 | 0.500 | 5 of 5 | 50.04 | 50.04 |
