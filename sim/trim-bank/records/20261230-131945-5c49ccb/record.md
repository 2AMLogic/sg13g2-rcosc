# Capacitor trim on the transistor-level oscillator

At 25 °C and 1.20 V, all 45 joint process corners reach 16 MHz between two measured operating codes. The nearest measured settings range from 26 to 241, with a maximum absolute frequency residual of 0.1005%. Every adjacent nominal step decreases frequency and meets the 0.5% limit in both solver sweeps.

## Circuit and timing capacitance

The oscillator is the merged #4 core. Its divider sets the comparator thresholds, its complementary comparators drive the latch, and its push-pull stages drive the timing resistor and output. The resistor is a 0.5 × 78 µm `rppd`. The bank connects its 511 MIM top plates to the core's `cap` port. Each bottom plate connects to its own 0.5 × 0.13 µm SG13 NMOS switch to ground. The 31 coarse and 15 fine lines receive ideal static drives. The characterized load on the clock output is 20 fF. [Transistor-level core netlist](../../../../design/rcosc_core.spice) · [Physical trim-bank netlist](../../../../design/netlist/rcosc_trim.spice)

The core already contains a fixed MIM at `cap`. The integrated instance sets its dimensions to 25.8 × 10.5 µm with `ctim_l=10.5u`. The typical intrinsic capacitance at the model reference temperature of 27 °C is 409.254 fF. A standalone instance uses the original 25.8 × 25.8 µm, or 1.002588 pF. A two-instance ngspice regression checks both values.

We first tried a 25.8 × 9 µm fixed MIM. Its 90 endpoint transients bracketed the target at 44 of 45 corners. At ff/bcs/bcs even code 255 ran at 16.27665 MHz. Increasing the length to 10.5 µm put the fastest code 255 at 15.65425 MHz and the slowest code 0 at 17.15354 MHz. The same ff/bcs/bcs and ss/wcs/wcs combinations set the fast and slow extrema respectively at **both** endpoints among all 45 combinations. [First sizing](sizing.csv) · [Final endpoints](range.csv)

Decision 0005 estimated a required per-corner frequency ratio of 1.73 from component spread, estimated comparator delay and a ±5% period allowance for layout. The measured `f(0)/f(255)` ratios on the final schematic are 1.6825, 1.6489, 1.7090 (typical, fastest, slowest). The 256 characterized codes cover the measured 45-corner spread under the stated loads. The original 1.73 design margin exceeds each measured ratio. The 256 physical units above code 255 stay open throughout this operating range. Any future use of codes 256–511 needs characterization. [Sizing assumptions](../../../../spec/decision-records/0005-trim-bank.md)

## Parasitic load estimates

The 50 fF on `cap` includes the core-route extraction of 17.37 fF and a 32.63 fF allowance for the added bank bus and vias. The hand-drawn core route also measured 33.8 Ω of distributed series resistance. These simulations model the lumped capacitance. The switched-bank routing still requires extraction. [Core-route extraction](../../../../layout/timing_node/README.md)

Each of the 511 bottom plates has 0.27 fF to ground in addition to the switch's modeled junction capacitance. This is approximately 10% of the typical 2.734 fF unit area capacitance. For scale, a 1.35 µm MIM with the minimum 0.60 µm Metal5 enclosure has a 2.55 × 2.55 µm bottom plate. Full overlap with grounded Metal4 at the PDK's 68 aF/µm² target gives 0.442 fF of parallel-plate capacitance before fringing. The 0.27 fF assumption budgets for partial overlap and fringe. Plate overlap and fringing depend on physical routing. [MIM.c enclosure rule](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/5cccb161f7492697cfa52eb14dc03beb00bdca9e/ihp-sg13g2/libs.tech/klayout/tech/drc/rule_decks/beol/6_11_mim.drc) · [SG13G2 process specification, §2.17](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/5cccb161f7492697cfa52eb14dc03beb00bdca9e/ihp-sg13g2/libs.doc/doc/SG13G2_os_process_spec.pdf)

| Separate stress test | Corner and code | Frequency (MHz) |
|---|---|---:|
| Core route alone, 17.37 fF at `cap` | ff/bcs/bcs, 255 | 16.03626 |
| 100 fF at `cap` | ss/wcs/wcs, 0 | 16.27880 |
| 0.44217 fF at every bottom plate, 50 fF at `cap` | ss/wcs/wcs, 0 | 16.17954 |

With the core route alone the fast endpoint misses 16 MHz by 36.26 kHz. The high-code margin therefore depends on capacitance added by the bank wiring. Each stress modifies one allowance at a time. [Load measurements](loads.csv)

## All-code sweeps

At each held code all nominal cells with the same gate voltage have identical excitations and initial conditions. The generator verifies every physical cell against the schematic netlist, then simulates one real cell per gate state and copies its timing-terminal current for the remaining cells in that state. This preserves current at the timing pin, including off-state loading and nonlinear switch behavior. A separate expanded bank instantiates every physical device at codes 0, 127, 128 and 255 at each of the three reference corners. The largest frequency difference between these 12 expansion checks and the grouped circuit is 0.000431%. [Expanded-bank crossings](expanded.csv)

An operating-point initial condition holds the timing node at zero before the transient starts. The frequency is 20 divided by the elapsed time from output rising half-supply crossing 10 to crossing 30. Falling crossings repeat that measurement independently. Across the integrated-core runs the greatest rising-versus-falling period difference is 0.016410% and the greatest difference between consecutive ten-period averages is 0.096963%. Each integrated-core supply run measures at half of its own supply.

| Solver | Maximum step | reltol | abstol | vntol | chgtol |
|---|---:|---:|---:|---:|---:|
| Default | 0.1 ns | 1e-4 | 1e-12 | 1e-8 | 1e-15 |
| Refined | 0.05 ns | 1e-5 | 1e-13 | 1e-9 | 1e-16 |

The signed step is `100 × (f[n] − f[n+1]) / f[n]`. The target is strictly positive and at most 0.5%. Each row covers every code 0–255 and all 255 adjacent pairs. The largest same-code change on tightening the solver was 0.006431%. [Default crossings](sweep.csv) · [Refined crossings](refined.csv)

| MOS / R / C | Solver | Code 0 / 255 (MHz) | Smallest step (%) | Largest step (%) | Largest-step pair |
|---|---|---:|---:|---:|---:|
| tt/typ/typ | default | 20.6622 / 12.2809 | 0.15802 | 0.26951 | 0 → 1 |
| tt/typ/typ | refined | 20.6614 / 12.2808 | 0.15783 | 0.26973 | 0 → 1 |
| ff/bcs/bcs | default | 25.8129 / 15.6543 | 0.15312 | 0.25670 | 0 → 1 |
| ff/bcs/bcs | refined | 25.8112 / 15.6535 | 0.15322 | 0.25629 | 0 → 1 |
| ss/wcs/wcs | default | 17.1535 / 10.0372 | 0.16141 | 0.28046 | 0 → 1 |
| ss/wcs/wcs | refined | 17.1538 / 10.0372 | 0.16132 | 0.28028 | 0 → 1 |

## Calibration at 25 °C, 1.20 V

For each of the 45 endpoint pairs, interpolation in period predicted an operating code. Five neighboring codes were simulated around each prediction. Each initial five-code window contained both measured neighbours of the selection. Selection minimizes absolute distance from 16 MHz among measured codes, with the lower code winning an exact tie. The frequencies on both sides of the selected code bracket 16 MHz. The table gives the signed residual relative to 16 MHz and spare codes down to 0 and up to 255. [Calibration measurements](cal.csv) · [Unrounded values](grades.json)

| MOS / R / C | Selected code | Previous / selected / next (MHz) | Residual (%) | Spare low / high |
|---|---:|---:|---:|---:|
| tt/typ/typ | 108 | 16.0435 / 16.0101 / 15.9770 | +0.0633 | 108 / 147 |
| tt/typ/bcs | 144 | 16.0178 / 15.9883 / 15.9589 | -0.0732 | 144 / 111 |
| tt/typ/wcs | 80 | 16.0471 / 16.0100 / 15.9732 | +0.0628 | 80 / 175 |
| tt/bcs/typ | 157 | 16.0177 / 15.9878 / 15.9580 | -0.0765 | 157 / 98 |
| tt/bcs/bcs | 198 | 16.0233 / 15.9967 / 15.9701 | -0.0209 | 198 / 57 |
| tt/bcs/wcs | 124 | 16.0245 / 15.9912 / 15.9581 | -0.0548 | 124 / 131 |
| tt/wcs/typ | 69 | 16.0247 / 15.9883 / 15.9520 | -0.0732 | 69 / 186 |
| tt/wcs/bcs | 99 | 16.0345 / 16.0020 / 15.9697 | +0.0127 | 99 / 156 |
| tt/wcs/wcs | 45 | 16.0244 / 15.9839 / 15.9436 | -0.1005 | 45 / 210 |
| ff/typ/typ | 144 | 16.0385 / 16.0073 / 15.9761 | +0.0454 | 144 / 111 |
| ff/typ/bcs | 184 | 16.0249 / 15.9972 / 15.9695 | -0.0177 | 184 / 71 |
| ff/typ/wcs | 113 | 16.0233 / 15.9887 / 15.9542 | -0.0705 | 113 / 142 |
| ff/bcs/typ | 195 | 16.0270 / 15.9988 / 15.9706 | -0.0077 | 195 / 60 |
| ff/bcs/bcs | 241 | 16.0226 / 15.9975 / 15.9725 | -0.0155 | 241 / 14 |
| ff/bcs/wcs | 158 | 16.0420 / 16.0106 / 15.9793 | +0.0661 | 158 / 97 |
| ff/wcs/typ | 103 | 16.0189 / 15.9848 / 15.9508 | -0.0950 | 103 / 152 |
| ff/wcs/bcs | 137 | 16.0323 / 16.0019 / 15.9716 | +0.0118 | 137 / 118 |
| ff/wcs/wcs | 75 | 16.0436 / 16.0056 / 15.9678 | +0.0351 | 75 / 180 |
| ss/typ/typ | 86 | 16.0322 / 15.9979 / 15.9636 | -0.0130 | 86 / 169 |
| ss/typ/bcs | 119 | 16.0181 / 15.9876 / 15.9572 | -0.0773 | 119 / 136 |
| ss/typ/wcs | 60 | 16.0401 / 16.0019 / 15.9638 | +0.0118 | 60 / 195 |
| ss/bcs/typ | 133 | 16.0158 / 15.9848 / 15.9540 | -0.0952 | 133 / 122 |
| ss/bcs/bcs | 171 | 16.0261 / 15.9986 / 15.9712 | -0.0089 | 171 / 84 |
| ss/bcs/wcs | 102 | 16.0330 / 15.9986 / 15.9643 | -0.0090 | 102 / 153 |
| ss/wcs/typ | 48 | 16.0278 / 15.9902 / 15.9526 | -0.0615 | 48 / 207 |
| ss/wcs/bcs | 76 | 16.0217 / 15.9882 / 15.9548 | -0.0736 | 76 / 179 |
| ss/wcs/wcs | 26 | 16.0281 / 15.9863 / 15.9446 | -0.0859 | 26 / 229 |
| fs/typ/typ | 121 | 16.0387 / 16.0063 / 15.9742 | +0.0393 | 121 / 134 |
| fs/typ/bcs | 158 | 16.0310 / 16.0022 / 15.9737 | +0.0138 | 158 / 97 |
| fs/typ/wcs | 92 | 16.0318 / 15.9959 / 15.9602 | -0.0258 | 92 / 163 |
| fs/bcs/typ | 170 | 16.0182 / 15.9891 / 15.9600 | -0.0682 | 170 / 85 |
| fs/bcs/bcs | 213 | 16.0132 / 15.9873 / 15.9614 | -0.0795 | 213 / 42 |
| fs/bcs/wcs | 135 | 16.0481 / 16.0156 / 15.9832 | +0.0973 | 135 / 120 |
| fs/wcs/typ | 81 | 16.0463 / 16.0109 / 15.9756 | +0.0681 | 81 / 174 |
| fs/wcs/bcs | 113 | 16.0394 / 16.0079 / 15.9765 | +0.0495 | 113 / 142 |
| fs/wcs/wcs | 56 | 16.0383 / 15.9991 / 15.9600 | -0.0056 | 56 / 199 |
| sf/typ/typ | 106 | 16.0194 / 15.9861 / 15.9529 | -0.0869 | 106 / 149 |
| sf/typ/bcs | 141 | 16.0175 / 15.9878 / 15.9583 | -0.0762 | 141 / 114 |
| sf/typ/wcs | 78 | 16.0292 / 15.9921 / 15.9553 | -0.0493 | 78 / 177 |
| sf/bcs/typ | 154 | 16.0305 / 16.0003 / 15.9704 | +0.0021 | 154 / 101 |
| sf/bcs/bcs | 195 | 16.0276 / 16.0008 / 15.9741 | +0.0047 | 195 / 60 |
| sf/bcs/wcs | 121 | 16.0461 / 16.0126 / 15.9793 | +0.0788 | 121 / 134 |
| sf/wcs/typ | 66 | 16.0319 / 15.9952 / 15.9588 | -0.0298 | 66 / 189 |
| sf/wcs/bcs | 96 | 16.0309 / 15.9984 / 15.9659 | -0.0101 | 96 / 159 |
| sf/wcs/wcs | 42 | 16.0426 / 16.0018 / 15.9613 | +0.0115 | 42 / 213 |

## Supply sensitivity with calibration held

Both switch conditions use each corner's measured code. The ideal-switch branch uses 1 Ω on and 1 GΩ off with the same MIM cells and explicit wiring allowances. Removing the transistor switch also removes its model capacitances, so the ideal branch has its own nominal frequency. Each error is `100 × (f[V] / f[1.20 V] − 1)`. Both 1.20 V errors are zero. The supply span subtracts the low-voltage error from the high-voltage error. The last column subtracts the ideal span from the real span in percentage points.

Across the 45 corners, real spans range from 6.777 to 12.317 pp and ideal spans from 6.887 to 12.544 pp. Their differences range from -0.381 to -0.053 pp. The greatest difference between the 1.20 V real repeat and its calibration measurement is 0.000000%. Against the 16 MHz target, 45 of 45 real-switch corners exceed the draft ±2.5% held-code accuracy figure at one or more of these supplies. The largest absolute target error is 6.513%. This comparison uses the 25 °C supply slice of the oscillator. [Held-code measurements](supply.csv)

| MOS / R / C | Code | Real MHz at 1.08 / 1.20 / 1.32 V | Real errors at 1.08 / 1.32 V (%) | Ideal MHz at 1.08 / 1.20 / 1.32 V | Ideal errors at 1.08 / 1.32 V (%) | Δ span (pp) |
|---|---:|---:|---:|---:|---:|---:|
| tt/typ/typ | 108 | 15.3462 / 16.0101 / 16.6770 | -4.147 / +4.165 | 17.4574 / 18.2323 / 19.0038 | -4.250 / +4.232 | -0.170 |
| tt/typ/bcs | 144 | 15.3276 / 15.9883 / 16.6523 | -4.132 / +4.153 | 17.1651 / 17.9221 / 18.6771 | -4.224 / +4.212 | -0.151 |
| tt/typ/wcs | 80 | 15.3444 / 16.0100 / 16.6783 | -4.158 / +4.174 | 17.6840 / 18.4729 / 19.2572 | -4.271 / +4.246 | -0.185 |
| tt/bcs/typ | 157 | 15.3307 / 15.9878 / 16.6365 | -4.109 / +4.058 | 16.9520 / 17.6928 / 18.4191 | -4.187 / +4.105 | -0.125 |
| tt/bcs/bcs | 198 | 15.3411 / 15.9967 / 16.6443 | -4.098 / +4.048 | 16.7179 / 17.4446 / 18.1580 | -4.166 / +4.090 | -0.109 |
| tt/bcs/wcs | 124 | 15.3323 / 15.9912 / 16.6415 | -4.120 / +4.067 | 17.1690 / 17.9230 / 18.6613 | -4.207 / +4.119 | -0.139 |
| tt/wcs/typ | 69 | 15.3175 / 15.9883 / 16.6708 | -4.195 / +4.269 | 17.9252 / 18.7358 / 19.5519 | -4.327 / +4.356 | -0.218 |
| tt/wcs/bcs | 99 | 15.3325 / 16.0020 / 16.6837 | -4.184 / +4.260 | 17.6666 / 18.4611 / 19.2622 | -4.303 / +4.340 | -0.199 |
| tt/wcs/wcs | 45 | 15.3116 / 15.9839 / 16.6676 | -4.206 / +4.277 | 18.1601 / 18.9854 / 19.8151 | -4.347 / +4.370 | -0.234 |
| ff/typ/typ | 144 | 15.1799 / 16.0073 / 17.0164 | -5.169 / +6.304 | 16.9066 / 17.8382 / 18.9689 | -5.223 / +6.338 | -0.088 |
| ff/typ/bcs | 184 | 15.1716 / 15.9972 / 17.0046 | -5.161 / +6.298 | 16.6456 / 17.5601 / 18.6713 | -5.208 / +6.328 | -0.077 |
| ff/typ/wcs | 113 | 15.1613 / 15.9887 / 16.9973 | -5.175 / +6.308 | 17.0955 / 18.0395 / 19.1842 | -5.233 / +6.345 | -0.095 |
| ff/bcs/typ | 195 | 15.1910 / 15.9988 / 16.9784 | -5.049 / +6.123 | 16.5018 / 17.3864 / 18.4551 | -5.088 / +6.147 | -0.062 |
| ff/bcs/bcs | 241 | 15.1910 / 15.9975 / 16.9761 | -5.042 / +6.117 | 16.2658 / 17.1352 / 18.1869 | -5.074 / +6.137 | -0.053 |
| ff/bcs/wcs | 158 | 15.2010 / 16.0106 / 16.9919 | -5.056 / +6.129 | 16.7195 / 17.6180 / 18.7025 | -5.100 / +6.155 | -0.070 |
| ff/wcs/typ | 103 | 15.1394 / 15.9848 / 17.0190 | -5.289 / +6.470 | 17.2874 / 18.2661 / 19.4563 | -5.358 / +6.516 | -0.115 |
| ff/wcs/bcs | 137 | 15.1566 / 16.0019 / 17.0366 | -5.282 / +6.466 | 17.0496 / 18.0124 / 19.1847 | -5.345 / +6.508 | -0.105 |
| ff/wcs/wcs | 75 | 15.1579 / 16.0056 / 17.0421 | -5.297 / +6.476 | 17.5433 / 18.5391 / 19.7487 | -5.372 / +6.524 | -0.123 |
| ss/typ/typ | 86 | 15.2797 / 15.9979 / 16.5867 | -4.490 / +3.680 | 17.6409 / 18.5021 / 19.2042 | -4.655 / +3.795 | -0.279 |
| ss/typ/bcs | 119 | 15.2725 / 15.9876 / 16.5735 | -4.473 / +3.665 | 17.3562 / 18.1971 / 18.8826 | -4.621 / +3.767 | -0.250 |
| ss/typ/wcs | 60 | 15.2813 / 16.0019 / 16.5929 | -4.503 / +3.693 | 17.8808 / 18.7592 / 19.4753 | -4.683 / +3.817 | -0.304 |
| ss/bcs/typ | 133 | 15.2690 / 15.9848 / 16.5641 | -4.478 / +3.624 | 17.1012 / 17.9265 / 18.5914 | -4.604 / +3.709 | -0.211 |
| ss/bcs/bcs | 171 | 15.2842 / 15.9986 / 16.5764 | -4.465 / +3.611 | 16.8674 / 17.6762 / 18.3278 | -4.576 / +3.686 | -0.185 |
| ss/bcs/wcs | 102 | 15.2799 / 15.9986 / 16.5806 | -4.492 / +3.638 | 17.3383 / 18.1805 / 18.8589 | -4.632 / +3.732 | -0.234 |
| ss/wcs/typ | 48 | 15.2678 / 15.9902 / 16.5879 | -4.518 / +3.738 | 18.1813 / 19.0830 / 19.8245 | -4.725 / +3.886 | -0.355 |
| ss/wcs/bcs | 76 | 15.2684 / 15.9882 / 16.5835 | -4.502 / +3.723 | 17.8889 / 18.7695 / 19.4935 | -4.691 / +3.857 | -0.324 |
| ss/wcs/wcs | 26 | 15.2620 / 15.9863 / 16.5859 | -4.531 / +3.751 | 18.4260 / 19.3457 / 20.1019 | -4.754 / +3.908 | -0.381 |
| fs/typ/typ | 121 | 15.0536 / 16.0063 / 17.0103 | -5.952 / +6.273 | 16.9663 / 18.0606 / 19.2050 | -6.059 / +6.336 | -0.171 |
| fs/typ/bcs | 158 | 15.0510 / 16.0022 / 17.0049 | -5.944 / +6.266 | 16.7103 / 17.7844 / 18.9088 | -6.039 / +6.323 | -0.151 |
| fs/typ/wcs | 92 | 15.0430 / 15.9959 / 17.0001 | -5.957 / +6.278 | 17.1686 / 18.2789 / 19.4391 | -6.074 / +6.347 | -0.186 |
| fs/bcs/typ | 170 | 15.0143 / 15.9891 / 16.9729 | -6.097 / +6.153 | 16.4798 / 17.5655 / 18.6547 | -6.181 / +6.201 | -0.132 |
| fs/bcs/bcs | 213 | 15.0135 / 15.9873 / 16.9700 | -6.091 / +6.147 | 16.2420 / 17.3087 / 18.3797 | -6.163 / +6.187 | -0.113 |
| fs/bcs/wcs | 135 | 15.0379 / 16.0156 / 17.0022 | -6.104 / +6.161 | 16.7177 / 17.8227 / 18.9302 | -6.200 / +6.214 | -0.149 |
| fs/wcs/typ | 81 | 15.0657 / 16.0109 / 17.0360 | -5.904 / +6.403 | 17.4442 / 18.5645 / 19.7682 | -6.034 / +6.484 | -0.212 |
| fs/wcs/bcs | 113 | 15.0641 / 16.0079 / 17.0318 | -5.896 / +6.396 | 17.1734 / 18.2724 / 19.4547 | -6.014 / +6.471 | -0.193 |
| fs/wcs/wcs | 56 | 15.0537 / 15.9991 / 17.0243 | -5.909 / +6.408 | 17.6578 / 18.7948 / 20.0153 | -6.049 / +6.494 | -0.227 |
| sf/typ/typ | 106 | 15.4009 / 15.9861 / 16.5071 | -3.660 / +3.259 | 17.5601 / 18.2470 / 18.8543 | -3.764 / +3.328 | -0.173 |
| sf/typ/bcs | 141 | 15.4048 / 15.9878 / 16.5068 | -3.647 / +3.246 | 17.2962 / 17.9681 / 18.5624 | -3.740 / +3.308 | -0.154 |
| sf/typ/wcs | 78 | 15.4047 / 15.9921 / 16.5153 | -3.673 / +3.272 | 17.7995 / 18.5000 / 19.1190 | -3.787 / +3.346 | -0.188 |
| sf/bcs/typ | 154 | 15.4230 / 16.0003 / 16.5115 | -3.608 / +3.195 | 17.0942 / 17.7483 / 18.3241 | -3.686 / +3.244 | -0.127 |
| sf/bcs/bcs | 195 | 15.4255 / 16.0008 / 16.5099 | -3.595 / +3.182 | 16.8443 / 17.4846 / 18.0485 | -3.662 / +3.225 | -0.110 |
| sf/bcs/wcs | 121 | 15.4327 / 16.0126 / 16.5261 | -3.622 / +3.207 | 17.3274 / 17.9946 / 18.5815 | -3.708 / +3.262 | -0.141 |
| sf/wcs/typ | 66 | 15.4009 / 15.9952 / 16.5271 | -3.715 / +3.325 | 18.0882 / 18.8125 / 19.4552 | -3.850 / +3.416 | -0.226 |
| sf/wcs/bcs | 96 | 15.4062 / 15.9984 / 16.5282 | -3.702 / +3.312 | 17.8082 / 18.5162 / 19.1448 | -3.824 / +3.395 | -0.206 |
| sf/wcs/wcs | 42 | 15.4051 / 16.0018 / 16.5358 | -3.729 / +3.337 | 18.3450 / 19.0843 / 19.7399 | -3.874 / +3.435 | -0.243 |

## Mismatch at the 127 → 128 carry

This carry opens all 15 fine switches and closes a 16-unit coarse block, exchanging 31 physical units for a net change of one. Every coarse carry switches this maximum weight. Each sample uses the expanded bank, both transistor comparators and latch, 25 °C and 1.20 V. The 30 mismatch samples use `mos_tt_mismatch`, `res_typ_mismatch` and `cap_typ_mismatch`. Three mismatch-off controls use `mos_tt`, `res_typ` and `cap_typ`. The seed is the integer at the end of each deck ID, 20251229 through 20251258 for mismatch and 20251229 through 20251231 for control.

Each ngspice process sets its seed and executes one reset before the two-code loop. Between transients it changes only `Vcode`. The loop logs both code markers and checks the physical `tc7` and `tf14` control states against their intended rails to the 1e-8 V solver tolerance. Disconnected replicas verify the device draw. A 1.2 V resistor bias gives R, a 1 V/µs voltage ramp gives C from mean current over 20–120 ns, and a 0.1 V drain bias with 1.2 V on the gate gives switch resistance. The collector retains the raw readings at each code. At relative tolerance 1e-7, each pair has matching R, C and switch probes, every mismatch sample has a distinct probe triple, and the nominal controls repeat. The maximum within-pair relative spread is 4.9e-09. The control frequencies at codes 127 and 128 differ from the independently measured expanded nominal bank by at most 0.000125%. [Per-sample, per-code probes and crossings](mismatch.csv)

| Model mode | Samples | Minimum / mean / maximum step (%) | Reversed | Zero | Absolute step > 0.5% |
|---|---:|---:|---:|---:|---:|
| control | 3 | 0.19914 / 0.19914 / 0.19914 | 0 | 0 | 0 |
| mismatch | 30 | 0.18331 / 0.19864 / 0.21622 | 0 | 0 | 0 |

| Replica across samples | Nominal control | Mismatch min / mean / max |
|---|---:|---:|
| Resistor (kΩ) | 39.73632 | 39.50414 / 39.78650 / 40.04288 |
| Unit MIM (fF) | 2.94973 | 2.91336 / 2.94937 / 2.97995 |
| Switch (kΩ) | 1.65095 | 1.55459 / 1.65781 / 1.76696 |

These counts describe the observed carry at typical process. Production yield would require a separate sampling plan.

### Ideal-comparator carry repeat

The earlier ideal-comparator campaign already collected 768 frequencies per solver, all 45 calibration settings and the held-code supply curves. Its largest adjacent step was 0.3067% at ss/wcs/wcs, codes 0 → 1, with default settings. The original per-code mismatch probes were unavailable. This separate carry repeat uses that circuit and its 30 × 6.55 µm fixed MIM. An initial paired repeat at recipe `7ee6033` used the ramp-current capacitor check. In all four mismatch decks completed before that trial stopped, the relative within-pair current difference was about 2.4e-5, above the 1e-7 pairing tolerance. All seven completed decks, including the three controls, are retained as a rejected probe check. [Initial per-code readings](standin_probe_check.csv)

The repeat uses 12 fresh mismatch seeds, 20261230 through 20261241, fixed before the run, and three nominal controls at the first three seeds. It reads the PDK's sampled capacitor parameter `@c.xcp.c1[capacitance]` directly after each transient. The ramp-current readings remain available as diagnostics. The R and switch current checks, 1e-7 pairing tolerance, full 511-cell bank and single seeded reset match the integrated mismatch method. The historical 0.01 fF solver shunt on each node is active in the oscillator. On this bench, rising crossings at 0.8 V and falling crossings at 0.4 V are measured on the timing node. [Stand-in measurements and per-code probes](standin_mismatch.csv) · [Historical campaign](../20261230-091500-5405ba6/record.md)

| Model mode | Samples | Minimum / mean / maximum step (%) | Reversed | Zero | Absolute step > 0.5% |
|---|---:|---:|---:|---:|---:|
| control | 3 | 0.20763 / 0.20763 / 0.20763 | 0 | 0 | 0 |
| mismatch | 12 | 0.19144 / 0.20749 / 0.23966 | 0 | 0 | 0 |

The greatest within-pair relative replica difference on the stand-in was 4e-08. The mismatch-off frequency at code 128 was 15.840816 MHz. The original nominal sweep at that code measured 15.841776 MHz. [Probe variation and all unrounded grades](grades.json)

## Provenance and replay

The reproducible recipe is commit `5c49ccb76f1a42741ee8bb936c9ebcafcc785641`. All 2,274 staged input decks match this revision byte for byte after the enable/startup generator merge. The pre-merge recipe was `3954464`. KLT 0.9.2.dev111+g978f7464fae1 dispatched the portable decks to ngspice-47 on the local worker. Xschem 3.4.7 regenerated all six netlists and matched the committed files. All 124 simulation tests passed on the merged generator. The PDK is IHP-Open-PDK v0.3.0, commit `5cccb161f7492697cfa52eb14dc03beb00bdca9e`. OpenVAF-Reloaded `osdi_0.4-153-g2e066436` compiled the three loaded OSDI modules. All nominal sections are the Cartesian product of `mos_{tt,ff,ss,fs,sf}`, `res_{typ,bcs,wcs}` and `cap_{typ,bcs,wcs}`. The runner uses the installed corner libraries and their included model files. Two refined units (tt/typ/typ code 223 and ss/wcs/wcs code 252) reached the original 300 s wall-clock limit. Both completed with a 1,200 s limit on the same decks and solver settings. Complementary worker pools handled a subset of the mismatch samples and refined slow-corner codes. KLT verified the individual completion records on resume when the pools were combined. The manifest lists resumed unit counts, installed model and OSDI hashes, netlist and recipe hashes, and the evidence archive hash. [Provenance](provenance.json)

Full switched-bank extraction, physical trim-line drive, temperature dependence and production yield remain open engineering questions. The measured supply slice and finite mismatch samples support schematic-stage characterization.

From `sim/trim-bank` in the checkout containing this record, recompute the grades from the committed tables or re-collect every crossing from the worker logs and compare the results. The archive includes the staged deck and stdout, stderr and KLT completion record for each unit, plus the stage requests and reports. The deck hashes identify the portable cards before KLT expands its six runner-local PDK paths. The worker model hashes are in the manifest. The runbook gives the commands for a fresh simulation. [Bench runbook](../../README.md)

```sh
set -eu
R=records/20261230-131945-5c49ccb
W=_build/replay-20261230-131945-5c49ccb
mkdir -p "$W"
(cd "$R" && jq -r '.artifacts_sha256 | to_entries[] | "\(.value)  \(.key)"' provenance.json | sha256sum -c -)
python3 grade_core.py "$R" > "$W/from-tables.json"
cmp "$W/from-tables.json" "$R/grades.json"
tar xzf "$R/ngspice-evidence.tar.gz" -C "$W"
for stage in sizing range loads sweep refined expanded cal supply mismatch standin_mismatch; do
    python3 collect_core.py "$stage" "$W"
    cmp "$W/$stage.csv" "$R/$stage.csv"
done
python3 grade_core.py "$W" > "$W/from-logs.json"
cmp "$W/from-logs.json" "$R/grades.json"
```
