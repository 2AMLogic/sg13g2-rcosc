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
    provenance = {}

    def read_report(directory: Path, name: str) -> dict:
        """Grade the same bytes that supply the job list and report digest."""
        raw = a.report_path(directory, name).read_bytes()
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
        return report

    main = a.grade_sweep(a.load_sweep(work, "sweep", read_report))
    refined = a.grade_sweep(a.load_sweep(work, "sweep_refined", read_report))
    measured = {}
    for name in ("cal", "cal_topup"):
        for row in a.rows(read_report(work, name)):
            measured.setdefault(a.corner_name(row["corner"]), {})[row["code"]] = a.freq(row) / 1e6
    final = a.final_grades(inputs, hold, read_report)

    outputs = {name: (inputs / name).read_bytes()
               for name in ("cal_predictions.json", "calibration.json", "mc_codes.json")}
    documents = {"provenance.json": provenance,
                 "sweep_tables.json": a.tables(main, refined),
                 "sweep_grades.json": {"main": a.summarise(main, refined)},
                 "cal_measured_mhz.json": {corner: dict(sorted(values.items())) for corner, values in measured.items()},
                 "final_grades.json": final}
    outputs.update({name: (json.dumps(data, indent=1, allow_nan=False) + "\n").encode()
                    for name, data in documents.items()})
    for name, raw in outputs.items():
        (record / name).write_bytes(raw)


if __name__ == "__main__":
    collect(Path(sys.argv[1]), RECORD)
