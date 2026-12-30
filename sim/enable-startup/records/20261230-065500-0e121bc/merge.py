"""usage: merge.py BENCH_DIR ROOT. Merge per-job klt reports into one per grid."""
import hashlib, json, sys
from pathlib import Path
here, root = Path(sys.argv[1]), Path(sys.argv[2])
sha = lambda b: hashlib.sha256(b).hexdigest()
for name in ("start", "ramp"):
    deck = (here / f"{name}.spice").read_text()
    staged = deck.replace("../../../design/netlist/rcosc_enabled.spice", '"rcosc_enabled.spice"')
    merged, fleet = None, []
    for job in (root / f"{name}.jobs").read_text().split():
        report = json.loads((root / job / "rep.json").read_text())
        # The fleet stages the bench with only its include path rewritten.
        assert (root / job / "netlist.cir").read_text() == staged, job
        env = report["environment"]
        hashes = {f["sha256"] for f in env["netlist_closure"]}
        dut = sha((here / "../../../design/netlist/rcosc_enabled.spice").read_bytes())
        assert hashes == {sha(staged.encode()), dut}, (job, hashes)
        fleet.append(env["remote"])
        if merged is None:
            merged = report
            env["netlist_closure"] = [{"sha256": sha(deck.encode())}, {"sha256": dut}]
        else:
            assert env["engine_version"] == merged["environment"]["engine_version"]
            merged["corners"] += report["corners"]
    merged["environment"]["remote"] = {"fleet": fleet}
    (root / "work" / f"{name}.report.json").write_text(json.dumps(merged))
    print(name, len(merged["corners"]), sorted(fleet[0]), fleet[0].get("job_id"))
