"""Gather this record's tables and provenance from the campaign directory.

    python3 records/20261230-091500-5405ba6/collect.py _build/ce744b2    # from sim/trim-bank
"""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

RECORD = Path(__file__).resolve().parent
sys.path.insert(0, str(RECORD.parents[1]))
import analyze as a


def job_provenance(job):
    worker = job.get("worker_environment") or {}
    pdk = worker.get("pdk") or None
    if pdk and "stamp_scope" not in pdk and isinstance(pdk.get("models_staged"), bool):
        # Older captures of these corner requests only record whether models were staged.
        pdk = {**pdk, "stamp_scope": "image" if pdk["models_staged"] else "executed"}
    stamp = pdk.get("stamp_sha256") if pdk else None
    executed = (isinstance(stamp, str) and worker.get("capture") in (None, "ok")
                and pdk.get("stamp_scope") == "executed" and pdk.get("models_staged") is not True
                and re.fullmatch(r"[0-9a-fA-F]{64}", stamp))
    return {
        **{key: job.get(key) for key in ("job_id", "instance_type", "elapsed_seconds", "state",
                                       "runner_klt_version", "client_klt_version", "runner_compatibility")},
        "worker_pdk": pdk,
        "worker_pdk_status": "executed_stamp" if executed else "unverified",
        "worker_capture": worker.get("capture"),
        "worker_capture_diagnostics": worker.get("diagnostics"),
    }


def collect(work: Path, record: Path) -> None:
    inputs, hold = work / "calm", work / "hold"
    final = a.final_grades(inputs, hold)
    mc_codes = a.load_mc_codes(inputs)
    reports = {name: a.report_path(work, name) for name in ("sweep", "sweep_refined", "cal", "cal_topup")}
    hold_names = [f"supply_{tag}_{vdd:.2f}v" for tag in a.SWITCH_MODES for vdd in a.HOLD_VDDS]
    hold_names += [f"mc_{tag}_{code}" for tag in a.MC_TAGS for code in mc_codes]
    reports.update({name: a.report_path(hold, name) for name in sorted(hold_names)})

    provenance, measured = {}, {}
    for name, path in reports.items():
        raw = path.read_bytes()
        report = json.loads(raw)
        env = report["environment"]
        remote = env.get("remote") or {}
        jobs = remote.get("fleet") or ([remote] if remote.get("job_id") else [])
        provenance[name] = {
            "units": len(report["corners"]),
            "status": Counter(corner["status"] for corner in report["corners"]),
            "request_sha256": a.sha(a.HERE / f"{name}.request.json"),
            "report_sha256": hashlib.sha256(raw).hexdigest(),
            **{key: env.get(key) for key in ("netlist_closure", "models_lib_sha256", "corner_section_libs",
                                            "engine_version")},
            "jobs": [job_provenance(job) for job in jobs],
        }
        if name in ("cal", "cal_topup"):
            for row in a.rows(report):
                measured.setdefault(a.corner_name(row["corner"]), {})[row["code"]] = a.freq(row) / 1e6

    tables = (work / "sweep_tables.json", work / "sweep_grades.json", inputs / "cal_predictions.json",
              inputs / "calibration.json", inputs / "mc_codes.json")
    outputs = {path.name: path.read_bytes() for path in tables}
    documents = {"provenance.json": provenance,
                 "cal_measured_mhz.json": {corner: dict(sorted(values.items())) for corner, values in measured.items()},
                 "final_grades.json": final}
    outputs.update({name: (json.dumps(data, indent=1, allow_nan=False) + "\n").encode()
                    for name, data in documents.items()})
    for name, raw in outputs.items():
        (record / name).write_bytes(raw)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), RECORD)
