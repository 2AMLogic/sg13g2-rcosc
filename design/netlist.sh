#!/usr/bin/env bash
#
# design/netlist.sh -- regenerate design/rcosc_core.spice from the schematics.
#
#   design/rcosc_core.sch (+ design/cells/*.sch) --(xschem, through
#   `klt netlist --block`)->  design/rcosc_core.spice
#
# The committed netlist is a build product of the committed schematics,
# never hand-edited. Re-run after any change to a .sch (or to
# design/gen_rcosc.py, which writes them) and commit both together.
#
# Usage (from the repository root):
#   ./design/netlist.sh          # rewrite design/rcosc_core.spice in place
#   ./design/netlist.sh --check  # regenerate to a temp file and diff; non-zero
#                                # exit means the committed netlist is stale
#
# `klt netlist` owns the xschem invocation: it forces the headless flags,
# bounds the run with a timeout and judges success by the netlist being
# freshly written rather than by xschem's exit status. The pinned PDK is
# resolved like sim/harness resolves it (sim/pdk.json search roots).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCH="${REPO_ROOT}/design/rcosc_core.sch"
OUT="${REPO_ROOT}/design/rcosc_core.spice"

PDK_ROOT="${PDK_ROOT:-$HOME/share/pdk}"
PDK="${PDK:-ihp-sg13g2}"
RCFILE="${PDK_ROOT}/${PDK}/libs.tech/xschem/xschemrc"

# --relative-paths keeps the sch_path / sym_path comments independent of
# where the tree is checked out; --pdk / --pdk-root pin the provenance
# header's PDK variant whatever $PDK the caller has or has not exported.
STAMP="$(mktemp -d)"
trap 'rm -rf "${STAMP}"' EXIT

netlist() {
  klt netlist "${SCH}" -o "${STAMP}/rcosc_core.spice" --backend local --block \
    --rcfile "${RCFILE}" --symbol-path "${REPO_ROOT}/design/cells" \
    --relative-paths --pdk "${PDK}" --pdk-root "${PDK_ROOT}" \
    "${@}" >/dev/null
}

if [[ "${1:-}" == "--check" ]]; then
  netlist
  if diff -u "${OUT}" "${STAMP}/rcosc_core.spice" >/dev/null; then
    echo "netlist.sh --check: design/rcosc_core.spice is up to date with the schematics"
    exit 0
  fi
  echo "netlist.sh --check: STALE -- re-run ./design/netlist.sh" >&2
  diff -u "${OUT}" "${STAMP}/rcosc_core.spice" | head -40 >&2 || true
  exit 1
fi

netlist
cp "${STAMP}/rcosc_core.spice" "${OUT}"
echo "netlist.sh: wrote design/rcosc_core.spice ($(grep -c '^[X*]' "${OUT}") element and pin lines)"
