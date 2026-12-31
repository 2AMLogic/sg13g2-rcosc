# Period jitter (issue #9)

ngspice applies no device noise in `.tran`. It does in `.noise`. This study
puts the two together for the integrated oscillator
(`design/netlist/rcosc_enabled.spice`: #4 core, #6 enable and output path,
20 fF on the output, 17.37 fF on the timing pin).

The DUT has no trim bank, so **no trim code is held or chosen**. Results are
**schematic**, with no supply noise.

## Method

1. **Spectrum of each device.** Each MOSFET (PSP103) and resistor (r3_cmc) is
   put alone between voltage sources at the terminal voltages it has at a
   given phase of the oscillation, and `.noise` gives its current noise from
   1 Hz to 1 GHz. It is fitted as `W + K/f^a + C f^2`: thermal (and shot, as
   far as the model has it), flicker, and a capacitive-coupling term.
2. **Effect on the period.** In a transient of the whole circuit a small
   charge (1 fC on the timing node, 0.1 fC elsewhere) goes into one node at
   one phase, once with each sign. Half the difference of the two output
   periods per unit charge is `h(j, phase)`, for the periods j = -1..2 around
   the injection. A current through a device is the difference of its two
   nodes' responses.
3. **Sum.** White noise: `var = sum_j integral h^2 W/2 dphase`. Flicker:
   `i(t) = sign(V) sqrt(K(phase)) n(t)` with `n` stationary `1/f^a`, integrated
   against `|H(f)|^2` from 1 Hz (about one second of observation; 1 kHz is also
   reported).

### Bias dependence over the cycle

The noise is treated as quasi-static: at each phase a device has the spectrum
of a DC bias equal to its instantaneous terminal voltages. This is exact for
thermal noise in the usual sense of a memoryless source. For flicker noise it
is a modelling assumption, and measurements in the literature usually find
less noise under switched bias than it predicts. The PDK models offer nothing
better. The record gives the flicker share of each result, so the weight of
this assumption can be read off.

The 1/f current takes the sign of the voltage across the device, so that a
resistance or conductance fluctuation cancels when the current reverses (the
timing resistor does every half period).

### Phases, timestep and tolerances

| | nominal runs | refined run |
|---|---|---|
| maximum timestep | 100 ps | 50 ps |
| phases per period | 120 | 240 |
| periods per injection | 4 (one per lag) | 4 |
| solver | `method=gear reltol=1e-4 abstol=1e-12 vntol=1e-7 chgtol=1e-16 cshunt=1e-17` | same |

Phases are spread 35 % uniformly and the rest by how fast the node voltages
move. A pulse is a triangle of half-width 25 to 150 ps. There is no random
seed in steps 1 to 3.

### What is omitted

| Source | Reason |
|---|---|
| MIM capacitors (`cap_cmim`) | only a 55 mOhm series resistance; its noise current circulates through that resistor |
| MOSFET gate noise currents (induced gate noise and its correlation, gate leakage shot noise) | the isolated-device measurement takes the drain-source current with all terminals driven |
| the `C f^2` term | capacitive coupling, mostly in devices that are nearly off. The "upper HF noise" column raises every level to its largest value up to 1 GHz; rise above 1 GHz is not bounded |
| supply and EN source noise | outside the measurement |
| parasitic resistance and coupling | schematic netlist |

## Checks

Limits are in [`limits.json`](limits.json), committed before any comparison.

* The fit against its own ten `.noise` points, at every bias point used.
* Resistor thermal noise against `4kT/R` near equilibrium.
* The bias cell alone: in-circuit `.noise` at `nbias` against the isolated
  spectra carried through `.ac` transfer functions.
* **Direct transient noise**: a real `trnoise` current at one node, large
  enough to dominate, 1200 periods, against the value predicted from `h`. One
  case gates the current by the timing-node voltage, to test a bias-dependent
  source. This checks step 2 and the integration without using either.
  `trnoise` takes no reproducible seed, so a rerun gives different samples.
* Noise off (the numerical floor) and doubled amplitude.
* The refined run.

The direct runs test white noise only. The flicker integral is checked
analytically in `../tests/test_period_jitter.py`, not by transient noise.

## Running

```sh
cd sim/period-jitter
W=$(mktemp -d)
for stage in env baseline measure noise validate; do
  python3 jitter.py $stage $W       # write the decks
  python3 jitter.py submit $W $stage
done
python3 analyze.py $W               # writes records/<stamp>-<sha>/
```

All simulation runs on the batch fleet (`klt sim` deck lists). `analyze.py`
exits nonzero if any declared limit is exceeded. The injection decks of one
full run are about 300 units of several minutes each.
