"""Gather this record's tables and provenance from the campaign directory.

    python3 records/20261230-091500-5405ba6/collect.py _build/ce744b2    # from sim/trim-bank
"""

import hashlib
import json
import re
import sys
from collections import Counter
from functools import partial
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
    provenance = {}

    def capture(name, report, request_raw, report_raw):
        """Record the same bytes that the grader validated."""
        env = report["environment"]
        remote = env.get("remote") or {}
        jobs = remote.get("fleet") or ([remote] if remote.get("job_id") else [])
        provenance[name] = {
            "units": len(report["corners"]),
            "status": Counter(corner["status"] for corner in report["corners"]),
            "request_sha256": hashlib.sha256(request_raw).hexdigest(),
            "report_sha256": hashlib.sha256(report_raw).hexdigest(),
            **{key: env.get(key) for key in ("netlist_sha256", "netlist_closure", "models_lib_sha256",
                                            "corner_section_libs", "engine_version")},
            "jobs": [job_provenance(job) for job in jobs],
        }

    read_report = partial(a.requested_report, capture=capture)
    main = a.grade_sweep(a.load_sweep(work, "sweep", read_report))
    refined = a.grade_sweep(a.load_sweep(work, "sweep_refined", read_report))
    measured, cal, unresolved = a.read_calibration(work, read_report, require_topup=True)
    if unresolved:
        raise SystemExit(f"no measured calibration bracket for {unresolved}")
    codes = a.boundary_codes(cal)
    final = a.grade_held_runs(cal, codes, hold, read_report)

    outputs = {"cal_predictions.json": (inputs / "cal_predictions.json").read_bytes(),
               "mc_codes.json": (json.dumps(codes) + "\n").encode()}
    documents = {"provenance.json": provenance, "calibration.json": cal,
                 "sweep_tables.json": a.tables(main, refined),
                 "sweep_grades.json": {"main": a.summarise(main, refined)},
                 "cal_measured_mhz.json": {corner: {n: fs[n] / 1e6 for n in sorted(fs)}
                                           for corner, fs in measured.items()},
                 "final_grades.json": final}
    outputs.update({name: (json.dumps(data, indent=1, allow_nan=False) + "\n").encode()
                    for name, data in documents.items()})
    for name, raw in outputs.items():
        (record / name).write_bytes(raw)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), RECORD)
