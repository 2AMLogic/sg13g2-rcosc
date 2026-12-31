# Trim span repair at schematic stage (#49)

**Schematic only, lumped wiring allowances. No layout, DRC, LVS or extraction was made.** All runs are at 25 °C, 1.20 V, 20 fF output load, on the integrated transistor-level core (`design/rcosc_core.spice`) with the real 511-unit bank. Frequency is 20 cycles between output rising half-supply crossings 10 and 30. "Timing" is the lumped capacitance on the timing pin and "node" the lumped capacitance on each switched bottom plate.

With 1.50 µm trim units and a 9.5 µm fixed MIM, in place of 1.35 µm and 10.5 µm, every one of the 45 MOS × R × C corners has f(0)/f(255) ≥ 1.73 and an interior selected code within 0.5 % of 16 MHz.

## Verdicts, span and C4 graded separately

| Unit µm / L µm / timing fF / node fF | Min ratio | Max ratio | Corners below 1.73 | Span | Codes | C4 failures | C4 |
|---|---:|---:|---:|---|---|---:|---|
| 1.35 / 10.5 / 50 / 0.27 | 1.6251 (ss/bcs/bcs) | 1.7337 (ff/wcs/wcs) | 43 | FAIL | 26–241 | 0 | PASS |
| 1.50 / 9.5 / 50 / 0.27 | 1.8190 (ss/bcs/bcs) | 1.9656 (ff/wcs/wcs) | 0 | PASS | 30–198 | 0 | PASS |
| 1.50 / 9.5 / 150 / 0.27 | 1.7273 (ss/bcs/bcs) | 1.8647 (ff/wcs/wcs) | 1 | FAIL | 0–160 | 1 | FAIL |
| 1.50 / 9.5 / 150 / 0.81 | 1.5430 (ss/bcs/bcs) | 1.6541 (ff/wcs/wcs) | 45 | FAIL | 0–113 | 19 | FAIL |

Rows one and two carry the baseline allowances (50 fF timing, 0.27 fF node). Rows three and four are stresses on the revised values. At 150 fF on the timing pin ss/bcs/bcs falls to 1.7273 and ss/wcs/wcs selects code 0. With 150 fF and three times the node allowance, both checks fail. **The revision's margin does not cover an arbitrary layout: the extraction decides.**

## Baseline reproduction

The 1.35 µm / 10.5 µm rows were re-run here: ratios 1.6251 (ss/bcs/bcs) to 1.7337 (ff/wcs/wcs), 43 of 45 below 1.73, codes 26 to 241, as recorded in `../20261230-131945-5c49ccb/`.

Endpoint extrema, baseline: f0 min 17.15354 MHz at ss/wcs/wcs; f0 max 25.81284 MHz at ff/bcs/bcs; f255 min 10.03725 MHz at ss/wcs/wcs; f255 max 15.65426 MHz at ff/bcs/bcs.

Endpoint extrema, revised: f0 min 17.76522 MHz at ss/wcs/wcs; f0 max 26.57394 MHz at ff/bcs/bcs; f255 min 9.19502 MHz at ss/wcs/wcs; f255 max 14.35547 MHz at ff/bcs/bcs.

## Effect of timing-route and bank loads

Three reference corners (tt/typ/typ, ff/bcs/bcs, ss/wcs/wcs), one configuration per row. Codes are the range of the three selections; code 0 or 255 with a large residual means 16 MHz was out of reach. The 17.37 fF and 33.8 Ω values are the extraction of the core's timing route alone (`layout/timing_node/`). The bank wiring has **not** been extracted, so the 50 fF and 0.27 fF allowances remain unverified, including how capacitance distributes across switched nodes (every node carries the same value here).

| Unit µm | MIM L µm | Timing fF | Node fF | Series Ω | Min / max ratio | f(0) MHz fast | f(255) MHz fast | Codes | Max \|res\| % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.35 | 10.5 | 50 | 0.27 | 0 | 1.6489 / 1.7090 | 25.8128 | 15.6543 | 26–241 | 0.086 |
| 1.35 | 10.5 | 0 | 0.27 | 0 | 1.6924 / 1.7506 | 27.4979 | 16.2474 | 45–255 | 1.546 |
| 1.35 | 10.5 | 17.37 | 0.27 | 0 | 1.6767 / 1.7356 | 26.8875 | 16.0363 | 38–255 | 0.227 |
| 1.35 | 10.5 | 17.37 | 0.27 | 33.8 | 1.6761 / 1.7351 | 26.8931 | 16.0448 | 38–255 | 0.280 |
| 1.35 | 10.5 | 100 | 0.27 | 0 | 1.6106 / 1.6718 | 24.3259 | 15.1033 | 7–217 | 0.119 |
| 1.35 | 10.5 | 150 | 0.27 | 0 | 1.5766 / 1.6385 | 23.0036 | 14.5904 | 0–193 | 3.183 |
| 1.35 | 10.5 | 50 | 0 | 0 | 1.7989 / 1.8541 | 29.1561 | 16.2080 | 59–255 | 1.300 |
| 1.35 | 10.5 | 50 | 0.442 | 0 | 1.5798 / 1.6399 | 24.2690 | 15.3622 | 4–227 | 0.112 |
| 1.35 | 10.5 | 50 | 0.81 | 0 | 1.4724 / 1.5297 | 21.8676 | 14.8520 | 0–198 | 8.585 |
| 1.50 | 9.5 | 50 | 0.27 | 0 | 1.8511 / 1.9320 | 26.5739 | 14.3555 | 30–198 | 0.083 |
| 1.50 | 9.5 | 17.37 | 0.27 | 33.8 | 1.8879 / 1.9677 | 27.7225 | 14.6845 | 40–210 | 0.099 |
| 1.50 | 9.5 | 100 | 0.27 | 0 | 1.7995 / 1.8816 | 24.9990 | 13.8918 | 15–179 | 0.092 |
| 1.50 | 9.5 | 150 | 0.27 | 0 | 1.7539 / 1.8364 | 23.6035 | 13.4575 | 0–160 | 0.091 |
| 1.50 | 9.5 | 50 | 0.442 | 0 | 1.7603 / 1.8410 | 24.7996 | 14.0880 | 12–184 | 0.074 |
| 1.50 | 9.5 | 150 | 0.81 | 0 | 1.5599 / 1.6356 | 19.9699 | 12.8021 | 0–113 | 15.011 |

Capacitance on the timing pin lowers both endpoints, the ratio and the selected codes. Capacitance on the bottom plates lowers the ratio faster: 0.27 → 0.442 fF per node costs about 4 % of ratio and 0.81 fF about 10 %. The series 33.8 Ω changes the ratio by less than 0.1 %.

## Screen of the two values

| Unit µm | MIM L µm | Min / max ratio |
|---:|---:|---:|
| 1.45 | 10.5 | 1.7573 / 1.8267 |
| 1.45 | 9.5 | 1.7917 / 1.8672 |
| 1.45 | 8.5 | 1.8293 / 1.9120 |
| 1.50 | 10.5 | 1.8144 / 1.8887 |
| 1.50 | 9.5 | 1.8511 / 1.9320 |
| 1.50 | 8.5 | 1.8913 / 1.9799 |
| 1.55 | 10.5 | 1.8734 / 1.9527 |
| 1.55 | 9.5 | 1.9126 / 1.9990 |
| 1.55 | 8.5 | 1.9555 / 2.0501 |

1.50 µm / 9.5 µm was chosen over the other rows for reserve at both code limits (codes 30 to 198 at the baseline allowances) while keeping ratio margin.

## All 256 codes at the reference corners (revised)

| MOS / R / C | Smallest step % | Largest step % | Nearest code of 256 | MHz |
|---|---:|---:|---:|---:|
| tt/typ/typ | 0.1837 | 0.3550 | 94 | 16.01330 |
| ff/bcs/bcs | 0.1789 | 0.3366 | 198 | 15.98724 |
| ss/wcs/wcs | 0.1873 | 0.3694 | 30 | 15.99055 |

Every adjacent step lowers the frequency and is below 0.5 %. The nearest code over all 256 equals the selection made from the five-code window. Twelve runs with all 511 cells instantiated (codes 0, 127, 128, 255) differ from the grouped circuit by at most 0.000101 %.

For the other 42 corners the selection rests on the measured neighbours on both sides of 16 MHz plus that monotonic behaviour at the three reference corners. They were not swept over all 256 codes.

## Revised circuit, 45 corners

| MOS / R / C | f(0) MHz | f(255) MHz | Difference MHz | Ratio | Code | Selected MHz | Residual % | code / 255−code |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tt/typ/typ | 21.34143 | 11.25445 | 10.08698 | 1.8963 | 94 | 16.01330 | +0.0832 | 94 / 161 |
| tt/typ/bcs | 22.44368 | 12.18152 | 10.26216 | 1.8424 | 121 | 16.00811 | +0.0507 | 121 / 134 |
| tt/typ/wcs | 20.36073 | 10.46209 | 9.89863 | 1.9461 | 73 | 15.99318 | -0.0426 | 73 / 182 |
| tt/bcs/typ | 23.43161 | 12.39191 | 11.03970 | 1.8909 | 132 | 16.00944 | +0.0590 | 132 / 123 |
| tt/bcs/bcs | 24.63506 | 13.40879 | 11.22627 | 1.8372 | 164 | 15.99156 | -0.0527 | 164 / 91 |
| tt/bcs/wcs | 22.36049 | 11.52243 | 10.83806 | 1.9406 | 107 | 16.00277 | +0.0173 | 107 / 148 |
| tt/wcs/typ | 19.60236 | 10.31202 | 9.29034 | 1.9009 | 63 | 16.00859 | +0.0537 | 63 / 192 |
| tt/wcs/bcs | 20.61982 | 11.16429 | 9.45553 | 1.8469 | 86 | 16.01267 | +0.0792 | 86 / 169 |
| tt/wcs/wcs | 18.69745 | 9.58388 | 9.11357 | 1.9509 | 45 | 15.98856 | -0.0715 | 45 / 210 |
| ff/typ/typ | 23.04009 | 12.05901 | 10.98109 | 1.9106 | 123 | 15.98535 | -0.0916 | 123 / 132 |
| ff/typ/bcs | 24.24404 | 13.06112 | 11.18291 | 1.8562 | 153 | 15.99686 | -0.0196 | 153 / 102 |
| ff/typ/wcs | 21.96945 | 11.20329 | 10.76616 | 1.9610 | 98 | 16.01908 | +0.1192 | 98 / 157 |
| ff/bcs/typ | 25.26119 | 13.25792 | 12.00328 | 1.9054 | 162 | 16.01748 | +0.1093 | 162 / 93 |
| ff/bcs/bcs | 26.57394 | 14.35547 | 12.21847 | 1.8511 | 198 | 15.98724 | -0.0798 | 198 / 57 |
| ff/bcs/wcs | 24.09366 | 12.32025 | 11.77341 | 1.9556 | 134 | 16.01536 | +0.0960 | 134 / 121 |
| ff/wcs/typ | 21.19154 | 11.06532 | 10.12623 | 1.9151 | 90 | 15.99479 | -0.0326 | 90 / 165 |
| ff/wcs/bcs | 22.30448 | 11.98791 | 10.31657 | 1.8606 | 116 | 16.00746 | +0.0466 | 116 / 139 |
| ff/wcs/wcs | 20.20240 | 10.27778 | 9.92462 | 1.9656 | 69 | 15.99460 | -0.0338 | 69 / 186 |
| ss/typ/typ | 20.26057 | 10.79052 | 9.47005 | 1.8776 | 77 | 15.98527 | -0.0920 | 77 / 178 |
| ss/typ/bcs | 21.29144 | 11.67002 | 9.62142 | 1.8245 | 102 | 15.98086 | -0.1196 | 102 / 153 |
| ss/typ/wcs | 19.34284 | 10.03796 | 9.30488 | 1.9270 | 57 | 15.99385 | -0.0384 | 57 / 198 |
| ss/bcs/typ | 22.23977 | 11.88051 | 10.35926 | 1.8720 | 113 | 16.00915 | +0.0572 | 113 / 142 |
| ss/bcs/bcs | 23.36476 | 12.84485 | 10.51992 | 1.8190 | 143 | 15.98336 | -0.1040 | 143 / 112 |
| ss/bcs/wcs | 21.23790 | 11.05497 | 10.18293 | 1.9211 | 90 | 15.99335 | -0.0416 | 90 / 165 |
| ss/wcs/typ | 18.61254 | 9.88672 | 8.72581 | 1.8826 | 47 | 15.98398 | -0.1002 | 47 / 208 |
| ss/wcs/bcs | 19.56444 | 10.69549 | 8.86895 | 1.8292 | 68 | 15.99410 | -0.0369 | 68 / 187 |
| ss/wcs/wcs | 17.76522 | 9.19502 | 8.57020 | 1.9320 | 30 | 15.99055 | -0.0590 | 30 / 225 |
| fs/typ/typ | 21.89681 | 11.56315 | 10.33366 | 1.8937 | 104 | 16.01981 | +0.1238 | 104 / 151 |
| fs/typ/bcs | 23.02423 | 12.51410 | 10.51013 | 1.8399 | 133 | 15.98584 | -0.0885 | 133 / 122 |
| fs/typ/wcs | 20.89345 | 10.75026 | 10.14319 | 1.9435 | 82 | 16.00123 | +0.0077 | 82 / 173 |
| fs/bcs/typ | 23.97981 | 12.70139 | 11.27842 | 1.8880 | 143 | 15.98265 | -0.1085 | 143 / 112 |
| fs/bcs/bcs | 25.20702 | 13.74148 | 11.46554 | 1.8344 | 175 | 16.00926 | +0.0579 | 175 / 80 |
| fs/bcs/wcs | 22.88725 | 11.81171 | 11.07555 | 1.9377 | 116 | 16.01429 | +0.0893 | 116 / 139 |
| fs/wcs/typ | 20.15641 | 10.61671 | 9.53971 | 1.8986 | 73 | 16.00645 | +0.0403 | 73 / 182 |
| fs/wcs/bcs | 21.19975 | 11.49288 | 9.70687 | 1.8446 | 97 | 16.01892 | +0.1183 | 97 / 158 |
| fs/wcs/wcs | 19.22822 | 9.86793 | 9.36029 | 1.9486 | 54 | 15.98795 | -0.0753 | 54 / 201 |
| sf/typ/typ | 21.20813 | 11.19457 | 10.01355 | 1.8945 | 92 | 16.00567 | +0.0355 | 92 / 163 |
| sf/typ/bcs | 22.30306 | 12.11652 | 10.18654 | 1.8407 | 119 | 15.99238 | -0.0476 | 119 / 136 |
| sf/typ/wcs | 20.23402 | 10.40661 | 9.82741 | 1.9443 | 71 | 15.99364 | -0.0398 | 71 / 184 |
| sf/bcs/typ | 23.30188 | 12.33431 | 10.96757 | 1.8892 | 130 | 16.00652 | +0.0407 | 130 / 125 |
| sf/bcs/bcs | 24.49817 | 13.34628 | 11.15190 | 1.8356 | 161 | 16.01566 | +0.0979 | 161 / 94 |
| sf/bcs/wcs | 22.23693 | 11.46899 | 10.76794 | 1.9389 | 105 | 16.00718 | +0.0449 | 105 / 150 |
| sf/wcs/typ | 19.46793 | 10.25100 | 9.21693 | 1.8991 | 61 | 15.99735 | -0.0166 | 61 / 194 |
| sf/wcs/bcs | 20.47785 | 11.09799 | 9.37986 | 1.8452 | 84 | 15.99248 | -0.0470 | 84 / 171 |
| sf/wcs/wcs | 18.56979 | 9.52737 | 9.04242 | 1.9491 | 43 | 15.98634 | -0.0854 | 43 / 212 |

## Baseline, 45 corners

| MOS / R / C | f(0) MHz | f(255) MHz | Difference MHz | Ratio | Code | Selected MHz | Residual % | code / 255−code |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tt/typ/typ | 20.66216 | 12.28095 | 8.38121 | 1.6825 | 108 | 16.01015 | +0.0634 | 108 / 147 |
| tt/typ/bcs | 21.81148 | 13.27952 | 8.53196 | 1.6425 | 144 | 15.98830 | -0.0731 | 144 / 111 |
| tt/typ/wcs | 19.64698 | 11.42659 | 8.22039 | 1.7194 | 80 | 16.01004 | +0.0627 | 80 / 175 |
| tt/bcs/typ | 22.68981 | 13.51785 | 9.17196 | 1.6785 | 157 | 15.98775 | -0.0765 | 157 / 98 |
| tt/bcs/bcs | 23.94477 | 14.61248 | 9.33229 | 1.6387 | 198 | 15.99666 | -0.0209 | 198 / 57 |
| tt/bcs/wcs | 21.58059 | 12.58072 | 8.99987 | 1.7154 | 124 | 15.99121 | -0.0549 | 124 / 131 |
| tt/wcs/typ | 18.97567 | 11.25571 | 7.71996 | 1.6859 | 69 | 15.98828 | -0.0732 | 69 / 186 |
| tt/wcs/bcs | 20.03621 | 12.17409 | 7.86212 | 1.6458 | 99 | 16.00203 | +0.0127 | 99 / 156 |
| tt/wcs/wcs | 18.03909 | 10.47020 | 7.56889 | 1.7229 | 45 | 15.98393 | -0.1004 | 45 / 210 |
| ff/typ/typ | 22.29218 | 13.16726 | 9.12492 | 1.6930 | 144 | 16.00727 | +0.0454 | 144 / 111 |
| ff/typ/bcs | 23.54605 | 14.24746 | 9.29859 | 1.6526 | 184 | 15.99718 | -0.0177 | 184 / 71 |
| ff/typ/wcs | 21.18512 | 12.24379 | 8.94133 | 1.7303 | 113 | 15.98871 | -0.0706 | 113 / 142 |
| ff/bcs/typ | 24.44542 | 14.47176 | 9.97367 | 1.6892 | 195 | 15.99877 | -0.0077 | 195 / 60 |
| ff/bcs/bcs | 25.81284 | 15.65426 | 10.15858 | 1.6489 | 241 | 15.99753 | -0.0154 | 241 / 14 |
| ff/bcs/wcs | 23.23747 | 13.46037 | 9.77710 | 1.7264 | 158 | 16.01059 | +0.0662 | 158 / 97 |
| ff/wcs/typ | 20.50079 | 12.08559 | 8.41520 | 1.6963 | 103 | 15.98481 | -0.0950 | 103 / 152 |
| ff/wcs/bcs | 21.65947 | 13.08054 | 8.57892 | 1.6559 | 137 | 16.00187 | +0.0117 | 137 / 118 |
| ff/wcs/wcs | 19.47820 | 11.23536 | 8.24283 | 1.7337 | 75 | 16.00561 | +0.0351 | 75 / 180 |
| ss/typ/typ | 19.63148 | 11.76469 | 7.86679 | 1.6687 | 86 | 15.99792 | -0.0130 | 86 / 169 |
| ss/typ/bcs | 20.70775 | 12.71080 | 7.99695 | 1.6291 | 119 | 15.98764 | -0.0772 | 119 / 136 |
| ss/typ/wcs | 18.67996 | 10.95421 | 7.72575 | 1.7053 | 60 | 16.00188 | +0.0118 | 60 / 195 |
| ss/bcs/typ | 21.55318 | 12.94861 | 8.60457 | 1.6645 | 133 | 15.98477 | -0.0952 | 133 / 122 |
| ss/bcs/bcs | 22.72780 | 13.98531 | 8.74249 | 1.6251 | 171 | 15.99857 | -0.0089 | 171 / 84 |
| ss/bcs/wcs | 20.51400 | 12.06000 | 8.45400 | 1.7010 | 102 | 15.99857 | -0.0089 | 102 / 153 |
| ss/wcs/typ | 18.03168 | 10.78258 | 7.24909 | 1.6723 | 48 | 15.99015 | -0.0615 | 48 / 207 |
| ss/wcs/bcs | 19.02528 | 11.65297 | 7.37231 | 1.6327 | 76 | 15.98822 | -0.0736 | 76 / 179 |
| ss/wcs/wcs | 17.15354 | 10.03725 | 7.11630 | 1.7090 | 26 | 15.98624 | -0.0860 | 26 / 229 |
| fs/typ/typ | 21.20013 | 12.61472 | 8.58540 | 1.6806 | 121 | 16.00628 | +0.0392 | 121 / 134 |
| fs/typ/bcs | 22.37531 | 13.63832 | 8.73699 | 1.6406 | 158 | 16.00222 | +0.0139 | 158 / 97 |
| fs/typ/wcs | 20.16147 | 11.73858 | 8.42289 | 1.7175 | 92 | 15.99589 | -0.0257 | 92 / 163 |
| fs/bcs/typ | 23.22088 | 13.85159 | 9.36929 | 1.6764 | 170 | 15.98909 | -0.0682 | 170 / 85 |
| fs/bcs/bcs | 24.50047 | 14.97051 | 9.52996 | 1.6366 | 213 | 15.98728 | -0.0795 | 213 / 42 |
| fs/bcs/wcs | 22.08963 | 12.89331 | 9.19632 | 1.7133 | 135 | 16.01557 | +0.0973 | 135 / 120 |
| fs/wcs/typ | 19.51187 | 11.58561 | 7.92626 | 1.6841 | 81 | 16.01092 | +0.0682 | 81 / 174 |
| fs/wcs/bcs | 20.59928 | 12.52932 | 8.06996 | 1.6441 | 113 | 16.00793 | +0.0496 | 113 / 142 |
| fs/wcs/wcs | 18.55138 | 10.77826 | 7.77312 | 1.7212 | 56 | 15.99911 | -0.0056 | 56 / 199 |
| sf/typ/typ | 20.53640 | 12.21604 | 8.32036 | 1.6811 | 106 | 15.98607 | -0.0871 | 106 / 149 |
| sf/typ/bcs | 21.67844 | 13.20917 | 8.46926 | 1.6412 | 141 | 15.98782 | -0.0761 | 141 / 114 |
| sf/typ/wcs | 19.52757 | 11.36630 | 8.16127 | 1.7180 | 78 | 15.99212 | -0.0492 | 78 / 177 |
| sf/bcs/typ | 22.56761 | 13.45548 | 9.11212 | 1.6772 | 154 | 16.00036 | +0.0022 | 154 / 101 |
| sf/bcs/bcs | 23.81578 | 14.54497 | 9.27081 | 1.6374 | 195 | 16.00076 | +0.0047 | 195 / 60 |
| sf/bcs/wcs | 21.46447 | 12.52280 | 8.94167 | 1.7140 | 121 | 16.01261 | +0.0788 | 121 / 134 |
| sf/wcs/typ | 18.84852 | 11.18947 | 7.65905 | 1.6845 | 66 | 15.99524 | -0.0298 | 66 / 189 |
| sf/wcs/bcs | 19.90157 | 12.10227 | 7.79929 | 1.6444 | 96 | 15.99838 | -0.0102 | 96 / 159 |
| sf/wcs/wcs | 17.91860 | 10.40873 | 7.50987 | 1.7215 | 42 | 16.00183 | +0.0115 | 42 / 213 |

## Not done

- Layout, DRC, LVS, R+C extraction, and every check on an extracted netlist.
- Refined-solver sweep, supply sweep, mismatch at the carry, startup and jitter on the revised values. The earlier records cover the 1.35 µm bank only.
- Temperature other than 25 °C. Held-code drift belongs to #48.

## Provenance and replay

Recipe commit `ce60f8e` (generator and the pre-change netlist; the generator rewrites the unit size per configuration). ngspice-47, PDK store 0.3.0, `klt sim --backend batch`; model sections are `mos_*`, `res_*`, `cap_*` from the installed corner libraries as named in each deck. Worker hashes and report digests are in [provenance.json](provenance.json). `ngspice-evidence.tar.xz` holds every deck, request, report, unit record and log.

| Stage | Units (all passed) | Fleet job |
|---|---:|---|
| screen | 54 | `klt-sim-6c8d8dcc16e8` |
| loads | 90 | `klt-sim-56d24422f26d` |
| loadcal | 209 | `klt-sim-fff8999396e1` |
| range | 180 | `klt-sim-f7c3bdc7b3da` |
| cal | 450 | `klt-sim-ccc739af74ca` |
| stress | 180 | `klt-sim-f51349aaef40` |
| stresscal | 410 | `klt-sim-4fe54e3f39b5` |
| sweep | 768 | `klt-sim-31678dea1d61` |
| expanded | 12 | `klt-sim-7736e9bbd75e` |

Regrade from the committed tables, from `sim/trim-bank`:

```sh
python3 span_grade.py records/20261231-143026-ce60f8e | diff - records/20261231-143026-ce60f8e/grades.json
```

Re-run a stage from a checkout of `ce60f8e`, from `sim/trim-bank`, in the order screen, loads, loadcal, range, cal, stress, stresscal, sweep, expanded (each calibration, sweep or expanded stage reads an earlier stage's CSV):

```sh
export PDK_ROOT=$HOME/share/pdk
W=_build/span; S=range
python3 span_campaign.py $S $W
klt sim $W/$S/request.json --backend batch --wait-for-capacity 600 -o $W/$S/out --report-out $W/$S/report.json
python3 span_campaign.py collect $S $W
```
