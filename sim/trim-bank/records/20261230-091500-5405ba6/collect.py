"""Gather this record's tables and provenance from the campaign directory.

    python3 records/20261230-091500-5405ba6/collect.py _build/ce744b2    # from sim/trim-bank
"""
import hashlib, json, shutil, sys
from pathlib import Path
sys.path.insert(0, ".")
import analyze as a

W, R = Path(sys.argv[1]), Path(__file__).resolve().parent
reports = {"sweep": W / "sweep/report.json", "sweep_refined": W / "sweep_refined/report.json",
           "cal": W / "cal.report.json", "cal_topup": W / "cal_topup.report.json"}
reports.update({p.parent.name: p for p in sorted((W / "hold").glob("*/report.json"))})
prov = {}
for name, path in reports.items():
    rep = json.loads(path.read_text())
    env = rep["environment"]
    remote = env.get("remote", {})
    jobs = [{k: f.get(k) for k in ("job_id", "instance_type", "elapsed_seconds", "state",
             "runner_klt_version", "client_klt_version", "runner_compatibility", "worker_pdk")}
            for f in remote.get("fleet", [])]
    status = {}
    for c in rep["corners"]:
        status[c["status"]] = status.get(c["status"], 0) + 1
    req = Path(f"{name}.request.json")
    prov[name] = {"units": len(rep["corners"]), "status": status,
                  "request_sha256": hashlib.sha256(req.read_bytes()).hexdigest(),
                  "report_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "netlist_closure": env.get("netlist_closure"),
                  "models_lib_sha256": env.get("models_lib_sha256"),
                  "corner_section_libs": env.get("corner_section_libs"),
                  "engine_version": env.get("engine_version"), "jobs": jobs}
(R / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n")
for src, dst in ((W / "sweep_tables.json", "sweep_tables.json"),
                 (W / "calm/cal_predictions.json", "cal_predictions.json"),
                 (W / "calm/calibration.json", "calibration.json"),
                 (W / "calm/final_grades.json", "final_grades.json"),
                 (W / "sweep_grades.json", "sweep_grades.json")):
    shutil.copy(src, R / dst)
# every calibration measurement, so the search can be replayed
meas = {}
for name in ("cal", "cal_topup"):
    for r in a.rows(json.loads(reports[name].read_text())):
        meas.setdefault(a.corner_name(r["corner"]), {})[r["code"]] = a.freq(r) / 1e6
(R / "cal_measured_mhz.json").write_text(json.dumps(
    {c: dict(sorted(v.items())) for c, v in meas.items()}, indent=1) + "\n")

# pairing: within a sample the replica probes must agree across the four codes
keys = ("i_rp", "v_c1", "v_c2", "i_sw")
for tag in ("mismatch", "control"):
    by = {}
    for code in json.loads((W / "calm/mc_codes.json").read_text()):
        for r in a.rows(a.load(W / "hold", f"mc_{tag}_{code}")):
            by.setdefault(r["mc"], []).append([r["m"][k] for k in keys])
    within = max((max(x) - min(x)) / max(abs(y) for y in x)
                 for v in by.values() for x in zip(*v) if any(x))
    means = [[sum(row[i] for row in v) / len(v) for v in by.values()] for i in range(len(keys))]
    between = [(max(x) - min(x)) / abs(sum(x) / len(x)) for x in means if any(x)]
    print(f"{tag}: {len(by)} samples, {sorted({len(v) for v in by.values()})} codes each; largest "
          f"within-sample probe spread {within:.2g}, between-sample ranges "
          + ", ".join(f"{b:.2g}" for b in between))
