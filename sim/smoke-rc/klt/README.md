# Smoke bench: passive-corner check on the batch fleet

`corners.request.json` runs the same circuit as the harness bench at five
corners, so a multi-corner run goes to the fleet rather than the worker:

```sh
klt sim sim/smoke-rc/klt/corners.request.json --wait-for-capacity 600 -o <dir>
```

Run of 2026-12-28, job `klt-sim-8c82df348481` (ngspice 47, klt runner 0.10.0,
PDK 0.3.0), schematic netlist, MOS typical, 27 C, 1.2 V.
`t_rc = t_cross - 5.05 ns`:

| Corner (MOS-R-C) | t_cross (ns) | t_rc (ns) | vs. typical |
|---|---|---|---|
| tt-typ-typ | 20.87185 | 15.82185 | |
| tt-bcs-typ | 19.29338 | 14.24338 | -10.0 % |
| tt-wcs-typ | 22.45036 | 17.40036 | +10.0 % |
| tt-typ-bcs | 19.34097 | 14.29097 | -9.7 % |
| tt-typ-wcs | 22.40240 | 17.35240 | +9.7 % |

This shows the corner libraries take effect. It is not a frequency or accuracy
figure.
