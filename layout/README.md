# layout

Physical verification (DRC/LVS) and its tooling. Where the artifacts land is decided by the flow this repo adopts.

## DRC smoke check

Runs `klt drc` at the commit `toolchain.json` pins, without touching any
installed `klt`. From the repo root:

```sh
K="$(python3 -c 'import json; print(json.load(open("layout/toolchain.json"))["klt_install"])')"
O="$(mktemp -d)"
uvx --from "$K" python layout/make_smoke_gds.py "$O/smoke.gds"
(cd "$O" && uvx --from "$K" klt drc --deck sg13g2 smoke.gds)
```

This is klt's **curated** `sg13g2` deck, not the PDK-native one. The input is a
single Metal1 rectangle, so only the two Metal1 rules have geometry to check:
it proves the tool and deck load, and is not a signoff of anything.
