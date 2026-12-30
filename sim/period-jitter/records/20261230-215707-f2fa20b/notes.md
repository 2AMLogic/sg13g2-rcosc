# Run notes

## The one failed check

`spectrum_fit_rel` fails: the form `W + K/f^a + C f^2` misses some of its own
`.noise` points by up to 56 % at 2 or 3 bias points of about 3000 per corner.
All of them belong to one device, `xosc.xb.xmpst2`, the weak always-on PMOS of
the startup circuit, where the spectrum steps up near 100 MHz. Those points
carry less than 2e-6 of the white-noise variance at every corner. The limit
was not changed. `analyze.py` exits 1 because of this check.

## Changes made after first looking at data

The limits in `../../limits.json` (commit e7b0ea4) are unchanged. These parts
of the method did change while it was being brought up:

* **Spectrum fit.** It started as `W + K/f^a`. A single-corner probe showed an
  `f^2` rise in nearly-off devices (about half the bias points missed), so the
  `C f^2` term was added.
* **Resistor check.** It first compared at 0.4 V and 1 GHz and read 3.2 %,
  against a 2 % limit. `4kT/R` is an equilibrium law, so it now reads at 1 mV
  and 1 MHz. Moving the voltage alone left the 3.2 %; the frequency was the
  cause (the `rhigh` model's spectrum rises toward 1 GHz).
* **Upper HF column.** It first extrapolated `C f^2` to 10 GHz and gave
  162 ps at the nominal corner against 68.5 ps. No level of the simulated
  spectra supports that, so it now takes each bias point's highest level up to
  1 GHz. Rise above 1 GHz is not bounded.
* **Step and phase count.** Planned as 50 ps and 200 phases (refined 25 ps,
  400); run as 100 ps and 120 (refined 50 ps, 240) for run time. The refined
  comparison is within 0.5 %.
* **Direct runs.** The first submission ran out of its 1700 s deck limit, and
  the gated case stopped with "timestep too small" because a 100 ps noise
  sample fell on the EN edge. Rerun with 1200 periods (was 1500) and a
  100.03 ps sample interval. None of the first submission's values is used.

## Reading the direct runs

The five cases agree with the prediction within 5.4 %. A standard deviation
from 1200 periods has a statistical error of about 2 % or more, and `trnoise`
cannot be seeded, so a rerun will move these numbers by a few percent. The
doubled-amplitude ratio is 1.83 where 2 is expected (8.7 %, limit 10 %): the
two cases are off their predictions in opposite directions (+5.4 %, -3.8 %).

## Not covered

* The direct runs exercise white noise at three nodes. No transient run tests
  the flicker path.
* `.noise` on an isolated device is the reference for the device spectra. The
  accuracy of the PDK noise models themselves is not tested.
* The seven corners are a subset of the joint grid.
* The fleet runs are not reproducible from committed files alone: raw logs are
  not kept. `evidence.json.gz` holds the responses, fitted spectra, phases and
  direct-run edge times that the figures are computed from.
