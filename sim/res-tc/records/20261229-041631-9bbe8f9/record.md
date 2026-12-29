# Timing-resistor temperature study, record 20261229-041631-9bbe8f9 (#3)

**Schematic stage.** No extraction, no interconnect, no contacts beyond the PDK
resistor model's own ends. PDK IHP SG13G2 0.3.0; ngspice versions, jobs and
netlist hashes below. Every number is from `points.json` beside this file.

**The PDK corners give no spread on the temperature coefficients.** `res_bcs`,
`res_typ` and `res_wcs` change sheet resistance only; tc1 and tc2 are the same
in all of them (single resistors: drift in bcs/wcs differs from typical by at
most 0.0335 points). The corner results below say nothing about how
well the cancellation holds if silicon tc differs from the model.

## The pair

`rppd` 6 x w=1 um, l=23.72 um,
in series with `rhigh` 1 x w=2 um, l=3.85 um;
straight segments (no bends). Typical R at 25 C: 39792.9 ohm.
Drift metric: max |R(T)/R(25 C) - 1| over -40 to 125 C, minimised at typical.

- Typical remaining drift: **-0.016 % / +0.336 %**.
- Worst over the nine independent sheet-resistance combinations:
  **-0.280 %** (rppd 234, rhigh 1700) and
  **+0.824 %** (rppd 286, rhigh 1020).

Bias 0.6 V across the pair, far end and substrate at 0 V.

| T (C) | typical R (ohm) | drift from 25 C | lowest of 9 | highest of 9 |
|---|---|---|---|---|
| -40 | 39926.50 | +0.336 % | -0.020 % | +0.749 % |
| -25 | 39880.28 | +0.220 % | -0.052 % | +0.534 % |
| -10 | 39843.30 | +0.127 % | -0.061 % | +0.345 % |
| 0 | 39823.77 | +0.078 % | -0.056 % | +0.232 % |
| 15 | 39802.18 | +0.023 % | -0.030 % | +0.085 % |
| 25 | 39792.91 | +0.000 % | +0.000 % | +0.000 % |
| 40 | 39786.71 | -0.016 % | -0.106 % | +0.062 % |
| 55 | 39789.74 | -0.008 % | -0.187 % | +0.146 % |
| 70 | 39802.00 | +0.023 % | -0.243 % | +0.252 % |
| 85 | 39823.50 | +0.077 % | -0.274 % | +0.379 % |
| 100 | 39854.23 | +0.154 % | -0.280 % | +0.528 % |
| 115 | 39894.20 | +0.255 % | -0.261 % | +0.698 % |
| 125 | 39925.97 | +0.334 % | -0.234 % | +0.824 % |

## Single resistors (res_typ, 0.6 V across, far end and substrate at 0 V, ends included)

Drift from each device's own 25 C value. All 13 temperatures and all three
sections are in `points.json`.

| type | w (um) | l/w | R at 25 C (ohm) | -40 C | 0 C | 85 C | 125 C |
|---|---|---|---|---|---|---|---|
| rppd | 0.5 | 20 | 5216.7 | -0.74 % | -0.32 % | +0.97 % | +1.77 % |
| rppd | 0.5 | 80 | 20445.9 | -0.88 % | -0.38 % | +1.11 % | +2.01 % |
| rppd | 1 | 20 | 5206.7 | -0.83 % | -0.36 % | +1.06 % | +1.93 % |
| rppd | 1 | 80 | 20616.6 | -0.90 % | -0.39 % | +1.13 % | +2.05 % |
| rppd | 2 | 20 | 5202.3 | -0.88 % | -0.38 % | +1.11 % | +2.01 % |
| rppd | 2 | 80 | 20704.0 | -0.91 % | -0.39 % | +1.14 % | +2.07 % |
| rhigh | 0.5 | 20 | 32851.8 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rhigh | 0.5 | 80 | 130442.3 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rhigh | 1 | 20 | 29862.3 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rhigh | 1 | 80 | 118966.7 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rhigh | 2 | 20 | 28544.3 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rhigh | 2 | 80 | 113936.1 | +15.82 % | +5.88 % | -13.03 % | -20.89 % |
| rsil | 0.5 | 20 | 151.7 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |
| rsil | 0.5 | 80 | 553.0 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |
| rsil | 1 | 20 | 145.3 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |
| rsil | 1 | 80 | 554.6 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |
| rsil | 2 | 20 | 142.2 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |
| rsil | 2 | 80 | 555.5 | -20.14 % | -7.78 % | +18.82 % | +31.48 % |

## Independent sheet-resistance corners (pair dimensions held)

| rsh_rppd | rsh_rhigh | R at 25 C | vs typical | drift min | drift max |
|---|---|---|---|---|---|
| 234 | 1020 | 35452.8 | -10.91 % | -0.002 % | +0.564 % |
| 234 | 1360 | 36137.7 | -9.19 % | -0.064 % | +0.463 % |
| 234 | 1700 | 36822.6 | -7.46 % | -0.280 % | +0.749 % |
| 260 | 1020 | 39108.0 | -1.72 % | -0.024 % | +0.706 % |
| 260 | 1360 | 39792.9 | +0.00 % | -0.016 % | +0.336 % |
| 260 | 1700 | 40477.8 | +1.72 % | -0.145 % | +0.598 % |
| 286 | 1020 | 42763.2 | +7.46 % | -0.061 % | +0.824 % |
| 286 | 1360 | 43448.1 | +9.19 % | +0.000 % | +0.482 % |
| 286 | 1700 | 44133.0 | +10.91 % | -0.066 % | +0.472 % |

**The override changed only the intended resistor.** `corners.params` alters
`rsh_rppd` and `rsh_rhigh` in the `res_typ` section. Lone resistors (w=1 um,
l=20 um, 25 C) in the same decks:

| rsh_rppd | rsh_rhigh | lone rppd | lone rhigh | lone rsil |
|---|---|---|---|---|
| 234 | 1020 | 4693.08 | 22436.88 | 145.35 |
| 234 | 1360 | 4693.08 | 29862.26 | 145.35 |
| 234 | 1700 | 4693.08 | 37287.65 | 145.35 |
| 260 | 1020 | 5206.74 | 22436.88 | 145.35 |
| 260 | 1360 | 5206.74 | 29862.26 | 145.35 |
| 260 | 1700 | 5206.74 | 37287.65 | 145.35 |
| 286 | 1020 | 5720.41 | 22436.88 | 145.35 |
| 286 | 1360 | 5720.41 | 29862.26 | 145.35 |
| 286 | 1700 | 5720.41 | 37287.65 | 145.35 |

Checked at all 13 temperatures: the lone `rppd` follows `rsh_rppd` only, the
lone `rhigh` follows `rsh_rhigh` only, the lone `rsil` does not move. The
(234, 1020) and (286, 1700) combinations match separate runs in the PDK's own
`res_bcs` and `res_wcs` sections to 0.0e+00 relative (those sections
also move `rsil`, to 126.25 and 164.45 ohm).

## RC time and the spread the trim must cover (for #5)

Bench: a 1.2 V step charges one `cap_cmim` (w=l=25.8 um) plus a fixed
50fF parasitic allowance; t is the time to 1 - 1/e. No MOS device, no
comparator delay, no switch resistance, no trim bank. f is proportional to 1/t,
relative to typical resistors, `cap_typ`, 25 C (t = 42.318 ns).
Grid: 9 sheet-resistance combinations x 3 capacitor sections x 13 temperatures.

| | compensated pair | single `rppd` w=0.5 l=78 um (the #4 draft) |
|---|---|---|
| frequency spread, all corners, -40 to 125 C | **-17.93 % to +23.87 %** | -18.61 % to +23.80 % |
| frequency spread, all corners, 25 C only | -17.57 % to +23.86 % | -16.91 % to +22.66 % |
| RC multiplier relative to typical that the trim must absorb | 0.8073 to 1.2184 | 0.8078 to 1.2287 |
| left after an ideal continuous trim at 25 C, code held, -40 to 125 C | -0.865 % to +0.242 % | -2.042 % to +0.933 % |

Extremes of the pair: low at rsh_rppd 286, rsh_rhigh 1700, cap_wcs, -40 C; high at rsh_rppd 234, rsh_rhigh 1020, cap_bcs, 15 C.
The spread is set by sheet resistance and capacitance, which this pair does not
reduce; what compensation changes is the last row. That row is RC drift only; it is not a frequency accuracy of the oscillator.
The fixed allowance does not move with the capacitor corner; a real parasitic would.

| rsh_rppd | rsh_rhigh | cap | f at -40 C | f at 25 C | f at 125 C |
|---|---|---|---|---|---|
| 234 | 1020 | cap_bcs | +23.69 % | +23.86 % | +23.10 % |
| 234 | 1020 | cap_typ | +12.08 % | +12.23 % | +11.55 % |
| 234 | 1020 | cap_wcs | +2.46 % | +2.60 % | +1.97 % |
| 234 | 1360 | cap_bcs | +21.02 % | +21.53 % | +21.28 % |
| 234 | 1360 | cap_typ | +9.65 % | +10.12 % | +9.89 % |
| 234 | 1360 | cap_wcs | +0.24 % | +0.67 % | +0.46 % |
| 234 | 1700 | cap_bcs | +18.45 % | +19.30 % | +19.51 % |
| 234 | 1700 | cap_typ | +7.33 % | +8.09 % | +8.29 % |
| 234 | 1700 | cap_wcs | -1.89 % | -1.19 % | -1.01 % |
| 260 | 1020 | cap_bcs | +12.24 % | +12.27 % | +11.43 % |
| 260 | 1020 | cap_typ | +1.70 % | +1.73 % | +0.97 % |
| 260 | 1020 | cap_wcs | -7.03 % | -7.00 % | -7.69 % |
| 260 | 1360 | cap_bcs | +10.03 % | +10.36 % | +9.94 % |
| 260 | 1360 | cap_typ | -0.30 % | +0.00 % | -0.38 % |
| 260 | 1360 | cap_wcs | -8.86 % | -8.58 % | -8.93 % |
| 260 | 1700 | cap_bcs | +7.91 % | +8.51 % | +8.48 % |
| 260 | 1700 | cap_typ | -2.23 % | -1.68 % | -1.71 % |
| 260 | 1700 | cap_wcs | -10.62 % | -10.12 % | -10.14 % |
| 286 | 1020 | cap_bcs | +2.72 % | +2.67 % | +1.78 % |
| 286 | 1020 | cap_typ | -6.92 % | -6.97 % | -7.77 % |
| 286 | 1020 | cap_wcs | -14.91 % | -14.95 % | -15.68 % |
| 286 | 1360 | cap_bcs | +0.87 % | +1.07 % | +0.53 % |
| 286 | 1360 | cap_typ | -8.60 % | -8.42 % | -8.90 % |
| 286 | 1360 | cap_wcs | -16.44 % | -16.28 % | -16.72 % |
| 286 | 1700 | cap_bcs | -0.91 % | -0.48 % | -0.69 % |
| 286 | 1700 | cap_typ | -10.22 % | -9.83 % | -10.01 % |
| 286 | 1700 | cap_wcs | -17.93 % | -17.57 % | -17.73 % |

## Voltage dependence of the pair (res_typ)

Largest change from the 0.6 V value over 0.01 to 1.32 V across: 0.00012 %.
With the far end raised 0.6 V above the substrate: 0.00020 %.

| T (C) | sweep value V | R, far end at 0 V, V across (ohm) | R, far end at 0.6 V, V/2 across (ohm) |
|---|---|---|---|
| -40 | 0.01 | 39926.463 | 39926.538 |
| -40 | 0.1 | 39926.469 | 39926.541 |
| -40 | 0.3 | 39926.482 | 39926.548 |
| -40 | 0.6 | 39926.502 | 39926.557 |
| -40 | 0.9 | 39926.522 | 39926.567 |
| -40 | 1.2 | 39926.543 | 39926.577 |
| -40 | 1.32 | 39926.552 | 39926.581 |
| 25 | 0.01 | 39792.871 | 39792.946 |
| 25 | 0.1 | 39792.877 | 39792.949 |
| 25 | 0.3 | 39792.890 | 39792.955 |
| 25 | 0.6 | 39792.909 | 39792.965 |
| 25 | 0.9 | 39792.930 | 39792.974 |
| 25 | 1.2 | 39792.950 | 39792.984 |
| 25 | 1.32 | 39792.959 | 39792.988 |
| 125 | 0.01 | 39925.935 | 39926.010 |
| 125 | 0.1 | 39925.941 | 39926.013 |
| 125 | 0.3 | 39925.954 | 39926.020 |
| 125 | 0.6 | 39925.974 | 39926.029 |
| 125 | 0.9 | 39925.994 | 39926.039 |
| 125 | 1.2 | 39926.014 | 39926.049 |
| 125 | 1.32 | 39926.022 | 39926.053 |

The model does not include: self-heating (`sw_et=0`), so no power-dependent
rise; any measurable voltage coefficient of the body or end resistance, or
substrate-bias (depletion) dependence, at these voltages (the flat result above
is a property of the model, not evidence about silicon); stress, hysteresis or
ageing. Noise was not analysed.

## Local mismatch

Section `res_typ_mismatch`, 300 samples, base seed 1 (`seed_scope: shared`,
so one sample is the same devices at -40, 25 and 125 C). `a` and `b` are two
instances in one deck; `rppd_*` / `rhigh_*` are lone w=1 um, l=20 um devices.

| instance | res_typ R at 25 C | sigma | mean vs res_typ | mean vs mm=0 |
|---|---|---|---|---|
| pair_a | 39792.91 | 0.189 % | +0.239 % | -0.016 % |
| pair_b | 39792.91 | 0.179 % | +0.268 % | +0.012 % |
| rppd_a | 5206.74 | 0.398 % | +0.145 % | - |
| rppd_b | 5206.74 | 0.401 % | +0.176 % | - |
| rhigh_a | 29862.26 | 1.184 % | +1.025 % | - |
| rhigh_b | 29862.26 | 1.088 % | +0.932 % | - |

Correlation of pair a with pair b: -0.006; no sample had equal values,
so each instance is varied separately. Controls: an `mm_ok=0` pair in the same
deck has sigma 0 over all samples and temperatures; 20 samples in `res_typ` are
all identical.

**The mismatch section is not centred on `res_typ`.** The `mm_ok=0` pair sits
+0.255 % from the `res_typ` pair. `resistors_mod_mismatch.lib` sets
`sw_mman=1` and draws each `nsmm_*` as `gauss(1, 1, ...)`: the number of standard
deviations is centred on 1, and turning the draw off leaves it at exactly 1.
The offset is a property of the PDK model file, not of the circuit; do not read
it as a predicted silicon shift. Sigma is the figure to use.

Drift of one mismatched pair from its own 25 C value:

| T (C) | mm=0 drift | mean | sigma | min | max |
|---|---|---|---|---|---|
| -40 | +0.353 % | +0.351 % | 0.020 % | +0.281 % | +0.403 % |
| 125 | +0.311 % | +0.313 % | 0.027 % | +0.242 % | +0.410 % |

## Runs

| run | units | backend | batch job | ngspice |
|---|---|---|---|---|
| rt | 39 | batch | klt-sim-ab4da5acac78 | 47 |
| pair | 117 | batch | klt-sim-ed10068be9a4 | 47 |
| joint | 26 | batch | klt-sim-8b0f5abb197f | 47 |
| volt | 3 | batch | klt-sim-68fe6c92605a | 47 |
| rc | 351 | batch | klt-sim-d879e3383bf2 | 47 |
| mc | 900 | batch | klt-sim-f154497c3c4c | 47 |
| mcoff | 20 | batch | klt-sim-de2d346b6f05 | 47 |

| netlist | sha256 |
|---|---|
| joint.spice | `3a5f40423d6a84a9b8d26ebbdc386ef0dbf0586b750dc7c3e1e9fee5fa5c64b7` |
| mc.spice | `36b8b8f5c222187f44e84751ee028f6ed43a6f24a0c0b3fb45203df85e2375fb` |
| mcoff.spice | `36b8b8f5c222187f44e84751ee028f6ed43a6f24a0c0b3fb45203df85e2375fb` |
| pair.spice | `c5c99ca398a4fd6142e4b4115bf90e3a5f6b1c382a076cedff3ae8d9809344f4` |
| rc.spice | `e6be187cca61b80766926aa1e42aa4f5195412f469aaa850fa2103716cb4543a` |
| rt.spice | `ccd40c98ab2d2666af3c0e1d41d2f5911bde5967fc517e3fb635817a13088339` |
| rtc_pair.spice | `80bd27d986f48b91ac653eebb2a1d1d4d2c61a5436fd3a1f75f79fda409890b7` |
| volt.spice | `daadb8dec26ae0e6450e05429befbbc14224aba318d1cc3c0833d6f9931e5e4d` |

`r3_cmc` is loaded as OSDI. Requests: `*.request.json`, written by
`make_requests.py`; sizing: `size.py` (`sizing.json`).
