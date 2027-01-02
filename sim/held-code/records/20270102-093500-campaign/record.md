# Held-code campaign: every code calibrated, every candidate held (#48)

**All 1,488 fleet points are inside ±2.5 %.** Errors range from −2.16 %
(ff/wcs/wcs code 35, 1.08 V, 125 °C) to +1.71 % (fs/bcs/bcs code 155, 1.08 V,
125 °C), or −2.27 % to +1.83 % with uncertainty. Every code that can be nearest
16 MHz at a corner meets the target at all 24 of its points. The grid now
covers all 62 codes at the 45 corners on the fleet, with the corrected second
start; the previous record's 24 local points of ss/bcs/wcs code 97 are
replaced by fleet points.

**The calibration covers all 256 codes at 42 of 45 corners** (10,752 points of
11,520). At every one of those 42 corners it confirms the six-code window: the
same nearest code and the same set of codes that can be nearest. A Spot
instance reclaimed the third job of the sf/typ row 25 minutes in, so sf/typ/typ,
sf/typ/bcs and sf/typ/wcs keep the window's codes. `select` needs all 45, so
the grade below is made with the window's codes, as the previous record's was.

**The ±2.5 % verdict stays `unresolved` for two reasons:** 17 corners keep two
possible codes, and the calibration is three corners short. The tight repeats
agree with the calibration and do not separate the pairs. The ±1.2 % stretch
**fails**: at every candidate in 25 corners, at one of two candidates in 5, and
the uncertainty reaches the limit at 4 more.

**The baseline core (`dcbc37c`) did not run.** The fleet refused its launches
for shared capacity, so this record has no before/after comparison. That, the
three sf/typ corners, the 17 open selections and a release check at a cold or
slow corner remain open for #48.

## Conditions

Schematic, nothing extracted. Core `design/rcosc_core.spice`, sha256
`d6f2a5c9…`, unchanged by this record. Bank `design/netlist/rcosc_trim.spice`,
sha256 `595f252c…`, in its reduced form with the unit counts as parameters,
`ctim_l=9.5u`. 20 fF on `out`, 50 fF on the timing bus, 0.27 fF per switched
bottom plate. IHP-Open-PDK 0.3.0 (worker stamp `55061353…`), ngspice 47
(binary sha256 `8b94cdad…`), klt runner 0.10.15, batch fleet only. Each code
that can be nearest 16 MHz at 1.20 V / 25 °C is **held** over 1.08, 1.20 and
1.32 V and −40, −15, 0, 25, 55, 85, 105 and 125 °C. Errors are against 16 MHz
and include the calibration residual. The corners are deterministic and
**exclude local mismatch**.

## Calibration over all 256 codes

720 decks, 16 consecutive codes each, one per corner of the 45: every code
started near the plate equilibrium the static curve gives, with a second start
30 mV above the first at the first and last code of a deck. 18 transients of
about 3 µs per deck, 385 s on a fleet worker. 672 decks returned, every run's
20 cycles with verified swing.

- The frequency falls with the code at every corner and every step: the
  smallest step is 17.2 kHz, the largest 80.4 kHz. The bank spans 24.20 MHz at
  code 0 (ff) to 9.27 MHz at code 255 (ss).
- The interval half-widths span 112 to 727 ppm of 16 MHz. The narrowest is at
  ss/wcs/wcs code 255 (9.274 MHz), the slowest point of the bank; the widest is
  at ff/bcs/wcs code 0 (21.977 MHz), where the first start sits tens of
  millivolts from equilibrium.
- The nearest codes are the ones the six-code windows named. The full
  calibration rules out no candidate the window kept and adds none: 16 of the
  42 corners keep two possible codes, the same 16 the window left open.
- The residuals of the nearest code range from −0.13 % (ff/wcs/typ code 53) to
  +0.15 % (sf/wcs/wcs code 32). The step across 16 MHz is 34 to 52 kHz, and the
  nearest code lies within half of it, as it must. At 24 of the 42 corners it is
  more than a quarter of a step away; the farthest is ff/typ/bcs code 112, 18.189
  kHz away across a 37.813 kHz step (0.481 step).
- Every nearest code is interior: 30 (ss/wcs/wcs) to 159 (ff/bcs/bcs).

### Codes

Where the calibration is missing (sf/typ) the trim point is the grid's own
measurement at 1.20 V / 25 °C.

| Corner | Nearest | Possible | f at nearest (MHz) | Error at nearest | Interval (ppm) | Tight repeat (MHz) |
|---|---:|---|---:|---|---|---:|
| tt-typ-typ | 84 | 83, 84 | 15.980492 | -0.12 % | [-1512, -927] | 15.981270 |
| tt-typ-bcs | 110 | 109, 110 | 15.984052 | -0.10 % | [-1299, -694] | 15.984900 |
| tt-typ-wcs | 63 | 63 | 15.991777 | -0.05 % | [-799, -229] | — |
| tt-bcs-typ | 125 | 125 | 15.985996 | -0.09 % | [-1147, -604] | — |
| tt-bcs-bcs | 156 | 156 | 15.989943 | -0.06 % | [-903, -354] | — |
| tt-bcs-wcs | 100 | 100 | 15.994127 | -0.04 % | [-630, -104] | — |
| tt-wcs-typ | 50 | 50 | 16.002220 | +0.01 % | [-180, 458] | — |
| tt-wcs-bcs | 72 | 72 | 15.999366 | -0.00 % | [-367, 288] | — |
| tt-wcs-wcs | 33 | 33 | 15.981638 | -0.11 % | [-1487, -808] | — |
| ff-typ-typ | 86 | 86 | 16.008840 | +0.06 % | [246, 859] | — |
| ff-typ-bcs | 112 | 112, 113 | 16.018189 | +0.11 % | [744, 1529] | 16.018952 |
| ff-typ-wcs | 65 | 65 | 16.014558 | +0.09 % | [505, 1315] | — |
| ff-bcs-typ | 128 | 127, 128 | 15.982098 | -0.11 % | [-1509, -729] | 15.982353 |
| ff-bcs-bcs | 159 | 159 | 15.994288 | -0.04 % | [-650, -64] | — |
| ff-bcs-wcs | 103 | 102, 103 | 15.980336 | -0.12 % | [-1504, -954] | 15.981076 |
| ff-wcs-typ | 53 | 52, 53 | 15.979117 | -0.13 % | [-1631, -979] | 15.980410 |
| ff-wcs-bcs | 75 | 75 | 15.987720 | -0.08 % | [-1104, -431] | — |
| ff-wcs-wcs | 35 | 35 | 15.998258 | -0.01 % | [-440, 222] | — |
| ss-typ-typ | 80 | 80 | 16.002180 | +0.01 % | [-206, 478] | — |
| ss-typ-bcs | 106 | 106 | 15.991019 | -0.06 % | [-864, -258] | — |
| ss-typ-wcs | 60 | 60 | 15.981629 | -0.11 % | [-1430, -866] | — |
| ss-bcs-typ | 121 | 121 | 15.995179 | -0.03 % | [-571, -32] | — |
| ss-bcs-bcs | 152 | 151, 152 | 15.986302 | -0.09 % | [-1132, -580] | 15.986971 |
| ss-bcs-wcs | 96 | 96, 97 | 16.016992 | +0.11 % | [708, 1416] | 16.017589 |
| ss-wcs-typ | 47 | 47 | 15.988381 | -0.07 % | [-1040, -413] | — |
| ss-wcs-bcs | 68 | 68, 69 | 16.015924 | +0.10 % | [666, 1325] | 16.017126 |
| ss-wcs-wcs | 30 | 30 | 15.979689 | -0.13 % | [-1566, -973] | — |
| fs-typ-typ | 84 | 83, 84 | 15.981040 | -0.12 % | [-1480, -890] | 15.981575 |
| fs-typ-bcs | 110 | 109, 110 | 15.982800 | -0.11 % | [-1379, -771] | 15.983422 |
| fs-typ-wcs | 63 | 63 | 15.993810 | -0.04 % | [-672, -102] | — |
| fs-bcs-typ | 125 | 124, 125 | 15.982110 | -0.11 % | [-1391, -845] | 15.982489 |
| fs-bcs-bcs | 156 | 155, 156 | 15.984296 | -0.10 % | [-1258, -705] | 15.984666 |
| fs-bcs-wcs | 100 | 100 | 15.991773 | -0.05 % | [-780, -248] | — |
| fs-wcs-typ | 50 | 50 | 16.006071 | +0.04 % | [47, 712] | — |
| fs-wcs-bcs | 72 | 72 | 16.001350 | +0.01 % | [-243, 411] | — |
| fs-wcs-wcs | 33 | 33 | 15.987038 | -0.08 % | [-1186, -434] | — |
| sf-typ-typ | 83 | 83 | 16.015074 | +0.09 % | [582, 1302] | — |
| sf-typ-bcs | 109 | 109, 110 | 16.015620 | +0.10 % | [664, 1289] | 16.016457 |
| sf-typ-wcs | 63 | 63 | 15.982786 | -0.11 % | [-1478, -674] | — |
| sf-bcs-typ | 124 | 124, 125 | 16.016129 | +0.10 % | [736, 1280] | 16.016890 |
| sf-bcs-bcs | 156 | 155, 156 | 15.983707 | -0.10 % | [-1293, -744] | 15.984343 |
| sf-bcs-wcs | 100 | 100 | 15.984831 | -0.09 % | [-1211, -685] | — |
| sf-wcs-typ | 50 | 50 | 15.994132 | -0.04 % | [-682, -52] | — |
| sf-wcs-bcs | 72 | 72 | 15.993029 | -0.04 % | [-764, -107] | — |
| sf-wcs-wcs | 32 | 32, 33 | 16.024129 | +0.15 % | [1072, 1944] | 16.025015 |

## Tight repeats

The 17 corners with two possible codes were repeated with tolerances ten
times tighter and half the largest step (`ties`, one deck per corner, both
codes, 34 points). At the 16 calibrated corners all 32 repeats overlap their
loose interval and read 16 to 90 ppm higher, the direction and size the
qualification record found for these solver settings. At sf/typ/bcs, which has no
calibration, the two repeats overlap the grid's trim points and read 45 and 52 ppm
higher. The repeats' half-widths are 250 to 435 ppm, the calibration's 260 to
440 ppm at these points. Intersecting the two narrows 24 of the 32 calibrated
intervals, by at most 58 ppm of half-width, and leaves both codes possible at
every corner. Both
are set by the 100 ppm solver allowance and by the 5 mV allowance on the plate
equilibrium times the measured slope, 0.020 to 0.035 /V, a further 100 to 175
ppm, plus the share charged for the distance from the start to equilibrium.

The two candidates' frequencies are not in doubt: at each open corner their
intervals are disjoint, one code above 16 MHz and the next below. What overlaps
is the absolute error, the distance from 16 MHz on either side. A corner
resolves only when the absolute errors differ by more than the sum of the
half-widths. At the 17 open corners they differ by 81 to 614 ppm and the
half-widths sum to 544 to 781 ppm (before intersecting the repeats). The repeats are
evidence that the calibration is right, not a way past its allowance. What
would narrow it: a plate allowance per MOS corner from the cell evidence of the
qualification record (0.1 to 1 mV at tt, fs and ss against the 3.7 mV at sf
that set 5 mV), or an independent settled release at 25 °C, which takes about
150 µs at fs/bcs and longer at ss.

## Held-code result

The grid holds every possible code of every corner, 62 codes at 45 corners,
1,488 points, with the corrected second start of the previous record. Both
starts at every point have 20 verified cycles reaching at most 10 % and at
least 90 % of supply. The six points of the previous record's retries
reproduce to the hertz, and the widest interval half-width fell from 1,999 to
1,142 ppm (fs/bcs/bcs code 155, 1.08 V, 125 °C). ss/bcs/wcs code 97, until now
a local check, measures −1.54 % to +0.59 % on the fleet.

| Corner | Code | Lowest error | Highest error | Missing | ±2.5 % | ±1.2 % |
|---|---:|---|---|---:|---|---|
| tt-typ-typ | 83 | -0.85 % (1.08 V, 125 °C) | +0.51 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| tt-typ-typ | 84 | -1.11 % (1.08 V, 125 °C) | +0.24 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| tt-typ-bcs | 109 | -0.80 % (1.08 V, 125 °C) | +0.49 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| tt-typ-bcs | 110 | -1.03 % (1.08 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| tt-typ-wcs | 63 | -1.09 % (1.08 V, 125 °C) | +0.33 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| tt-bcs-typ | 125 | -0.84 % (1.08 V, 85 °C) | +0.34 % (1.32 V, -15 °C) | 0 | PASS | PASS |
| tt-bcs-bcs | 156 | -0.79 % (1.08 V, 85 °C) | +0.35 % (1.32 V, -15 °C) | 0 | PASS | PASS |
| tt-bcs-wcs | 100 | -0.81 % (1.08 V, 85 °C) | +0.41 % (1.32 V, -15 °C) | 0 | PASS | PASS |
| tt-wcs-typ | 50 | -1.28 % (1.08 V, 125 °C) | +0.32 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| tt-wcs-bcs | 72 | -1.24 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 0 °C) | 0 | PASS | unresolved |
| tt-wcs-wcs | 33 | -1.45 % (1.08 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-typ-typ | 86 | -1.58 % (1.32 V, 125 °C) | +0.20 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-typ-bcs | 112 | -1.41 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-typ-bcs | 113 | -1.64 % (1.32 V, 125 °C) | +0.01 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-typ-wcs | 65 | -1.65 % (1.32 V, 125 °C) | +0.25 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-bcs-typ | 127 | -1.18 % (1.32 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | 0 | PASS | unresolved |
| ff-bcs-typ | 128 | -1.42 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-bcs-bcs | 159 | -1.22 % (1.32 V, 125 °C) | +0.14 % (1.32 V, 0 °C) | 0 | PASS | unresolved |
| ff-bcs-wcs | 102 | -1.26 % (1.32 V, 125 °C) | +0.34 % (1.32 V, 0 °C) | 0 | PASS | unresolved |
| ff-bcs-wcs | 103 | -1.52 % (1.32 V, 125 °C) | +0.08 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ff-wcs-typ | 52 | -1.86 % (1.08 V, 125 °C) | +0.28 % (1.32 V, 25 °C) | 0 | PASS | FAIL |
| ff-wcs-typ | 53 | -2.15 % (1.08 V, 125 °C) | -0.02 % (1.32 V, 25 °C) | 0 | PASS | FAIL |
| ff-wcs-bcs | 75 | -1.95 % (1.08 V, 125 °C) | +0.03 % (1.32 V, 25 °C) | 0 | PASS | FAIL |
| ff-wcs-wcs | 35 | -2.16 % (1.08 V, 125 °C) | +0.11 % (1.32 V, 25 °C) | 0 | PASS | FAIL |
| ss-typ-typ | 80 | -1.56 % (1.08 V, 125 °C) | +0.66 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-typ-bcs | 106 | -1.59 % (1.08 V, 125 °C) | +0.57 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-typ-wcs | 60 | -1.72 % (1.08 V, 125 °C) | +0.55 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-bcs-typ | 121 | -1.38 % (1.08 V, 85 °C) | +0.70 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-bcs-bcs | 151 | -1.20 % (1.08 V, 85 °C) | +0.84 % (1.32 V, -15 °C) | 0 | PASS | unresolved |
| ss-bcs-bcs | 152 | -1.41 % (1.08 V, 85 °C) | +0.63 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-bcs-wcs | 96 | -1.28 % (1.08 V, 105 °C) | +0.85 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-bcs-wcs | 97 | -1.54 % (1.08 V, 105 °C) | +0.59 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| ss-wcs-typ | 47 | -1.84 % (1.08 V, 125 °C) | +0.50 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ss-wcs-bcs | 68 | -1.63 % (1.08 V, 125 °C) | +0.66 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ss-wcs-bcs | 69 | -1.88 % (1.08 V, 125 °C) | +0.39 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| ss-wcs-wcs | 30 | -1.93 % (1.08 V, 125 °C) | +0.46 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| fs-typ-typ | 83 | -0.88 % (1.08 V, 55 °C) | +0.50 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| fs-typ-typ | 84 | -1.14 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| fs-typ-bcs | 109 | -0.88 % (1.08 V, 55 °C) | +0.47 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| fs-typ-bcs | 110 | -1.12 % (1.08 V, 55 °C) | +0.23 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| fs-typ-wcs | 63 | -1.08 % (1.08 V, 55 °C) | +0.33 % (1.32 V, 0 °C) | 0 | PASS | PASS |
| fs-bcs-typ | 124 | -0.84 % (1.08 V, 25 °C) | +1.65 % (1.08 V, 125 °C) | 0 | PASS | FAIL |
| fs-bcs-typ | 125 | -1.07 % (1.08 V, 25 °C) | +1.41 % (1.08 V, 125 °C) | 0 | PASS | FAIL |
| fs-bcs-bcs | 155 | -0.85 % (1.08 V, 25 °C) | +1.71 % (1.08 V, 125 °C) | 0 | PASS | FAIL |
| fs-bcs-bcs | 156 | -1.05 % (1.08 V, 25 °C) | +1.50 % (1.08 V, 125 °C) | 0 | PASS | FAIL |
| fs-bcs-wcs | 100 | -1.02 % (1.08 V, 25 °C) | +1.40 % (1.08 V, 125 °C) | 0 | PASS | FAIL |
| fs-wcs-typ | 50 | -1.06 % (1.08 V, 85 °C) | +0.33 % (1.32 V, 25 °C) | 0 | PASS | PASS |
| fs-wcs-bcs | 72 | -1.06 % (1.08 V, 85 °C) | +0.29 % (1.32 V, 25 °C) | 0 | PASS | PASS |
| fs-wcs-wcs | 33 | -1.20 % (1.08 V, 85 °C) | +0.22 % (1.32 V, 25 °C) | 0 | PASS | unresolved |
| sf-typ-typ | 83 | -1.27 % (1.08 V, 125 °C) | +0.54 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| sf-typ-bcs | 109 | -1.22 % (1.08 V, 125 °C) | +0.53 % (1.32 V, -15 °C) | 0 | PASS | unresolved |
| sf-typ-bcs | 110 | -1.45 % (1.08 V, 125 °C) | +0.29 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| sf-typ-wcs | 63 | -1.51 % (1.08 V, 125 °C) | +0.35 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| sf-bcs-typ | 124 | -1.04 % (1.08 V, 125 °C) | +0.62 % (1.32 V, -15 °C) | 0 | PASS | PASS |
| sf-bcs-typ | 125 | -1.27 % (1.08 V, 125 °C) | +0.38 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| sf-bcs-bcs | 155 | -0.98 % (1.08 V, 125 °C) | +0.61 % (1.32 V, -15 °C) | 0 | PASS | PASS |
| sf-bcs-bcs | 156 | -1.19 % (1.08 V, 125 °C) | +0.40 % (1.32 V, -15 °C) | 0 | PASS | unresolved |
| sf-bcs-wcs | 100 | -1.27 % (1.08 V, 125 °C) | +0.44 % (1.32 V, -15 °C) | 0 | PASS | FAIL |
| sf-wcs-typ | 50 | -1.54 % (1.08 V, 125 °C) | +0.34 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| sf-wcs-bcs | 72 | -1.50 % (1.08 V, 125 °C) | +0.31 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| sf-wcs-wcs | 32 | -1.40 % (1.08 V, 125 °C) | +0.53 % (1.32 V, 0 °C) | 0 | PASS | FAIL |
| sf-wcs-wcs | 33 | -1.71 % (1.08 V, 125 °C) | +0.21 % (1.32 V, 0 °C) | 0 | PASS | FAIL |

**Fleet results by corner at ±1.2 %**

| Outcome | Corners |
|---|---|
| Misses at every possible code | 25 |
| Misses at one of two possible codes | 5: ff/bcs/typ, ff/bcs/wcs, ss/bcs/bcs, sf/bcs/typ, sf/typ/bcs |
| Inside at every possible code | 11: tt/typ/typ, tt/typ/bcs, tt/typ/wcs, tt/bcs/typ, tt/bcs/bcs, tt/bcs/wcs, fs/typ/typ, fs/typ/bcs, fs/typ/wcs, fs/wcs/typ, fs/wcs/bcs |
| Uncertainty reaches the limit | 4: tt/wcs/bcs, ff/bcs/bcs, fs/wcs/wcs, sf/bcs/bcs |

The change from the previous record is ss/bcs/wcs, which moves from "code 97
lacks fleet data" to a miss at both codes.

### Terms

Over the 62 complete grids, in units of frequency. The interaction is what the
sum of the other three terms leaves.

| Term | Lowest | Highest |
|---|---|---|
| Calibration residual | −0.17 % (sf/wcs/wcs code 33, 1.20 V, 25 °C) | +0.16 % (ff/wcs/typ code 52, 1.20 V, 25 °C) |
| Supply alone, at 25 °C | −1.02 % (ss/bcs/wcs code 96, 1.08 V, 25 °C) | +0.55 % (ss/bcs/wcs code 96, 1.32 V, 25 °C) |
| Temperature alone, at 1.20 V | −2.10 % (ff/wcs/wcs code 35, 1.20 V, 125 °C) | +0.33 % (fs/bcs/bcs code 156, 1.20 V, 125 °C) |
| Interaction | −0.86 % (fs/bcs/bcs code 155, 1.32 V, 125 °C) | +2.23 % (fs/bcs/bcs code 155, 1.08 V, 125 °C) |

The terms are those of the previous record to a rounding digit; the grid is
the same circuit measured again with the corrected deck. No device
attribution beyond decision record 0011 was made.

## What this record does and does not show

- **Met in part:** the calibration rule of the issue for the present core. All
  256 codes at 42 of 45 corners at 1.20 V / 25 °C are measured with 20
  verified cycles; the nearest code and every code that can be nearest are
  named at each of the 45 corners, over all 256 codes at 42 and from the
  six-code window at 3; all 45 nearest codes are interior.
- **Met:** every candidate is held over all 24 points on the fleet with
  verified swing, and every interval lies inside ±2.5 %.
- **Not met:** the nearest code is not established at 17 corners. The issue
  says overlapping intervals leave the selection unresolved, and so does
  `grade`: a campaign pass needs one code at each corner. Any of the 2¹⁷
  admissible selections would meet ±2.5 % at every point, but the record
  does not claim the pass.
- **Not met:** the ±1.2 % stretch.
- **Not run:** the baseline core, all 256 codes at sf/typ, a physical release
  at −40 °C or a slow corner, mismatch.

## Fleet

Three requests, 2,225 decks, all on the batch fleet: the calibration (720
decks in 15 jobs), the ties (17 decks, one job) and the grid (1,488 decks in
7 jobs). The calibration ran from 09:37 to 11:53 UTC. Five of its 15 jobs were
refused for `batch_no_capacity` (shared vCPU budget) and launched on a later
retry, three of them only after a 900 s wait had run out once; the twelfth
ran 25 minutes on a Spot instance the fleet reclaimed and returned nothing.
The grid ran in 48 min with 4 jobs at a time and no refusal; the ties in
10 min. Nothing ran locally. Job ids, per-unit status, duration, deck and
transcript digests and the worker's PDK stamp are in `reports.json.xz`; the
request decks are regenerated and checked by digest at replay. Decks are
generated by `balance.py` as the [README](../../README.md#charge-balance-measurement-balancepy-current-method)
describes, with `collect --extrema` for the ties and the grid.

## Replay

`python3 replay.py` recomputes `summary.json` from the archives beside it:
`leak.tar.xz` holds the 40 leakage decks with their worker transcripts;
`calibration-revised.jsonl.xz` every rising crossing of the 12,096 calibration
runs and the weakest cycle of each; `ties-revised.jsonl.xz` and
`grid-revised.jsonl.xz` every crossing and every cycle's extrema with their
times. The replay matches each archived unit to a successful entry of
`reports.json.xz` with the pinned worker PDK stamp and the same deck and
transcript digests (2,177 units; the 48 calibration decks that returned nothing
are listed in `summary.json`). It checks each unit's deck against the deck `balance.py`
writes for its point from `core-revised.spice`, the archived curves and the
bank in `design/`, recomputes the nearest and possible codes over all 256 at
every calibrated corner and compares them with `window-codes-revised.json`,
requires every tight repeat to overlap its calibration interval and the grid's
trim point to overlap what calibration and repeat allow together (58 of the 62
trim points), compares the two sf/typ/bcs repeats with the grid, and reproduces
both verdicts and the terms with the window's codes. It stops if
any differs. The trim points of sf/typ/typ code 83 and sf/typ/wcs code 63 have
neither a calibration nor a repeat here, so nothing in this record checks them.
`tables.py` prints the two tables above from `summary.json`.
