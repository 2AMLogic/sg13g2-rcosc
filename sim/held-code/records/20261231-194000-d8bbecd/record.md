# Partial settled campaign on the revised core, and a settling-test defect (#48)

**Settled grade: pending.** The campaign is incomplete. At the winners of two
tested five-code brackets, measured errors at 1.08 V miss ±2.5 % and the
±1.2 % stretch. These are not a settled C5 verdict: the codes were not selected
across 0–255 and the frequencies are not shown to be steady state
([below](#misses-at-tested-bracket-winners)). #48 stays open.

**Conditions of every figure below.** Schematic, not extracted. Revised core
(`design/rcosc_core.spice`, sha256 `86e036d6…f7e006`) on the bank of record
0010 (`design/netlist/rcosc_trim.spice`, sha256 `595f252c…f1b7a0`), circuit
and deck generator at `d8bbecd`. Trim code selected at 25 °C / 1.20 V and
held. 1.08 / 1.20 / 1.32 V, −40 to 125 °C, joint MOS × resistor × capacitor
corners. 20 fF on `out`, 50 fF on `cap`, 0.27 fF per bank bottom plate, ideal
static trim drives, no mismatch. Error is `f/16 MHz − 1`. `f` is 20 cycles
between rising crossings at half the actual supply, taken from the **last
window each transient reached** (starting 8 to 128 µs after release).

The baseline core was not run.

## Coverage

| Stage | Requested | Completed | Within 20 ppm | Not within 20 ppm at the last attempt |
|---|---:|---:|---:|---:|
| Calibration (screen code ±2, 25 °C / 1.20 V) | 225 | 54 | 22 | 32 |
| Grid (at the earlier screen's codes) | 1,080 | 420 | 259 | 161 |

The rest hit the fleet's 3,600 s job limit or were refused for shared vCPU
capacity. The [settling defect](#settling-test-defect) made this much worse. A
missing unit contributes no frequency and no verdict. No 256-code sweep was
run.

## Misses at tested bracket winners

Four corners have all five calibration codes within 20 ppm, with the nearest
code inside the measured bracket. The other 251 codes were not run, so the
winner rests on monotonicity. Two of these corners have grid points at that code (24 points for ss/bcs/wcs, 12 for
ss/wcs/typ):

| MOS / R / C | Code | Error at 25 °C, 1.20 V | Points below −2.5 % at 1.08 V | Of those, within 20 ppm |
|---|---:|---:|---:|---:|
| ss/wcs/typ | 52 | +0.080 % | 8 of 8 | 4 |
| ss/bcs/wcs | 97 | +0.105 % | 8 of 8 | 4 |

The points within 20 ppm are at −40 to 25 °C: ss/wcs/typ −2.96 % and
ss/bcs/wcs −2.78 % at −40 °C. The hot points are lower (to −3.43 %) and were
still moving downward. The same points are outside ±1.2 %.

**Why the grade is pending.** All ten nominal calibration runs in these two
brackets, and the −2.96 % and −2.78 % cold points, stopped at D = 4 µs. The
[same rule can stop early](#slow-drift): the first attempt of
`tt-wcs-wcs-043-1.20--015` has 19.104 ppm spread, and its frequency at
D = 64 µs is a further 515 ppm lower. #48 requires the code nearest 16 MHz
across 0–255 and steady-state grid measurements.

## Other grid points

Across all 420 completed points, at the earlier screen's codes: 76 are below
−2.5 % (all at 1.08 V, 18 corners) and none is above +2.5 %. Lowest is
−3.48 % (fs/wcs/wcs, code 43, 1.08 V, 125 °C).

**Many of these may not be held-code errors.** The nominal (25 °C, 1.20 V)
frequency at several of the screen's codes is at least 1.01 % low
(ff/wcs/typ), so settled selection would pick lower codes and move those
corners up. Only the two rows
in the table above are tied to a tested bracket winner. The earlier screen's high
side (to +3.23 %) does not appear in the completed points, but the coverage
does not show that it is gone.

## Slow drift

Frequency falls for tens to hundreds of microseconds after release, by up to
1.10 % between the first window (4 µs) and the last. No completed unit rose by
more than 4 ppm. Where a transient reached steady state, the fall ended
abruptly. Consequences:

- A window that has not converged gives an upper bound on the steady-state
  frequency, on the assumption that the drift stays monotonic.
- Early-window code selection is biased high in code at the corners that drift.
- **The acceptance rule can pass a point that is still drifting.** When leakage
  is small (cold), two windows a few µs apart agree within 20 ppm long before
  steady state. "Within 20 ppm" above means only that.

A plausible cause is the floating bottom plates of the switched-off trim units,
which drift on leakage until a junction clamps them. This was **not**
measured. If it is right, an initial condition on those nodes would reach
steady state far sooner. The fleet probe for that was refused for capacity.

## Settling-test defect

ngspice stores a `meas … WHEN` result to about seven significant digits, while
printing it at full precision. The deck compared periods from the stored
values, whose rounding is 10 ps for crossings from 10 to 100 µs and 100 ps
beyond. Over ten cycles (625 ns) that is about 16 and 160 ppm against a 20 ppm
tolerance. Late attempts therefore often ran to 64 µs even when the
printed crossings agreed. Of the 259 grid points within 20 ppm by the printed
values, 25 were not accepted in-deck (`accepted_in_deck` in the CSVs), and 3
accepted in-deck are outside 20 ppm on recheck. `collect` rejects a whole
campaign on such a disagreement.

`settling.py` now compares `TRIG`/`TARG` intervals, which are differenced
before rounding. The stored interval is itself rounded to seven digits, so the
deck prints the four values it compares and `collect` decides from those.
`sim/tests/test_held_code.py` covers both with ideal sources (a late window
after 64 µs, and periods on each side of 20 ppm). `summarize.py` differences
the printed crossings for these archived decks, which printed no intervals. No PDK campaign has been run
with the fixed generator.

Because the generator changed, replay
[20261231-162700-7b4f751](../20261231-162700-7b4f751/record.md) from a checkout
of `d8bbecd`; its `replay.py` compares regenerated decks byte for byte.

## Repair screen (early window, not a grade)

Eight corners, fixed codes, crossings 10–30. Error is
`f(V,T) / f(1.20 V, 25 °C) − 1` within each corner, at (1.08 V: −40, 25,
125 °C), (1.20 V: 25 °C) and (1.32 V: −40, 125 °C). The drift above applies to
these numbers too. None of the changes meets ±2.5 %.

| Candidate | Change | Low % | High % | Nominal tt current (µA) |
|---|---|---:|---:|---:|
| base | none | −3.04 | +3.17 | 91 |
| rb80 | bias resistor 110 → 80 µm | −2.84 | +2.88 | 111 |
| rb60 | bias resistor 110 → 60 µm | −2.78 | +2.85 | 135 |
| latch2 | latch widths × 2 | −2.94 | +3.15 | 92 |
| pairw2 | comparator pairs 4 → 2 µm wide | −3.31 | +2.64 | 88 |
| rt70 | timing resistor 50 → 70 µm | — | — | not evaluable: crossing 30 beyond 2.4 µs |

The other six candidates in [`screen/screen.py`](screen/screen.py) (tail,
second-stage, driver and ladder changes) were refused for capacity and have no
result. More bias current buys about 0.25 % for 44 µA and is not enough alone.

## Replay

From the repository root:

```sh
set -eu
R=sim/held-code/records/20261231-194000-d8bbecd
D=$(mktemp -d)
tar -xJf "$R/evidence.tar.xz" -C "$D"
mkdir "$D/o"
python3 "$R/summarize.py" "$D" "$D/o"
for f in cal.csv grid.csv summary.json; do cmp "$D/o/$f" "$R/$f"; done
```

`evidence.tar.xz` holds each completed unit's submitted deck, `unit.json`,
stdout and stderr, plus both requests. IHP-Open-PDK 0.3.0 models on the Spot
batch fleet, ngspice 47, client klt 0.10.18.dev48+g30d7b743d3bd. The screen's
decks and logs are in `screen/evidence.tar.xz`, with crossings summarised in
`screen/screen.csv`.
