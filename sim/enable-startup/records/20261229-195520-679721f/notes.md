# Coverage and reproduction

The new nominal transient supersedes the short-disable sequence in the
[earlier record](../20261229-195332-cece446/record.md). Two disables fell
while OUT was high and two while it was low. All 29 state-node samples
met their disabled levels at the DC operating point and after each of the
four 20 ns disables. The longest restart was 139.04 ns. Each of the five
segments had full swings, with a minimum pulse width of 0.4861 times its
final period. The table in `record.md` covers the 16 complete duty cycles
in the steady window. These are single-point schematic measurements.

The cold sf supply ramp and the two settled standby measurements carry forward
their reports from the earlier record. Their bench and report SHA-256 values
in `points.json` are identical. At the end of the hot standby run OUT was
at most 17.249 µV in the last 100 µs. Typical and hot standby are complete.

The batch submitter failed before uploading its netlist input because the
configured `batch-runner-submit` AWS profile was unavailable. Both 45-point
requests expand successfully with `klt sim --dry-run`. The remaining startup,
duty, disabled-state and ramp points require simulation. Issue #6 is open.

To repeat either single-point transient, work in `sim/enable-startup/integrated`
with `WORK` set to an absolute results directory. Keep `PDK_ROOT` and the loads
as described in the [bench instructions](../../README.md).

```sh
mkdir -p "$WORK"
point_request() {
  jq --arg deck "$PWD/$1.spice" --arg p "$2-typ-typ" \
     --argjson temp "$3" --argjson v "$4" \
     '.netlist = $deck | .corners.process |= map(select(.name == $p)) |
      .corners.temperature_c = [$temp] | .corners.params.vdd_val = [$v]' \
     "$1.request.json" > "$WORK/$1.request.json"
  klt sim "$WORK/$1.request.json" --backend local -o "$WORK/$1" \
      --report-out "$WORK/$1.report.json"
}
point_request start tt 27 1.2
point_request ramp sf -40 1.32
```
