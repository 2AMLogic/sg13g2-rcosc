# Period jitter, schematic

Schematic netlist, no extraction, no trim bank (none is in the integrated netlist, so no trim code is held or chosen), 17.37 fF on the timing pin, 20 fF on the output, no supply noise. Sigma is the RMS of one period about its mean for observations of about 1 s (flicker lower limit 1 Hz).

Netlist sha256 `1769b33a03d9df7bea484ae0c48779b37c3b8bef22d79fc4c95c23bea1a98e42`. PDK IHP-Open-PDK 0.3.0 (worker model-file and OSDI digests in results.json). ngspice 47, batch fleet, klt 0.10.9.

| Corner | MOS / R / C | °C | VDD | MHz | sigma (ps) | thermal (ps) | flicker (ps) | jitter (% of period) | sigma, 1 kHz limit (ps) | sigma, upper HF noise (ps) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| tt_27_1p20 | tt/typ/typ | 27 | 1.2 | 16.212 | 68.547 | 65.322 | 20.777 | 0.1111 | 67.336 | 70.368 |
| ss_125_1p08_wcs | ss/wcs/wcs | 125 | 1.08 | 13.371 | 114.084 | 108.271 | 35.950 | 0.1525 | 111.874 | 117.942 |
| ss_m40_1p08_wcs | ss/wcs/wcs | -40 | 1.08 | 12.246 | 73.649 | 70.635 | 20.854 | 0.0902 | 72.458 | 75.751 |
| ff_125_1p32_bcs | ff/bcs/bcs | 125 | 1.32 | 30.235 | 68.564 | 62.050 | 29.169 | 0.2073 | 66.289 | 70.014 |
| ff_m40_1p32_bcs | ff/bcs/bcs | -40 | 1.32 | 20.797 | 47.436 | 44.105 | 17.462 | 0.0987 | 46.250 | 48.298 |
| sf_125_1p08 | sf/typ/typ | 125 | 1.08 | 16.841 | 93.036 | 89.144 | 26.627 | 0.1567 | 91.570 | 96.111 |
| fs_125_1p08 | fs/typ/typ | 125 | 1.08 | 19.460 | 100.529 | 91.272 | 42.136 | 0.1956 | 97.204 | 103.005 |

Refined run (nominal, 50 ps maximum step, 240 phases): sigma 68.235 ps against 68.547 ps.

## Largest contributors, nominal

| Device | share of variance | of which flicker |
|---|---:|---:|
| `xosc.xcl.xxml1` | 11.6 % | 12 % |
| `xosc.xch.xxmh5` | 11.5 % | 3 % |
| `xosc.xcl.xxml2` | 9.4 % | 18 % |
| `xosc.xch.xxmh1` | 9.4 % | 2 % |
| `xosc.xch.xxmh2` | 9.3 % | 7 % |
| `xosc.xxr3` | 7.1 % | 0 % |
| `xosc.xxr2` | 6.8 % | 0 % |
| `xosc.xcl.xxml5` | 6.8 % | 10 % |
| `xosc.xcl.xxml4` | 5.9 % | 11 % |
| `xosc.xxr1` | 5.1 % | 0 % |

## Checks against the declared limits

| Check | value | limit | |
|---|---:|---:|---|
| spectrum_fit_rel | 0.5599 | 0.02 | **FAIL** |
| resistor_vs_4kT_over_R_rel | 9.055e-06 | 0.02 | pass |
| bias_cell_in_circuit_noise_rel | 0.01939 | 0.02 | pass |
| transient_injection_vs_prediction_rel | 0.05383 | 0.1 | pass |
| amplitude_doubling_ratio_rel | 0.08687 | 0.1 | pass |
| noise_off_floor_over_smallest_injected_sigma | 0.001254 | 0.05 | pass |
| refined_timestep_and_phase_grid_sigma_rel | 0.004554 | 0.05 | pass |
| lag_tail_variance_fraction | 0.004671 | 0.01 | pass |

Spectrum fit: tt_27_1p20 2/2952, ss_125_1p08_wcs 2/2863, ss_m40_1p08_wcs 2/2775, ff_125_1p32_bcs 3/3155, ff_m40_1p32_bcs 3/3047, sf_125_1p08 2/2927, fs_125_1p08 2/2916, fine 2/5084 bias points over the fit limit.

## Direct transient noise (nominal, 1200 periods, one `trnoise` current, sample interval 100.03 ps)

| Case | node | rms (A) | measured sigma (ps) | predicted (ps) |
|---|---|---:|---:|---:|
| floor | `cap` | 0 | 0.03733 | 0 |
| cap_x1 | `cap` | 2.41e-07 | 31.61 | 30 |
| cap_x2 | `cap` | 4.83e-07 | 57.74 | 60 |
| cmp_x1 | `xosc.xch.oa` | 9.09e-08 | 29.77 | 30 |
| ladder_x1 | `xosc.vh` | 3.3e-08 | 29.81 | 30 |
| gated_x1 | `cap` | 4.5e-07 | 29.83 | 30 |
