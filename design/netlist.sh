#!/usr/bin/env bash
# Redraw the #6 schematics and netlist them with `klt netlist`.
#   design/netlist.sh            regenerate design/netlist/*.spice
#   design/netlist.sh --check    fail if the committed netlists drifted
set -euo pipefail
cd "$(dirname "$0")/.."
PDK_ROOT="${PDK_ROOT:-$HOME/share/pdk}"
[ "${1:-}" = "--check" ] || python3 design/gen_schematics.py
for block in rcosc_bias rcosc_standin_core rcosc_div2 rcosc_trim; do
  klt netlist "design/$block.sch" --block --rcfile design/xschemrc \
    --pdk ihp-sg13g2 --pdk-root "$PDK_ROOT" \
    -o "design/netlist/$block.spice" "$@"
done
