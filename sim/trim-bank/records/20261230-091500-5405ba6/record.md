# Trim bank on the ideal-comparator bench: full sweeps, 45-corner calibration, supply and mismatch

2026-12-30. Part of #5. Schematic stage, **ideal-comparator bench**, not the
merged #4 core and not extracted (record 0005). This record does **not** close
#5. It completes the runs that records `20261230-023500-ce744b2` and
`20261230-061000-ce744b2` left open, on the same trim netlist and sweep decks.

## Provenance

| Item | Value |
|---|---|
| Repository revision | `5405ba6`; decks and netlist unchanged since `ce744b2` |
| Deck hashes (sha256) | `bench.spice` `e4fde18038cb…`, `bench_refined.spice` `b7517846645b…`, `bench_mc.spice` `babbfe41e8a3…`, `design/netlist/rcosc_trim.spice` `c550874766e6…`; held-code decks in `provenance.json` |
| Model libraries (client hashes) | `cornerMOSlv.lib` `03d505847c88…`, `cornerRES.lib` `2c1850210414…`, `cornerCAP.lib` `4fc4a0f17ca2…` |
| Runner | ngspice-47, klt 0.10.9 on the fleet; client klt 0.10.17.dev278+gd260b1595ab7 |
| Runner PDK stamps | Earlier worker captures establish the installed bundle `ihp-sg13g2` `store:0.3.0` for 18 listed sweep jobs. `provenance.json` cites the capture by job ID and retains its scope and diagnostics. The executed stamp is **unverified** for the other 56 listed jobs because their original captures are unavailable here. The library hashes above are client evidence. |
| Requested conditions | 25 °C and 1.2 V except the supply comparison. The mismatch requests select joint `mos_*_mismatch`, `res_*_mismatch` and `cap_*_mismatch` sections. The control requests select the corresponding nominal sections. |
| Settings | default 0.1 ns, `reltol` 1e-4; refined 0.05 ns, `reltol` 1e-5. Calibration, supply and mismatch use the default |
| Parasitics and stand-ins | 50 fF on `vc`, 0.27 fF on each of 511 trim nodes (estimates, not extracted); ideal comparators with a 2.5 ns delay, behavioural latch, 200 Ω driver, estimated `rppd` 0.5 × 78 µm, thermometer lines driven from `code` |

## 1. Every code, three corners, two solver settings

Codes 0 to 255 at 1.2 V: 768 frequencies and 765 adjacent steps per setting,
all units passed. Step `n` is `(f[n] - f[n+1]) / f[n]`. **Every step is
positive and at most 0.5 %** on this bench (`sweep_tables.json`,
`sweep_grades.json`).

| Setting | Corner | f at code 0 / 255, MHz | Largest step (code pair) | Smallest step (code pair) |
|---|---|---|---|---|
| default | tt/typ/typ | 21.6189 / 12.5346 | 0.2914 % (11, 12) | 0.1607 % (254, 255) |
| default | ff/bcs/bcs | 24.8210 / 14.8564 | 0.2701 % (1, 2) | 0.1518 % (254, 255) |
| default | ss/wcs/wcs | 18.9643 / 10.7049 | 0.3067 % (0, 1) | 0.1684 % (254, 255) |
| refined | tt/typ/typ | 21.6208 / 12.5347 | 0.2852 % (0, 1) | 0.1639 % (254, 255) |
| refined | ff/bcs/bcs | 24.8217 / 14.8571 | 0.2634 % (0, 1) | 0.1563 % (254, 255) |
| refined | ss/wcs/wcs | 18.9665 / 10.7050 | 0.3031 % (0, 1) | 0.1701 % (254, 255) |

Refined against default: frequency within 0.0204 %, step within 7.2 % of the
step. The 1/3 VDD crossings agree with the 2/3 VDD ones within 0.027 %.

## 2. Calibrated code at all 45 joint corners

Search: a 17-code window per corner, predicted from the measured tables of
record `061000` (`prewindows.py`, the formula of `analyze.py`; `ss/wcs/wcs` then
had codes 0 to 159). 765 units. 15 corners, all with R or C away from typical,
had no bracket of 16 MHz in the window; 61 more units next to the predicted
code (`predict_topup.py`) bracketed them. `analyze.py cal` accepted the merged
826 units. A code is accepted only when both neighbours are measured and bracket
16 MHz. All 45 codes (61 to 209) are interior; the largest residual is 0.104 %.
The 775 adjacent pairs among these units all fall in frequency, by 0.161 % to
0.272 %. Every measurement is in `cal_measured_mhz.json`.

| Corner (MOS/R/C) | Code | f at code - 1 / code / code + 1, MHz | Residual | Spare below / above |
|---|---:|---|---:|---|
| tt/typ/typ | 123 | 16.0414 / 16.0082 / 15.9740 | +0.051 % | 123 / 132 |
| tt/typ/bcs | 156 | 16.0427 / 16.0125 / 15.9826 | +0.078 % | 156 / 99 |
| tt/typ/wcs | 97 | 16.0379 / 16.0014 / 15.9638 | +0.009 % | 97 / 158 |
| tt/bcs/typ | 169 | 16.0301 / 16.0000 / 15.9704 | +0.000 % | 169 / 86 |
| tt/bcs/bcs | 208 | 16.0270 / 16.0007 / 15.9729 | +0.004 % | 208 / 47 |
| tt/bcs/wcs | 138 | 16.0403 / 16.0063 / 15.9717 | +0.039 % | 138 / 117 |
| tt/wcs/typ | 86 | 16.0261 / 15.9893 / 15.9530 | -0.067 % | 86 / 169 |
| tt/wcs/bcs | 114 | 16.0385 / 16.0062 / 15.9722 | +0.039 % | 114 / 141 |
| tt/wcs/wcs | 63 | 16.0545 / 16.0135 / 15.9707 | +0.084 % | 63 / 192 |
| ff/typ/typ | 125 | 16.0322 / 15.9986 / 15.9644 | -0.008 % | 125 / 130 |
| ff/typ/bcs | 158 | 16.0344 / 16.0033 / 15.9741 | +0.021 % | 158 / 97 |
| ff/typ/wcs | 99 | 16.0290 / 15.9910 / 15.9537 | -0.057 % | 99 / 156 |
| ff/bcs/typ | 171 | 16.0161 / 15.9855 / 15.9553 | -0.091 % | 171 / 84 |
| ff/bcs/bcs | 209 | 16.0391 / 16.0114 / 15.9844 | +0.072 % | 209 / 46 |
| ff/bcs/wcs | 140 | 16.0249 / 15.9911 / 15.9570 | -0.056 % | 140 / 115 |
| ff/wcs/typ | 88 | 16.0215 / 15.9852 / 15.9472 | -0.092 % | 88 / 167 |
| ff/wcs/bcs | 116 | 16.0360 / 16.0021 / 15.9687 | +0.013 % | 116 / 139 |
| ff/wcs/wcs | 65 | 16.0487 / 16.0081 / 15.9662 | +0.051 % | 65 / 190 |
| ss/typ/typ | 121 | 16.0359 / 16.0028 / 15.9681 | +0.017 % | 121 / 134 |
| ss/typ/bcs | 154 | 16.0384 / 16.0089 / 15.9790 | +0.056 % | 154 / 101 |
| ss/typ/wcs | 95 | 16.0329 / 15.9959 / 15.9587 | -0.025 % | 95 / 160 |
| ss/bcs/typ | 167 | 16.0335 / 16.0035 / 15.9728 | +0.022 % | 167 / 88 |
| ss/bcs/bcs | 206 | 16.0312 / 16.0045 / 15.9781 | +0.028 % | 206 / 49 |
| ss/bcs/wcs | 136 | 16.0426 / 16.0079 / 15.9747 | +0.049 % | 136 / 119 |
| ss/wcs/typ | 83 | 16.0485 / 16.0120 / 15.9749 | +0.075 % | 83 / 172 |
| ss/wcs/bcs | 112 | 16.0246 / 15.9924 / 15.9595 | -0.047 % | 112 / 143 |
| ss/wcs/wcs | 61 | 16.0411 / 15.9995 / 15.9590 | -0.003 % | 61 / 194 |
| fs/typ/typ | 124 | 16.0377 / 16.0040 / 15.9699 | +0.025 % | 124 / 131 |
| fs/typ/bcs | 157 | 16.0384 / 16.0096 / 15.9787 | +0.060 % | 157 / 98 |
| fs/typ/wcs | 98 | 16.0342 / 15.9962 / 15.9590 | -0.024 % | 98 / 157 |
| fs/bcs/typ | 170 | 16.0242 / 15.9942 / 15.9637 | -0.037 % | 170 / 85 |
| fs/bcs/bcs | 209 | 16.0202 / 15.9935 / 15.9667 | -0.040 % | 209 / 46 |
| fs/bcs/wcs | 139 | 16.0324 / 15.9996 / 15.9662 | -0.002 % | 139 / 116 |
| fs/wcs/typ | 87 | 16.0252 / 15.9883 / 15.9509 | -0.073 % | 87 / 168 |
| fs/wcs/bcs | 115 | 16.0381 / 16.0052 / 15.9716 | +0.033 % | 115 / 140 |
| fs/wcs/wcs | 64 | 16.0524 / 16.0106 / 15.9695 | +0.066 % | 64 / 191 |
| sf/typ/typ | 122 | 16.0399 / 16.0059 / 15.9721 | +0.037 % | 122 / 133 |
| sf/typ/bcs | 155 | 16.0418 / 16.0113 / 15.9818 | +0.071 % | 155 / 100 |
| sf/typ/wcs | 96 | 16.0379 / 15.9994 / 15.9622 | -0.004 % | 96 / 159 |
| sf/bcs/typ | 168 | 16.0327 / 16.0025 / 15.9727 | +0.016 % | 168 / 87 |
| sf/bcs/bcs | 207 | 16.0293 / 16.0025 / 15.9766 | +0.016 % | 207 / 48 |
| sf/bcs/wcs | 137 | 16.0420 / 16.0085 / 15.9742 | +0.053 % | 137 / 118 |
| sf/wcs/typ | 85 | 16.0192 / 15.9834 / 15.9463 | -0.104 % | 85 / 170 |
| sf/wcs/bcs | 113 | 16.0330 / 16.0000 / 15.9676 | -0.000 % | 113 / 142 |
| sf/wcs/wcs | 62 | 16.0494 / 16.0085 / 15.9670 | +0.053 % | 62 / 193 |

## 3. Supply, code held, real against ideal switches

Each corner holds its code of section 2 at 1.08, 1.20 and 1.32 V. Real and ideal
runs differ only in the bank's switches (ideal: 1 S when on, 1 nS off, no
capacitance; the trim-node allowance stays). Error is relative to the same
curve's 1.20 V value; span is error at 1.32 V minus error at 1.08 V.

Real switches: span 0.427 to 0.512 %. Ideal: 0.375 to 0.396 %. The difference,
0.042 to 0.125 percentage points, is 10 to 24 % of the real span. This is the
supply sensitivity of the ideal-comparator bench, not of the oscillator: the
comparators and driver do not move with the supply as real ones would.

The held-code runs were submitted before the 61 top-up units returned, using
extrapolated codes for those 15 corners. All 45 codes equal the measured
calibration, and `analyze.py final` checks each report's code against it.

| Corner | Code | Real: f at 1.08 / 1.20 / 1.32 V, MHz | Real error 1.08 / 1.32 | Ideal: f at 1.08 / 1.20 / 1.32 V, MHz | Ideal error 1.08 / 1.32 | Span real / ideal / difference, % |
|---|---:|---|---|---|---|---|
| tt/typ/typ | 123 | 15.9682 / 16.0082 / 16.0420 | -0.250 % / +0.211 % | 18.3921 / 18.4317 / 18.4639 | -0.214 % / +0.175 % | 0.461 / 0.389 / 0.072 |
| tt/typ/bcs | 156 | 15.9750 / 16.0125 / 16.0461 | -0.234 % / +0.209 % | 18.0920 / 18.1290 / 18.1619 | -0.204 % / +0.182 % | 0.444 / 0.386 / 0.058 |
| tt/typ/wcs | 97 | 15.9608 / 16.0014 / 16.0376 | -0.254 % / +0.226 % | 18.6516 / 18.6908 / 18.7246 | -0.209 % / +0.181 % | 0.480 / 0.391 / 0.090 |
| tt/bcs/typ | 169 | 15.9636 / 16.0000 / 16.0337 | -0.228 % / +0.211 % | 17.8267 / 17.8632 / 17.8949 | -0.204 % / +0.177 % | 0.439 / 0.382 / 0.057 |
| tt/bcs/bcs | 208 | 15.9636 / 16.0007 / 16.0322 | -0.232 % / +0.197 % | 17.5385 / 17.5744 / 17.6064 | -0.204 % / +0.182 % | 0.429 / 0.386 / 0.042 |
| tt/bcs/wcs | 138 | 15.9671 / 16.0063 / 16.0401 | -0.245 % / +0.211 % | 18.0841 / 18.1222 / 18.1543 | -0.210 % / +0.177 % | 0.456 / 0.387 / 0.069 |
| tt/wcs/typ | 86 | 15.9477 / 15.9893 / 16.0263 | -0.260 % / +0.232 % | 18.9547 / 18.9947 / 19.0285 | -0.211 % / +0.178 % | 0.492 / 0.389 / 0.103 |
| tt/wcs/bcs | 114 | 15.9652 / 16.0062 / 16.0413 | -0.256 % / +0.219 % | 18.6485 / 18.6876 / 18.7204 | -0.209 % / +0.175 % | 0.475 / 0.385 / 0.090 |
| tt/wcs/wcs | 63 | 15.9710 / 16.0135 / 16.0495 | -0.265 % / +0.225 % | 19.2846 / 19.3254 / 19.3596 | -0.211 % / +0.177 % | 0.490 / 0.388 / 0.102 |
| ff/typ/typ | 125 | 15.9603 / 15.9986 / 16.0330 | -0.240 % / +0.215 % | 18.2902 / 18.3287 / 18.3625 | -0.210 % / +0.184 % | 0.455 / 0.395 / 0.060 |
| ff/typ/bcs | 158 | 15.9656 / 16.0033 / 16.0372 | -0.236 % / +0.212 % | 18.0014 / 18.0396 / 18.0728 | -0.212 % / +0.184 % | 0.447 / 0.396 / 0.051 |
| ff/typ/wcs | 99 | 15.9498 / 15.9910 / 16.0260 | -0.257 % / +0.219 % | 18.5342 / 18.5738 / 18.6069 | -0.213 % / +0.178 % | 0.476 / 0.391 / 0.085 |
| ff/bcs/typ | 171 | 15.9487 / 15.9855 / 16.0186 | -0.230 % / +0.207 % | 17.7402 / 17.7776 / 17.8074 | -0.210 % / +0.168 % | 0.437 / 0.378 / 0.059 |
| ff/bcs/bcs | 209 | 15.9762 / 16.0114 / 16.0446 | -0.220 % / +0.207 % | 17.5008 / 17.5378 / 17.5667 | -0.211 % / +0.165 % | 0.427 / 0.376 / 0.051 |
| ff/bcs/wcs | 140 | 15.9508 / 15.9911 / 16.0250 | -0.252 % / +0.212 % | 17.9851 / 18.0236 / 18.0547 | -0.213 % / +0.173 % | 0.464 / 0.386 / 0.077 |
| ff/wcs/typ | 88 | 15.9443 / 15.9852 / 16.0208 | -0.256 % / +0.223 % | 18.8344 / 18.8745 / 18.9080 | -0.212 % / +0.178 % | 0.479 / 0.390 / 0.089 |
| ff/wcs/bcs | 116 | 15.9619 / 16.0021 / 16.0370 | -0.251 % / +0.218 % | 18.5441 / 18.5830 / 18.6154 | -0.209 % / +0.175 % | 0.469 / 0.384 / 0.086 |
| ff/wcs/wcs | 65 | 15.9645 / 16.0081 / 16.0435 | -0.273 % / +0.221 % | 19.1469 / 19.1878 / 19.2222 | -0.213 % / +0.179 % | 0.494 / 0.392 / 0.101 |
| ss/typ/typ | 121 | 15.9634 / 16.0028 / 16.0366 | -0.246 % / +0.211 % | 18.4970 / 18.5359 / 18.5697 | -0.210 % / +0.183 % | 0.457 / 0.392 / 0.065 |
| ss/typ/bcs | 154 | 15.9720 / 16.0089 / 16.0428 | -0.231 % / +0.212 % | 18.1824 / 18.2216 / 18.2514 | -0.215 % / +0.164 % | 0.442 / 0.379 / 0.063 |
| ss/typ/wcs | 95 | 15.9564 / 15.9959 / 16.0320 | -0.247 % / +0.226 % | 18.7698 / 18.8095 / 18.8419 | -0.211 % / +0.173 % | 0.473 / 0.383 / 0.090 |
| ss/bcs/typ | 167 | 15.9660 / 16.0035 / 16.0361 | -0.234 % / +0.203 % | 17.9148 / 17.9528 / 17.9833 | -0.211 % / +0.170 % | 0.438 / 0.381 / 0.057 |
| ss/bcs/bcs | 206 | 15.9679 / 16.0045 / 16.0368 | -0.228 % / +0.202 % | 17.6148 / 17.6525 / 17.6822 | -0.213 % / +0.168 % | 0.431 / 0.382 / 0.049 |
| ss/bcs/wcs | 136 | 15.9701 / 16.0079 / 16.0430 | -0.236 % / +0.220 % | 18.1825 / 18.2225 / 18.2539 | -0.219 % / +0.172 % | 0.456 / 0.392 / 0.064 |
| ss/wcs/typ | 83 | 15.9723 / 16.0120 / 16.0501 | -0.248 % / +0.238 % | 19.1384 / 19.1802 / 19.2139 | -0.218 % / +0.176 % | 0.486 / 0.393 / 0.092 |
| ss/wcs/bcs | 112 | 15.9549 / 15.9924 / 16.0280 | -0.235 % / +0.222 % | 18.7548 / 18.7947 / 18.8276 | -0.212 % / +0.175 % | 0.457 / 0.387 / 0.070 |
| ss/wcs/wcs | 61 | 15.9591 / 15.9995 / 16.0367 | -0.253 % / +0.232 % | 19.4236 / 19.4632 / 19.5003 | -0.204 % / +0.190 % | 0.485 / 0.394 / 0.091 |
| fs/typ/typ | 124 | 15.9650 / 16.0040 / 16.0395 | -0.244 % / +0.222 % | 18.3424 / 18.3806 / 18.4130 | -0.208 % / +0.177 % | 0.466 / 0.384 / 0.082 |
| fs/typ/bcs | 157 | 15.9709 / 16.0096 / 16.0429 | -0.242 % / +0.208 % | 18.0466 / 18.0838 / 18.1158 | -0.206 % / +0.177 % | 0.450 / 0.382 / 0.067 |
| fs/typ/wcs | 98 | 15.9556 / 15.9962 / 16.0313 | -0.254 % / +0.219 % | 18.5929 / 18.6314 / 18.6654 | -0.207 % / +0.183 % | 0.473 / 0.389 / 0.084 |
| fs/bcs/typ | 170 | 15.9555 / 15.9942 / 16.0274 | -0.242 % / +0.208 % | 17.7824 / 17.8203 / 17.8510 | -0.213 % / +0.172 % | 0.450 / 0.385 / 0.065 |
| fs/bcs/bcs | 209 | 15.9562 / 15.9935 / 16.0252 | -0.234 % / +0.198 % | 17.5008 / 17.5378 / 17.5667 | -0.211 % / +0.165 % | 0.432 / 0.376 / 0.056 |
| fs/bcs/wcs | 139 | 15.9604 / 15.9996 / 16.0324 | -0.245 % / +0.205 % | 18.0353 / 18.0704 / 18.1041 | -0.194 % / +0.187 % | 0.450 / 0.381 / 0.069 |
| fs/wcs/typ | 87 | 15.9476 / 15.9883 / 16.0248 | -0.254 % / +0.228 % | 18.8944 / 18.9347 / 18.9685 | -0.213 % / +0.179 % | 0.482 / 0.391 / 0.091 |
| fs/wcs/bcs | 115 | 15.9649 / 16.0052 / 16.0404 | -0.252 % / +0.220 % | 18.5953 / 18.6352 / 18.6678 | -0.214 % / +0.175 % | 0.471 / 0.389 / 0.082 |
| fs/wcs/wcs | 64 | 15.9690 / 16.0106 / 16.0477 | -0.260 % / +0.232 % | 19.2155 / 19.2569 / 19.2910 | -0.215 % / +0.177 % | 0.492 / 0.392 / 0.100 |
| sf/typ/typ | 122 | 15.9674 / 16.0059 / 16.0415 | -0.240 % / +0.222 % | 18.4449 / 18.4836 / 18.5173 | -0.209 % / +0.182 % | 0.463 / 0.392 / 0.071 |
| sf/typ/bcs | 155 | 15.9737 / 16.0113 / 16.0452 | -0.235 % / +0.212 % | 18.1367 / 18.1750 / 18.2055 | -0.211 % / +0.168 % | 0.447 / 0.379 / 0.068 |
| sf/typ/wcs | 96 | 15.9580 / 15.9994 / 16.0365 | -0.259 % / +0.232 % | 18.7107 / 18.7502 / 18.7837 | -0.211 % / +0.178 % | 0.491 / 0.389 / 0.102 |
| sf/bcs/typ | 168 | 15.9653 / 16.0025 / 16.0364 | -0.232 % / +0.212 % | 17.8711 / 17.9081 / 17.9383 | -0.207 % / +0.169 % | 0.444 / 0.375 / 0.068 |
| sf/bcs/bcs | 207 | 15.9669 / 16.0025 / 16.0352 | -0.223 % / +0.205 % | 17.5775 / 17.6133 / 17.6453 | -0.203 % / +0.182 % | 0.427 / 0.385 / 0.042 |
| sf/bcs/wcs | 137 | 15.9684 / 16.0085 / 16.0424 | -0.250 % / +0.212 % | 18.1340 / 18.1720 / 18.2042 | -0.209 % / +0.177 % | 0.463 / 0.386 / 0.076 |
| sf/wcs/typ | 85 | 15.9426 / 15.9834 / 16.0205 | -0.256 % / +0.232 % | 19.0157 / 19.0559 / 19.0899 | -0.211 % / +0.178 % | 0.487 / 0.389 / 0.098 |
| sf/wcs/bcs | 113 | 15.9605 / 16.0000 / 16.0353 | -0.247 % / +0.221 % | 18.7008 / 18.7406 / 18.7744 | -0.213 % / +0.180 % | 0.468 / 0.393 / 0.075 |
| sf/wcs/wcs | 62 | 15.9640 / 16.0085 / 16.0459 | -0.278 % / +0.234 % | 19.3538 / 19.3947 / 19.4287 | -0.211 % / +0.175 % | 0.512 / 0.386 / 0.125 |

## 4. Mismatch at the segment boundary

The mismatch and nominal-control requests cover `tt/typ/typ` at codes 126–129.
The transition from 127 to 128 switches one 16-unit block on and 15 fine
units off. Both requests specify 25 °C, 1.2 V, 30 samples, seed 20251229
and `seed_scope: shared`. The model sections used in the historical runs
are unverified. Their per-sample decks are unavailable, and both requests
at a given code identify the same `bench_mc.spice`.

**Pairing is unverified for this run.** Each code was submitted separately.
The retained grades contain the per-code frequencies and one replica probe
triple per sample. Verifying that a sample index represents the same draw
at all four codes requires the original per-code probe readings and seed
metadata. `same_index_steps_pct` preserves the original step calculations
for inspection. The mismatch step verdict is pending.

Frequency standard deviation across samples: 0.279 to 0.283 %.

| Probe | Mean | Standard deviation | Control standard deviation |
|---|---|---|---|
| replica `rppd`, kΩ | 39.757 | 0.126 | 0 |
| unit MIM, fF | 2.972 | 0.0215 | 0 |
| switch Ron, kΩ | 1.659 | 0.0425 | 0 |

`analyze.py final` and `collect.py` require one result for each of sample
indices 0–29 at each of the four codes in both the mismatch and control runs.
They retain the four probe readings at every code. For each sample and probe,
the range across codes divided by the largest absolute reading must be at
most `1e-7` (0.1 ppm), with a spread of zero for four zero readings. This
tolerance allows for solver noise and is well below the percent-scale
replica variation between samples. At every code, each mismatch sample's
probe readings must match only its own sample at the lowest code within
that tolerance. At each fixed code, the control replica readings must
also agree across sample indices within the same tolerance.
At each index the reported ngspice, process and mismatch seeds must agree
across codes. The grader saves those three seeds alongside the readings
and requires distinct ngspice and mismatch seeds across mismatch draws.
The probes check three replica devices. Pairing of the other devices relies
on the shared seeds and identical deck.

At code 128, the reported control frequency is 16.010164 MHz and the default TT
sweep is 15.841776 MHz. The control is 1.063–1.084 % higher across codes
126–129. The archived request and deck hashes match the regenerated files.
They specify the same nominal model sections, temperature, supply and solver
settings. The control deck adds electrically isolated probes and saved
vectors, and its request uses a Monte Carlo schedule with nominal model
sections. The offset remains unexplained. Interpreting these frequencies
as a measured mismatch-off reference requires the executed section evidence.

One shard of code 129 (15 samples) was lost to a Spot reclaim and rerun with
`--resume`.

## Operating note

The first launch of default codes 160 to 255 (`klt-sim-0983d3e38cbd`) never
started. It was absent from the fleet's job and reservation lists, was
cancelled, and `--resume` submitted a replacement.

## Reproducing

From `sim/trim-bank`, `make_requests.py cal <this dir>` and
`make_requests.py hold <this dir>` regenerate the calibration, supply and
mismatch requests; their hashes matched `provenance.json` when this was written.
With the original campaign reports and exact submitted requests available,
`python3 records/20261230-091500-5405ba6/collect.py _build/ce744b2` rebuilds
the sweep tables and grades from the default and refined reports. It combines
the usable measurements in the separate `cal` and `cal_topup` reports to
select all 45 held codes and the MC boundary. Each supply report must contain
the newly selected code at each corner. The collector hashes the report and
request bytes it checks.

For a verified MC comparison, keep the per-sample `artifacts.deck` files
referenced by the reports under the campaign’s `hold` directory. The grader
checks the MOS, resistor and capacitor `.lib` cards in each deck and records
its SHA-256. A conflicting section rejects the comparison. A missing deck
leaves the comparison unverified and withholds the step verdicts.

## What this record does not show

- Anything about the merged #4 core: how the bank connects to `cap`, the final
  timing capacitance, or any result on that circuit. #5 stays open for this.
- Anything extracted. The parasitic loads are the allowances of record 0005.
- Mismatch at corners other than `tt/typ/typ`, or at other block boundaries.
- Temperatures other than 25 °C.
