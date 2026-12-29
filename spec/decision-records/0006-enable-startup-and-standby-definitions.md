# 0006 — Definitions for enable, startup, short pulse, duty and standby

Status: proposed
Date: 2026-12-28
Issue: #6
Classification: a measurement-method record. It declares pass rules for the
issue #6 runs but sets no spec row or bound; rows 6, 7 and 10 stay as #1 leaves
them. (Numbered after its issue so that records in flight do not collide.)

Written and committed before the graded runs. The debug runs that preceded it
(single points, to get the circuit working) are not evidence.

## Pin behaviour

`EN` high runs the oscillator; `EN` low disables it and holds the output low.
Every time below is measured from the `EN` 50 % crossing (50 % of VDD). `EN`
edges are 1 ns. The output is measured into 20 fF.

## Disabled periods

- **Long**: the DC operating point with `EN` low, that is, disabled for ever.
  The run starts from that solution and raises `EN` 100 ns later. No `.ic`,
  `.nodeset` or `uic` is used.
- **Short**: `EN` low for 20 ns, from a running oscillator. Four per run, with
  the disable instants offset by 0, 16, 32 and 48 ns against a fixed spacing, so
  that they fall at different phases of the output.
- 20 ns is also the shortest disable this block claims to handle. A shorter
  `EN` pulse is not characterised.

A state is shown unique by sampling every state node at the end of each short
disable, and in the long-disabled operating point: each must be within 10 % of
VDD of its declared level. A node that fails this must be started from each
value it can reach.

## Startup

- **Final frequency** `f_final`: from the mean period of the last 10 complete
  output cycles of the same enabled segment of the same run (`T_final`).
- A **cycle** runs from one rising 50 % crossing to the next.
- A cycle is **good** when its period is within 5 % of `T_final` and it reaches
  at least 90 % of VDD and at most 10 % of VDD.
- **Startup time**: from the `EN` rising 50 % crossing to the end of the first
  cycle from which all later complete cycles of the segment are good.
- **Horizon**: each enabled segment lasts at least 1.5 µs (2 µs after the long
  disable).
- **Non-start**: fewer than 15 complete cycles in the segment, or no startup
  time, or fewer than 10 good cycles after it.
- **Pass**: starts, with a startup time of at most 2.0 µs. 2.0 µs is the draft
  README figure, used here as the pass rule of these runs, not as a ratified
  bound.

## Short pulse

Checked on the output from the `EN` rising edge to the next disable (or the end
of the run):

- every high and every low interval between two 50 % crossings is at least
  `0.4 × T_final` (80 % of a nominal half period);
- every excursion that leaves the low band (≤ 10 % of VDD) reaches 90 % before
  it returns, and the converse for the high band. A partial swing therefore
  fails whatever its width.

The low level before the first rising edge is not a pulse. A pulse cut short by
`EN` falling lies outside this check; its width is reported separately.

## Duty cycle

High time over period, both at 50 %, for **every** complete cycle of the last
1 µs of the first enabled segment. The minimum and maximum are recorded per
point. No limit is applied; #1 owns row 7.

## Standby

- Sequence: `EN` high for 1 µs, then low for 1 ms.
- Windows: averages of the VDD supply current over 100 µs, taken back to back
  from 100 µs after the disable.
- **Settled** when the last three windows agree within 1 % of their mean, or
  within 0.1 nA. The mean of the last window is the recorded value, with the
  largest output voltage seen in it.
- Solver: `gmin=1e-15`, `abstol=1e-15`, so that the simulator's own shunt
  conductance does not set the result.
- Points: `ff`, 125 °C, 1.32 V and `tt`, 27 °C, 1.2 V.

## Leaving the zero-current state

Two independent runs, neither with an imposed initial condition:

1. the long-disabled startup above, where the operating point holds both bias
   diode nodes at their rails;
2. a supply ramp from 0 V with `EN` tied to VDD (10 µs ramp), which has no
   clamp-release edge. It passes when the output meets the good-cycle rule over
   the last 10 cycles, 3 µs after the ramp ends.

## Corners and held settings

45 points: MOS `tt ff ss fs sf` × −40 / 27 / 125 °C × 1.08 / 1.2 / 1.32 V, with
resistors and capacitors at `res_typ` / `cap_typ`. No trim code exists on the
stand-in core. The R and C corners are not covered by these runs.

## Stand-in core

#4 has no core yet, so these runs use a stand-in relaxation core. Results made
with it do not close #6: the startup, short-pulse, duty and standby runs must
be repeated on the #4 core.

## Amendment, 2026-12-28: solver settings

Added while bringing the decks up, without changing any definition or pass rule
above:

- All decks carry `.option cshunt=1e-17` (0.01 fF per node). Without it ngspice
  aborted a full-length run with "timestep too small" on a comparator edge.
- The two standby decks also carry `.option method=gear reltol=5e-3`. With the
  0.5 µs maximum step of a 1 ms run, the trapezoidal default aborted on the
  `EN` edge at `tt`, 27 °C. The `ff` point ran both ways and read the same
  1.798 µA.
- The `start`, `ramp` and `noinj` decks carry
  `.option abstol=1e-11 vntol=1e-5 chgtol=1e-15`. In the first fleet run with
  `cshunt` alone, ngspice aborted 18 of 45 `start` points and 15 of 45 `ramp`
  points with "timestep too small"; those runs were not graded. `abstol` and
  `vntol` are ten times looser than the ngspice defaults, `chgtol` ten times
  tighter. The pass rules are unchanged.

## Amendment, 2026-12-29 — integrated #4 core

**Design decision.** Take the output directly from the two-inverter buffer of
the #4 NAND latch. The sizing centre is 16 MHz at that pin. A divide-by-two
would require a 32 MHz core and give the comparator delay a larger share of
each period. Direct output makes charge/discharge asymmetry visible in both
the duty and the minimum pulse measurements.

The integrated schematic is `design/rcosc_enabled.sch` (`vdd vss en out cap`).
The #6 beta multiplier, injector and enable buffers supply both comparator
tails. Their W/L values are 2/1 µm (NMOS) and 4/1 µm (PMOS) for these bias
voltages. The standalone #4 cell still serves the period-split bench. The
integrated timing network uses a 0.5 × 60 µm rppd and the #4 25.8 × 25.8 µm MIM.
All integrated benches include 17.37 fF on `cap` and 20 fF on `out`.
There is no trim bank or code. The MOS, R and C sections and all pass rules
above apply.

Disable opens the bottom of the three-segment reference ladder and pulls
both taps and its switched end to VDD. This removes the DC path across the
ladder. A 4 × 4 µm MIM at each tap lets the references reach their operating
levels promptly on enable. The timing capacitor is discharged and the
comparators force reset on the latch. The [disabled-state table](../../design/README.md#integrated-oscillator)
identifies the expected level of every node sampled in the DC solution and
just before each short disable ends.

**Graded runs.** Use Gear integration and a 0.1 ns maximum step for the enable
and supply-ramp transients, with the tolerances declared for `start` above.
Keep every output sample for the partial-swing test. Use the EN 50 % crossings
for the grading windows and allow a full 1.5 µs after the final enable.
Ten later complete good cycles must follow the cycle whose end defines
startup time. Record each steady-window duty as well as the extrema.
Standby retains its tighter current tolerances and nine averaging windows.
The bias departure tests are the clamped DC start and the 10 µs supply ramp.
They measure startup with the injector present. Establishing its necessity
would require another experiment.

This amendment precedes the integrated evidence runs. Schematic sizing and
solver probes, including the nominal enable sequence and the previously
troublesome cold `sf` ramp, were used in design bring-up.

The first hot standby transient at `reltol=5e-3` stopped at 154 ns on an
active edge before the disable. For both standby points use Gear with
`reltol=1e-3 trtol=1 chgtol=1e-17 itl4=100`, retaining the 0.5 µs maximum
step and `gmin=abstol=1e-15`. Only a completed 1 ms disable can supply the
nine current and output windows.

In the first nominal integrated run, the original absolute-time schedule
placed the last three disables at nearly identical phases following reset.
For the phase test, measure each offset from the preceding re-enable. The
first disable follows 2 µs of operation. The next three follow 1.5 µs plus
16, 32 and 48 ns of enabled time respectively. Each disable is still 20 ns
between EN half-supply crossings. The final segment lasts 1.5 µs.
