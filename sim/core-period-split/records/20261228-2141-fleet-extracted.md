# 20261228-2141-fleet-extracted

**Status**: characterized (41 points; 4 not simulated)

**Experiment**: core-period-split, cycle 8

**Written (UTC)**: 2026-12-28T21:49:12.784053+00:00

**Claim**: no accuracy claim. Period of the rcosc core split into timing-network time and comparator latency, and supply current, at fixed sizing; the conditions are in the table.

## Input provenance

- **Netlist**: `design/rcosc_core.spice`, sha256 `e99c15a34661dc7a87d4423778762329de3ecd3600bb9b924e3e4cd31637ac48` (schematic, xschem through `klt netlist --block`)
- **Testbench**: `sim/core-period-split/testbench/tb_core.spice` (replica trip-point sweep, allowance or extracted capacitance on the timing node, 20 fF on `out`)

## Environment

- **Fleet job**: `klt-sim-e948476c6dd6`, c6i.4xlarge (spot), runner klt 0.10.0, client klt 0.10.15.dev615+ga14b44f11295, 150 s elapsed, job state `failed` (exit 4: 41 of 45 units passed)
- **Worker PDK**: ihp-sg13g2 0.3.0 at `/opt/pdk` (store stamp `store:0.3.0`, install sha256 `8427eaebcedbd3ed…`)
- **Simulator**: ngspice-47 : Circuit level simulation program

## Deck hashes (sha256, per unit)

- `extracted__ff_-40c_1.08v`: `739d5191670769646047a13df8111ebee00d9ef08661fa36ddbea94e0a869c7a`
- `extracted__ff_-40c_1.20v`: `b5a0bc02c9381a2e1a3ff421457db5e7b7ecdac2023bdfa5d781fadad71490c3`
- `extracted__ff_-40c_1.32v`: `ca13053e7ea0d0b21ac92b279ff6085c7061ff5a143f2c0f579c37669822e5e4`
- `extracted__ff_125c_1.08v`: `e821c994ebc421a1fda8c2c9b1fcf31487d9d3b3f4a6d430da4fbc026dfeb0da`
- `extracted__ff_125c_1.20v`: `8dcc91740ffdd557566cc1c71224308d3b74624c49db01d67fd131082736fb35`
- `extracted__ff_125c_1.32v`: `9c4108323ed0386c2a52b4c75ef13192eeed9ed45fe6c37d672fa0066fac39b1`
- `extracted__ff_27c_1.08v`: `d3e6db836faa1235b7f87e7871b22082a9104cb268f0876fcc85184908fd6c86`
- `extracted__ff_27c_1.20v`: `0b8117d1e79711d0a5baea67e9837d38ba3f7babc8cb5a68b1fb7972a818d3dd`
- `extracted__ff_27c_1.32v`: `ab1985d6bddca0763e11959e8b53db15a4a452329e03ca4bf0783aac1abf25d5`
- `extracted__fs_-40c_1.20v`: `338ea95e40f1f91e89a847603ed745334d67b0d3c1be4a30976412f25964a14b`
- `extracted__fs_-40c_1.32v`: `a9ff7903f78d0bc95285333ba587fabdfc40b5c6a6b15aacb7eb437b77a8b69c`
- `extracted__fs_125c_1.08v`: `ead0a8a42a89fb75765f07cb4ec68e122a026420cd8c28f008b9cb0f8de7e3d5`
- `extracted__fs_125c_1.20v`: `5fa93424156dce4261d8edefb6ccc75b5095e86ea96f081bf9d14e60e6982cb6`
- `extracted__fs_125c_1.32v`: `1a59764be18c09e05ea8e7edae8ba5bb4ea585b0593e7c0a7f5c0c4413c09371`
- `extracted__fs_27c_1.20v`: `165d59e168d94a4ade2fecd39ce5057f601fcea6c7494d8b5dfb2a1c1fc32cd1`
- `extracted__fs_27c_1.32v`: `4d16608754f2c9c87ed617af71327670f0f01d087caa791cd83a52df5a1134ae`
- `extracted__sf_-40c_1.08v`: `6bd5b6c8e703ff3c7f2beb88e7625355a95f7538df5ea8a7a94f01e929af4784`
- `extracted__sf_-40c_1.20v`: `96fb56565ef05601dacb015ce6d8f3d59d9424277a282865bd177684f7845758`
- `extracted__sf_-40c_1.32v`: `7cb6d276501f8188359aedb72df786d4086d02ce158fddd1def01b9b22af3435`
- `extracted__sf_125c_1.08v`: `987ba4db06d77954fc4580ebf3db7e21abf383f3dee40d777c8e5253fdaf6876`
- `extracted__sf_125c_1.20v`: `6d0eca6ac0955608e9ea6d42cbdf016af444c57624f1309cf40602aec588f5a0`
- `extracted__sf_125c_1.32v`: `ca1de17ccb06f521bd3745619c95be6d33758ca31f98f9f9b0c43691b38b3cad`
- `extracted__sf_27c_1.08v`: `d50a5b6fbf5a190d7d20c98e363da3adaf3f0a5ed0e74242f9f5b0610f1c89a6`
- `extracted__sf_27c_1.20v`: `fd60d6a4c339fa7857f9f6196e5cd61185516e59c5279ff6477c9b2ee7c68cf0`
- `extracted__sf_27c_1.32v`: `9b335731ffa991da6e67ddc7a7450e638179eedc9fac0197a584a3559126de8d`
- `extracted__ss_-40c_1.20v`: `31d0ebd8a52715acc1e6e647a60a2c4394d87348e28a0018fc035f7375128bf7`
- `extracted__ss_-40c_1.32v`: `0bc7e8279172178accbe9ccbf997b73f0d89c2bbae147ed12b3f43e8f4f35add`
- `extracted__ss_125c_1.08v`: `2213844c155fbcd81e43f4b2bb44636c933318299959d5790832b74f245f5d6e`
- `extracted__ss_125c_1.20v`: `ce341c85159ab0849122498d10c41b03d1e4b6a890466bdf0fbdb6cb4055c10c`
- `extracted__ss_125c_1.32v`: `ca20f480646966664a932cefd7877a31c839978d4a3aaed511a6f12e96ba8cc4`
- `extracted__ss_27c_1.20v`: `9d67fa69d5af3039189e5aeb140386cec8f16d900671969676e79915bbda6687`
- `extracted__ss_27c_1.32v`: `1181544344e94914d58a817f41167a2a5cad590955a75c59f672410586e54382`
- `extracted__tt_-40c_1.08v`: `4e44a492da14f3d0656e9faac518286c69cc84bb9ca460a63a9739ab5cc60a3c`
- `extracted__tt_-40c_1.20v`: `11efc3c83084254505c4280f87d74bda22738b4b82a53ba1c8ee7028ea8aef5c`
- `extracted__tt_-40c_1.32v`: `a0ba4b169d924c200128422157f6be3831887f586844e8fe4a6e09dc9593f2b9`
- `extracted__tt_125c_1.08v`: `dfb28b46f4ffc466dd26fb08672e02866f03bc6c93c929342e366446130aa0a2`
- `extracted__tt_125c_1.20v`: `eac44fee5d170eb826d26d99306ebe090029a490694f6785f02f267912f2d873`
- `extracted__tt_125c_1.32v`: `e1e9c0a3256c4847bc3a6d3cba340e7d063f98e580327ff849bfb0e047b6926f`
- `extracted__tt_27c_1.08v`: `f72f6afd5fbbbf0d29270f7eca4496575589a7c5a27b191680cdccf38482fce9`
- `extracted__tt_27c_1.20v`: `a4eb18eb18b67a7ef9d91c8c753024ab57d7d28ee9d10ac94281a0d08abb1120`
- `extracted__tt_27c_1.32v`: `00a31aa064c9a1dc1a4d6be132792ae2684ec257f02fd030c32a69b7a1b2c9ae`

## Result

Variant names the deck: `base` is the manifest as declared (150 fF allowance, 0.05 ns step, default tolerances); `extracted` replaces the allowance with the capacitance from `layout/timing_node/`; `refined` halves the maximum step and tightens reltol/abstol/chgtol tenfold. RC time and delay per decision record 0002; residual = single-cycle period − (RC time + delay).

| variant | MOS | T (C) | VDD (V) | f (MHz) | period (ns) | RC time (ns) | delay (ns) | delay/period | t_dH (ns) | t_dL (ns) | residual (ps) | I_VDD (uA) | vtrip_h (V) | vtrip_l (V) | vh (V) | vl (V) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| extracted | ff | -40 | 1.08 | 15.8946 | 62.914 | 56.976 | 5.937 | 9.44 % | 2.357 | 3.580 | 0.00 | 50.34 | 0.7169 | 0.3720 | 0.7216 | 0.3614 |
| extracted | ff | -40 | 1.20 | 16.4686 | 60.722 | 55.687 | 5.035 | 8.29 % | 1.909 | 3.126 | 0.00 | 61.69 | 0.7925 | 0.4148 | 0.7997 | 0.3996 |
| extracted | ff | -40 | 1.32 | 17.0686 | 58.587 | 54.296 | 4.288 | 7.32 % | 1.521 | 2.767 | 0.00 | 75.39 | 0.8655 | 0.4574 | 0.8798 | 0.4398 |
| extracted | ff | 27 | 1.08 | 16.3157 | 61.291 | 55.663 | 5.622 | 9.17 % | 2.023 | 3.599 | 0.00 | 54.68 | 0.7089 | 0.3742 | 0.7189 | 0.3589 |
| extracted | ff | 27 | 1.20 | 17.2201 | 58.072 | 53.286 | 4.780 | 8.23 % | 1.617 | 3.163 | 0.00 | 67.81 | 0.7757 | 0.4168 | 0.7988 | 0.3987 |
| extracted | ff | 27 | 1.32 | 18.3159 | 54.597 | 50.429 | 4.160 | 7.62 % | 1.342 | 2.818 | 0.00 | 84.00 | 0.8353 | 0.4594 | 0.8800 | 0.4399 |
| extracted | ff | 125 | 1.08 | 19.3561 | 51.663 | 46.587 | 5.068 | 9.81 % | 1.767 | 3.301 | 0.00 | 68.96 | 0.6537 | 0.3794 | 0.7206 | 0.3606 |
| extracted | ff | 125 | 1.20 | 21.0383 | 47.532 | 43.127 | 4.398 | 9.25 % | 1.497 | 2.901 | 0.00 | 86.90 | 0.7055 | 0.4222 | 0.7998 | 0.3998 |
| extracted | ff | 125 | 1.32 | 22.8868 | 43.693 | 39.803 | 3.882 | 8.88 % | 1.304 | 2.578 | 0.00 | 109.23 | 0.7535 | 0.4654 | 0.8801 | 0.4400 |
| extracted | fs | -40 | 1.20 | 15.8931 | 62.920 | 57.143 | 5.778 | 9.18 % | 2.153 | 3.625 | 0.00 | 55.34 | 0.7961 | 0.4112 | 0.8018 | 0.4014 |
| extracted | fs | -40 | 1.32 | 16.4886 | 60.648 | 55.738 | 4.911 | 8.10 % | 1.720 | 3.191 | 0.00 | 66.74 | 0.8699 | 0.4536 | 0.8799 | 0.4400 |
| extracted | fs | 27 | 1.20 | 16.4485 | 60.796 | 55.144 | 5.646 | 9.29 % | 1.910 | 3.736 | 0.00 | 59.27 | 0.7813 | 0.4130 | 0.7986 | 0.3985 |
| extracted | fs | 27 | 1.32 | 17.4859 | 57.189 | 52.305 | 4.875 | 8.52 % | 1.552 | 3.323 | 0.00 | 71.88 | 0.8423 | 0.4552 | 0.8800 | 0.4400 |
| extracted | fs | 125 | 1.08 | 17.9273 | 55.781 | 49.407 | 6.369 | 11.42 % | 2.199 | 4.170 | 0.00 | 57.46 | 0.6615 | 0.3742 | 0.7206 | 0.3606 |
| extracted | fs | 125 | 1.20 | 19.6292 | 50.944 | 45.504 | 5.433 | 10.66 % | 1.748 | 3.685 | 0.00 | 70.59 | 0.7121 | 0.4164 | 0.8013 | 0.4012 |
| extracted | fs | 125 | 1.32 | 21.3183 | 46.908 | 42.098 | 4.801 | 10.23 % | 1.496 | 3.305 | 0.00 | 86.34 | 0.7603 | 0.4586 | 0.8815 | 0.4413 |
| extracted | tt | -40 | 1.08 | 15.2665 | 65.503 | 58.517 | 6.987 | 10.67 % | 2.811 | 4.176 | 0.00 | 44.97 | 0.7205 | 0.3694 | 0.7202 | 0.3604 |
| extracted | tt | -40 | 1.20 | 15.8490 | 63.095 | 57.226 | 5.870 | 9.30 % | 2.333 | 3.537 | 0.00 | 54.72 | 0.7971 | 0.4118 | 0.8019 | 0.4015 |
| extracted | tt | -40 | 1.32 | 16.3345 | 61.220 | 56.131 | 5.090 | 8.31 % | 1.975 | 3.115 | 0.00 | 65.65 | 0.8731 | 0.4544 | 0.8790 | 0.4389 |
| extracted | tt | 27 | 1.08 | 15.3573 | 65.116 | 58.285 | 6.830 | 10.49 % | 2.659 | 4.171 | 0.00 | 47.77 | 0.7183 | 0.3714 | 0.7193 | 0.3594 |
| extracted | tt | 27 | 1.20 | 16.0145 | 62.444 | 56.691 | 5.749 | 9.21 % | 2.131 | 3.618 | 0.00 | 58.09 | 0.7923 | 0.4138 | 0.8010 | 0.4011 |
| extracted | tt | 27 | 1.32 | 16.6784 | 59.958 | 55.044 | 4.909 | 8.19 % | 1.708 | 3.201 | 0.00 | 70.23 | 0.8635 | 0.4560 | 0.8809 | 0.4409 |
| extracted | tt | 125 | 1.08 | 16.5790 | 60.317 | 54.150 | 6.163 | 10.22 % | 2.227 | 3.936 | 0.00 | 56.08 | 0.6925 | 0.3752 | 0.7203 | 0.3603 |
| extracted | tt | 125 | 1.20 | 17.8134 | 56.138 | 50.866 | 5.266 | 9.38 % | 1.796 | 3.470 | 0.00 | 68.86 | 0.7513 | 0.4176 | 0.8015 | 0.4014 |
| extracted | tt | 125 | 1.32 | 19.1294 | 52.275 | 47.628 | 4.640 | 8.88 % | 1.526 | 3.114 | 0.00 | 84.34 | 0.8055 | 0.4602 | 0.8790 | 0.4386 |
| extracted | sf | -40 | 1.08 | 15.2983 | 65.367 | 58.436 | 6.931 | 10.60 % | 2.866 | 4.065 | 0.00 | 44.31 | 0.7207 | 0.3698 | 0.7205 | 0.3607 |
| extracted | sf | -40 | 1.20 | 15.8689 | 63.017 | 57.147 | 5.869 | 9.31 % | 2.432 | 3.437 | 0.00 | 54.13 | 0.7973 | 0.4124 | 0.8019 | 0.4017 |
| extracted | sf | -40 | 1.32 | 16.3312 | 61.233 | 56.118 | 5.111 | 8.35 % | 2.108 | 3.003 | 0.00 | 64.90 | 0.8737 | 0.4550 | 0.8787 | 0.4385 |
| extracted | sf | 27 | 1.08 | 15.3610 | 65.100 | 58.262 | 6.840 | 10.51 % | 2.827 | 4.013 | 0.00 | 47.17 | 0.7189 | 0.3720 | 0.7198 | 0.3598 |
| extracted | sf | 27 | 1.20 | 15.9318 | 62.767 | 56.923 | 5.844 | 9.31 % | 2.376 | 3.468 | 0.00 | 57.24 | 0.7945 | 0.4146 | 0.8020 | 0.4016 |
| extracted | sf | 27 | 1.32 | 16.4401 | 60.827 | 55.794 | 5.033 | 8.27 % | 1.978 | 3.055 | 0.00 | 68.92 | 0.8697 | 0.4570 | 0.8786 | 0.4383 |
| extracted | sf | 125 | 1.08 | 16.0005 | 62.498 | 56.435 | 6.061 | 9.70 % | 2.388 | 3.673 | 0.00 | 54.89 | 0.7085 | 0.3771 | 0.7210 | 0.3611 |
| extracted | sf | 125 | 1.20 | 16.8405 | 59.380 | 54.232 | 5.147 | 8.67 % | 1.935 | 3.212 | 0.00 | 67.43 | 0.7767 | 0.4198 | 0.8016 | 0.4015 |
| extracted | sf | 125 | 1.32 | 17.7760 | 56.256 | 51.786 | 4.467 | 7.94 % | 1.618 | 2.849 | 0.00 | 82.81 | 0.8401 | 0.4628 | 0.8812 | 0.4413 |
| extracted | ss | -40 | 1.20 | 15.3138 | 65.301 | 58.552 | 6.750 | 10.34 % | 2.685 | 4.065 | 0.00 | 49.42 | 0.8003 | 0.4090 | 0.8000 | 0.4002 |
| extracted | ss | -40 | 1.32 | 15.8332 | 63.158 | 57.384 | 5.773 | 9.14 % | 2.282 | 3.491 | 0.00 | 59.17 | 0.8769 | 0.4514 | 0.8816 | 0.4414 |
| extracted | ss | 27 | 1.20 | 15.3019 | 65.351 | 58.567 | 6.782 | 10.38 % | 2.659 | 4.123 | 0.00 | 51.66 | 0.7985 | 0.4108 | 0.7996 | 0.3997 |
| extracted | ss | 27 | 1.32 | 15.8437 | 63.117 | 57.290 | 5.828 | 9.23 % | 2.217 | 3.611 | 0.00 | 61.64 | 0.8737 | 0.4530 | 0.8815 | 0.4413 |
| extracted | ss | 125 | 1.08 | 14.9143 | 67.050 | 59.441 | 7.609 | 11.35 % | 2.968 | 4.641 | 0.00 | 48.04 | 0.7167 | 0.3720 | 0.7210 | 0.3609 |
| extracted | ss | 125 | 1.20 | 15.8614 | 63.046 | 56.711 | 6.331 | 10.04 % | 2.287 | 4.044 | 0.00 | 58.06 | 0.7835 | 0.4142 | 0.8015 | 0.4012 |
| extracted | ss | 125 | 1.32 | 16.7635 | 59.653 | 54.184 | 5.467 | 9.16 % | 1.864 | 3.603 | 0.00 | 69.66 | 0.8475 | 0.4564 | 0.8816 | 0.4414 |

## Not simulated

`extracted__fs_-40c_1.08v`, `extracted__fs_27c_1.08v`, `extracted__ss_-40c_1.08v`, `extracted__ss_27c_1.08v` — ngspice failed at the operating point ("timestep too small", node `xdut.nb`; gmin and source stepping exhausted); see the unit's `stdout.bin`. No figure is quoted for these points.

## Notes

Launched 2026-12-28T21:41Z with `klt sim extracted.request.json --wait-for-capacity 600` after the fleet had refused three earlier launches (`batch_no_capacity`, 1024-vCPU shared budget). The extracted capacitance in these decks is 14.44 fF, read from the first extraction of the timing node (69 um resistor body); the committed layout (78 um body) re-extracts at 15.31 fF, 0.9 fF more, which moves the period by under 0.1 % (the local pair 15.36 / 16.00 / 16.66 MHz at tt/27 C is unchanged to three digits). Each unit ran on one thread (`set num_threads=1` in the deck), 17 s median.
