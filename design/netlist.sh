#!/usr/bin/env bash
# Netlist the committed schematics with `klt netlist`. The netlists are build
# products: never hand-edit them.
#   design/netlist.sh            redraw the #6 sheets, regenerate all netlists
#   design/netlist.sh --check    fail if a committed netlist drifted
#
# Two sets of sheets, each with its own generator, rcfile and output:
#   #6  gen_schematics.py -> rcosc_{bias,standin_core,div2}.sch
#                         -> design/netlist/*.spice   (design/xschemrc)
#   #4  gen_rcosc.py      -> rcosc_core.sch + cells/*.sch
#                         -> design/rcosc_core.spice  (the PDK's xschemrc)
# gen_rcosc.py is not run here: run it after editing its sizing table.
#
# Both sets have a different subcircuit called `rcosc_bias`
# (design/rcosc_bias.sch and design/cells/rcosc_bias.sch), so one simulation
# deck cannot include netlists from both.
set -euo pipefail
cd "$(dirname "$0")/.."
PDK_ROOT="${PDK_ROOT:-$HOME/share/pdk}"
PDK="${PDK:-ihp-sg13g2}"
[ "${1:-}" = "--check" ] || python3 design/gen_schematics.py
for block in rcosc_bias rcosc_standin_core rcosc_div2; do
  klt netlist "design/$block.sch" --block --rcfile design/xschemrc \
    --pdk ihp-sg13g2 --pdk-root "$PDK_ROOT" \
    -o "design/netlist/$block.spice" "$@"
done
# --relative-paths keeps the sch_path / sym_path comments independent of
# where the tree is checked out; --pdk / --pdk-root pin the provenance header.
klt netlist design/rcosc_core.sch --block --backend local \
  --rcfile "$PDK_ROOT/$PDK/libs.tech/xschem/xschemrc" \
  --symbol-path "$PWD/design/cells" --relative-paths \
  --pdk "$PDK" --pdk-root "$PDK_ROOT" \
  -o design/rcosc_core.spice "$@"
