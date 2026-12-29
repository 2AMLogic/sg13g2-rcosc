# Record 20261229-081902-69b3a34: trim bank, bench repairs and boundary probe

Schematic stage. Rules: decision record 0005. **No transient step, span,
supply or mismatch verdict is claimed.** This record supersedes parts of
record `20261229-052100-097aa6a`, which stays as written.

## Why

Review of PR #14 found that the benches and grader of record 0001 could not
produce a trustworthy verdict.

| Defect | Repair |
|---|---|
| `analyze.py` did not read batch-set reports, and failed on `monte_carlo: null` | reads `<name>/report.json`; accepts both row kinds |
| The ideal-switch deck instantiated the wrong subcircuit; its threshold used an undriven node | instantiates `rcosc_trim_ideal`; threshold is `vdd_val/2` |
| The Monte Carlo deck did not save the two probe currents | saves `i(vrp)`, `i(vsp)` |
| The refined sweep could never satisfy the all-code verdict; a zero step raised | refined sweep covers every code; zero steps are listed |
| Calibration accepted unbracketed codes; the final grade did not check the code that ran | bracket required; corner, supply and code checked; intermediates live in the run directory |
| Record 0005 misstated monotonicity, comparator softness, latch pole and unit capacitance | corrected |

## Effect on record 0001

- `bench_refined.spice` and `sweep_refined.request.json` (120 units) are
  superseded by the 768-unit request. The two refined jobs listed there do
  not satisfy the grader.
- `bench.spice` differs only in two comment lines; `sweep.request.json` is
  unchanged.
- `ideal_trim.spice` and `bench_mc.spice` were unusable as recorded.

| File | SHA-256 |
|---|---|
| `design/netlist/rcosc_trim.spice` | `f7817af0a939e33e3133b6027e721e92bc6272dca94239c43c17436f534ba62b` |
| `bench.spice` | `87f147c29dc040f638a0be5763b603e960de756615e1ac10a62f582be0846091` |
| `bench_refined.spice` | `c2a40de88046973f51b725652a147dd2c65b6772ce294f49238df2f0808a9be3` |
| `bench_mc.spice` | `15b9250eb6847f3029cae73c52a64ccfe53b279e2505e149b1d5e8612bd13ff0` |
| `ideal_trim.spice` | `32db6d3c89bc0b2b81cdec660b3f049a33ac34ffffee683f07b5f5ef90a2872a` |
| `sweep.request.json` | `b8e7ad236d01afff79097c1a14b15035782414952808604ca4c5dfc8a9721880` |
| `sweep_refined.request.json` | `3f85412e6b4dd663f56d4439e865cf19f15fe6fadc14e79d5201d7516cfedc10` |

## Local checks (ngspice 47, PDK v0.3.0, tt / typ / typ, 25 °C, 1.2 V, code 100)

One-unit `klt sim --backend local` runs, shortened to 200 ns. They show the
decks load and probe, and grade nothing.

- Monte Carlo deck, mismatch off: all four probes return (`i_rp` −30.2 µA,
  `v_c1` 33.7 mV, `v_c2` 370 mV, `i_sw` −60.6 µA).
- Ideal deck, peak trim-node voltage 100 to 200 ns: enabled `nf0` 64 nV and
  `nc5` 1.0 µV; disabled `nf14` 37 mV and `nc6` 28 mV (floating).

## Segment-boundary probe: the step limit is exceeded

`python3 sim/trim-bank/ac_step.py WORKDIR` (AC, 16 MHz, 0.6 V on `vc`, tt,
`cap_typ`, 25 °C, schematic, with the trim-node allowances):

| Code | C at `vc` (fF) |
|---|---|
| 0 | 145.434 |
| 1 | 147.761 |
| 15 | 180.333 |
| 16 | 188.238 |
| 17 | 190.565 |

Fine steps are 2.33 fF; the 15 → 16 step is 7.91 fF. By arithmetic on the
39.7 kΩ resistor that is about 435 ps, roughly 0.9 % of the period, above
the 0.5 % limit. It is not a transient measurement. It indicates the bank
needs a design change under #5.
