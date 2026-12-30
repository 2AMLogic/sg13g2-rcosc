#!/usr/bin/env python3
"""Grade integrated klt reports. Missing coverage is recorded and exits nonzero."""
import datetime
import itertools
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import make_benches as bench
import analyze as grade

HERE = bench.HERE
DUT = (HERE / bench.NETLIST).resolve()
GRID = set(itertools.product(*bench.GRID))
EXPECTED = {"start": GRID, "ramp": GRID, "standby_hot": {("ff", 125, 1.32)},
            "standby_typ": {("tt", 27, 1.2)}}
PDK_PIN = json.loads((HERE.parents[1] / "toolchain.json").read_text())["pdk_version"]
SPICE_SCALE = {"": 1, "t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3,
               "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15}
OPTION = re.compile(r"(method|gmin|abstol|vntol|chgtol|cshunt|reltol|trtol|itl4)=([a-z0-9.+-]+)")
NUMBER = re.compile(r"([+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:e[+-]?[0-9]+)?)(meg|[tgkmunpf]?)")


# The text libraries from the pinned PDK. OSDI binaries depend on the compiler
# build, so record their observed digests for each job.
MODEL_LIB = "cornerMOSlv.lib"
SECTION_LIBS = {
    "cornerRES.lib": "2c18502104146804444a567abfe7d00520752bf75426809f9d79f40198fe9c1e",
    "cornerCAP.lib": "4fc4a0f17ca2aef66ca38c2d2e7cead3307b69508d304ed073129565ec1c3e56",
}
MODEL_LIB_SHA = "03d505847c880d233b341be115a1e5460edf4d8e9b3e8a7df791a52fa4455d67"
OSDI_NAMES = frozenset(bench.rq.OSDI_NAMES)
SHA256 = re.compile(r"[0-9a-fA-F]{64}")
# Every card and control command of a klt corner deck for these benches.
DECK_WORDS = {"", ".lib", ".include", ".temp", ".option", ".options", ".meas", ".measure",
              ".tran", ".nodeset", ".ic", ".control", ".endc", ".end", "pre_osdi",
              "alterparam", "reset", "alter", "set", "save", "option", "options", "tran",
              "write", "quit"}


def file_name(path):
    return path.strip("'\"").rsplit("/", 1)[-1]


def bench_file(name):
    return "standby.spice" if name.startswith("standby") else f"{name}.spice"


def check_model_inputs(label, env, backend):
    """Verify the pinned libraries and return the executed OSDI build digests.

    A fleet report is judged by what each worker loaded; a shard that never
    launched (None) ran nothing."""
    if backend == "batch":
        remote = env.get("remote") or {}
        used = [(job.get("job_id"), job.get("runner_models_lib_sha256"),
                 job.get("runner_corner_section_libs"), job.get("runner_osdi_preload"))
                for job in remote.get("fleet", [remote]) if job is not None]
    else:
        used = [("local", env.get("models_lib_sha256"), env.get("corner_section_libs"),
                 env.get("osdi_preload"))]
    builds = []
    for job, lib, sections, osdi in used:
        if lib != MODEL_LIB_SHA:
            raise ValueError(f"{label} ({job}): MOS model library digest {lib} is not the "
                             f"pinned {MODEL_LIB}")
        found = sorted((e["name"], e["sha256"]) for e in sections or [])
        if found != sorted(SECTION_LIBS.items()):
            raise ValueError(f"{label} ({job}): R/C model library digests {found} are not the pinned set")

        entries = osdi or []
        digests = {e.get("name"): e.get("sha256") for e in entries}
        if (len(entries) != len(OSDI_NAMES) or digests.keys() != OSDI_NAMES
                or any(not isinstance(digest, str) or not SHA256.fullmatch(digest)
                       for digest in digests.values())):
            raise ValueError(f"{label} ({job}): expected one OSDI digest for each of "
                             f"{', '.join(sorted(OSDI_NAMES))}")
        builds.append({"job_id": job, "sha256": digests})
    return builds


def cards_of(text):
    """(cards by first word, control setup lines, circuit cards) of a SPICE file."""
    cards, setup, elements = defaultdict(list), [], []
    in_control = False
    # ngspice joins a '+' continuation to the preceding card.
    for line in re.sub(r"\n[ \t]*\+", " ", text).splitlines()[1:]:  # first line: title
        line = " ".join(line.lower().split())
        card, _, args = line.partition(" ")
        if card in (".control", ".endc"):
            in_control = card == ".control"
        elif not in_control and card[:1].isalpha():
            elements.append(card)
        cards[card].append(args)
        if card == "tran":
            setup.append(card)
        elif card in ("alterparam", "reset", "alter"):
            setup.append(line)
    return cards, setup, elements


def solver_options(path, cards):
    """Every (name, value) a file assigns, so a conflicting duplicate cannot hide."""
    options = set()
    # '.option' / '.options' cards, and 'option' inside a control block.
    for args in cards[".option"] + cards[".options"] + cards["option"] + cards["options"]:
        for assignment in re.sub(r"\s*=\s*", "=", args).split():
            match = OPTION.fullmatch(assignment)
            if not match:
                raise ValueError(f"{path}: unexpected record 0006 solver option {assignment}")
            name, value = match.groups()
            number = NUMBER.fullmatch(value)
            if number:
                value = float(number[1]) * SPICE_SCALE[number[2]]
            options.add((name, value))
    return options


def check_standby_settings(path, cards):
    if cards["tran"] != [bench.rq.STANDBY_ANALYSIS]:
        raise ValueError(f"{path}: tran lines differ from the record 0006 standby run")
    windows = [m["spice"].removeprefix(".meas ") for m in bench.rq.standby_windows()]
    if sorted(cards[".meas"] + cards[".measure"]) != sorted(windows):
        raise ValueError(f"{path}: measurements differ from the record 0006 standby windows")

    # klt emits one assignment per JSON option, in request order.
    if solver_options(path, cards) != {("gmin", 1e-15), ("abstol", 1e-15)}:
        raise ValueError(f"{path}: solver options differ from the record 0006 standby run")


def check_ngspice_init(path, name, recorded):
    """klt writes options.ngspice_init to a .spiceinit beside the deck, where a
    'set' can change the solver without any card appearing in the deck.

    The file is the per-run evidence, so a point without it is not credited.
    'recorded' is the report's environment.ngspice_init.lines; it is null on a
    fleet report whose lines were set by the runner."""
    init = path.with_name(".spiceinit")
    if not init.is_file():
        raise ValueError(f"{path}: no .spiceinit beside the deck, so the ngspice_init "
                         "settings of this run cannot be established")
    request = json.loads((HERE / f"{name}.request.json").read_text())
    allowed = {"set num_threads=1", *request["options"].get("ngspice_init", [])}
    lines = [*init.read_text().splitlines(), *(recorded or [])]
    extra = {" ".join(line.split()) for line in lines} - allowed - {""}
    if extra:
        raise ValueError(f"{path}: ngspice_init lines {sorted(extra)} are not in the "
                         f"committed {name} request")


def check_corner_deck(path, name, corner):
    """Check request-supplied settings outside the hashed bench and DUT."""
    mos, temp, vdd = grade.point_key(corner)

    cards, setup, elements = cards_of(path.read_text())
    if elements:
        # The hashed bench contains the entire circuit, including VDD and EN.
        # klt can append a request's stimulus as another source.
        raise ValueError(f"{path}: unexpected circuit element {elements[0]} outside the {name} bench")

    unknown = sorted(word for word in set(cards) - DECK_WORDS if not word.startswith("*"))
    if unknown or any(not args.startswith("filetype=") for args in cards["set"]):
        raise ValueError(f"{path}: unexpected deck card {unknown or 'set'}")

    libs = [args.split() for args in cards[".lib"]]
    sections = [lib[-1] for lib in libs]
    if sections != [f"mos_{mos}", "res_typ", "cap_typ"] or cards[".temp"] != [str(temp)]:
        raise ValueError(f"{path}: library sections or temperature differ from the reported corner")
    # Paths may be relocated; contents are pinned by check_model_inputs().
    if ([file_name(lib[0]) for lib in libs]
            != [name_.lower() for name_ in (MODEL_LIB, *SECTION_LIBS)]):
        raise ValueError(f"{path}: model library files differ from the committed experiment")
    # The only include is the bench (netlist.cir where the fleet stages it); its
    # contents are pinned by the netlist closure. A request's param_file is a second.
    includes = [file_name(args) for args in cards[".include"]]
    if includes not in ([bench_file(name)], ["netlist.cir"]):
        raise ValueError(f"{path}: includes {includes} differ from the {name} bench alone")
    if any(file_name(args) not in OSDI_NAMES for args in cards["pre_osdi"]):
        raise ValueError(f"{path}: unexpected OSDI model preload")

    # The bench defines the sources from vdd_val. After reset, a klt supply_v
    # axis can issue an independent 'alter' that takes precedence. Only a
    # redundant setting of the DC rail leaves this experiment equivalent.
    supplies = {key.lower(): value for key, value in corner.get("supply_v", {}).items()}
    if supplies and (supplies != {"vdd": vdd} or name == "ramp"):
        raise ValueError(f"{path}: supply override {supplies} is incompatible with {name} at {vdd} V")
    expected_setup = [f"alterparam vdd_val={vdd}", "reset"]
    if supplies:
        expected_setup.append(f"alter vdd={vdd}")
    if setup != [*expected_setup, "tran"]:
        raise ValueError(f"{path}: supply setup {setup} differs from the record 0006 {name} bench")

    if name.startswith("standby"):
        check_standby_settings(path, cards)
    elif (cards[".nodeset"] or cards[".ic"]
          or any("uic" in args.split() for args in cards["tran"] + cards[".tran"])
          or corner.get("nodeset") or corner.get("initial_conditions")):
        raise ValueError(f"{path}: record 0006 requires unaided {name} from the DC operating point")
    else:
        # The solver settings live in the hashed bench. A request's
        # ngspice_options, or a convergence retry, adds cards to this deck that
        # override them, so it may only restate what the bench already sets.
        bench_cards = cards_of((HERE / f"{name}.spice").read_text())[0]
        extra = solver_options(path, cards) - solver_options(path, bench_cards)
        if extra:
            raise ValueError(f"{path}: solver options {sorted(extra, key=str)} override "
                             f"the record 0006 {name} bench")


def check_pdk(backend, env, pdk):
    """(executed PDK, whether it is confirmed to be the pin, batch worker entries)."""
    if backend != "batch":
        version = str(pdk.get("version") or "unverified").split(":")[-1]
        return {**pdk, "version": version}, version == PDK_PIN, []
    remote = env.get("remote") or {}
    jobs = remote.get("fleet", [remote])
    workers, launched, versions = [], [], set()
    for job in jobs:  # None: a shard that never launched, so it ran no corner
        worker = ((job or {}).get("worker_environment") or {}).get("pdk") or {}
        version = (worker.get("install") or {}).get("version") or worker.get("stamp_text")
        if worker.get("stamp_scope") != "executed" or not version:
            version = "unverified"
        version = version.split(":")[-1]
        workers.append(worker)
        versions.add(version)
        if job is not None:
            launched.append(version)
    info = {"source": "batch workers", "version": ", ".join(sorted(versions))}
    return info, bool(launched) and set(launched) == {PDK_PIN}, workers


def grade_wave(name, path, vdd):
    w = grade.Wave(path)
    end = bench.END_START if name == "start" else bench.rq.T_END_RAMP
    if w.t[0] != 0 or not math.isclose(w.t[-1], end, rel_tol=1e-9):
        raise ValueError(f"{path}: waveform does not cover the complete transient")
    if any(not (0 < b - a <= 0.10001e-9) for a, b in zip(w.t, w.t[1:])):
        raise ValueError(f"{path}: missing samples or step exceeds 0.1 ns")
    if not math.isclose(w.v("vdd")[-1], vdd, abs_tol=1e-6):
        raise ValueError(f"{path}: final supply differs from the reported corner")
    if name == "ramp":
        row = grade.grade_ramp(w, vdd, bias_prefix="xosc.")
        return row, row["oscillates"]
    row = grade.grade_start(w, vdd, state=bench.STATE, bias_prefix="xosc.",
                            end_time=end, disables=bench.SHORT)
    times = [0.0] + [t + bench.rq.T_LOW for t in bench.SHORT]
    row["disabled_samples_v"] = {
        node: [w.at(node, t) for t in times] for group in bench.STATE.values() for node in group
    }
    passed = (all(s["pass"] and s["pulse_pass"] for s in [row["long"], *row["short"]])
              and not row["state_long"] and not any(row["state_short"])
              and row["duty"]["cycles"] > 0)
    return row, passed


def collect(work):
    rows, runs, problems = [], {}, []
    for name, expected in EXPECTED.items():
        seen = set()
        path = work / f"{name}.report.json"
        if not path.exists():
            problems.append(f"{name}: missing report")
            continue
        report = json.loads(path.read_text())
        env, prov = report["environment"], report["provenance"]
        deck = HERE / bench_file(name)
        hashes = {f["sha256"] for f in env["netlist_closure"]}
        if hashes != {grade.sha(DUT), grade.sha(deck)}:
            raise ValueError(f"{path}: netlist or bench hash differs from this checkout")
        runs[name] = {"backend": env["backend"]["resolved"], "engine": env["engine"],
                      "engine_version": env["engine_version"], "pdk": prov["pdk"],
                      "klt": prov["klt_version"], "jobs": grade.job_ids(env),
                      "deck_sha256": grade.sha(deck), "report_sha256": grade.sha(path)}
        runs[name]["osdi_builds"] = check_model_inputs(path, env, runs[name]["backend"])
        info, pinned, workers = check_pdk(runs[name]["backend"], env, prov.get("pdk") or {})
        runs[name]["pdk"] = info
        if runs[name]["backend"] == "batch":
            runs[name]["worker_pdks"] = workers
        if not pinned:
            problems.append(f"{name}: executed PDK {info['version']} is not the pinned "
                            f"{PDK_PIN}; no point of this run is credited")
        elif "unverified" in info["version"]:
            problems.append(f"{name}: a never-launched shard reports no PDK")
        for corner in report["corners"]:
            key = grade.point_key(corner)
            if key not in expected or key in seen:
                raise ValueError(f"{path}: unexpected or duplicate point {key}")
            seen.add(key)
            label = f"{name} {key}"
            if corner["status"] != "pass" or corner.get("engine_exit_code") != 0:
                problems.append(f"{label}: simulator {corner['status']}")
                continue
            artifacts = corner["artifacts"]
            circuit = Path(artifacts["deck"])
            check_ngspice_init(circuit, name, (env.get("ngspice_init") or {}).get("lines"))
            check_corner_deck(circuit, name, corner)
            if name.startswith("standby"):
                row = grade.standby({"corners": [corner]})
                out_low = max(row["vout_max_windows_v"][-3:]) <= grade.STATE_TOL * key[2]
                passed = row["settled"] and out_low
            else:
                # Record 0006 keeps every output sample. A thinned waveform can
                # hide a partial swing while still meeting the step limit.
                stride = corner.get("waveform_decimate") or 1
                if stride != 1:
                    raise ValueError(f"{path}: {label} waveform is decimated by {stride}; "
                                     "record 0006 requires every output sample")
                row, passed = grade_wave(name, Path(artifacts["waveform"]), key[2])
            if name == "start" and key == ("tt", 27, 1.2):
                passed &= 15.2 <= row["long"].get("f_final_mhz", 0) <= 16.8
            passed &= pinned
            rows.append({"run": name, "mos": key[0], "temp_c": key[1], "vdd": key[2],
                         "corner_deck_sha256": grade.sha(circuit), "pass": passed, **row})
            if not passed:
                problems.append(f"{label}: measurement rule failed")
        if expected - seen:
            problems.append(f"{name}: {len(expected - seen)} of {len(expected)} corners missing")
    return rows, runs, problems


def render(rows, runs, problems):
    lines = ["# Integrated oscillator measurements", "",
             "Schematic stage, 17.37 fF on the timing pin, 20 fF on the output, "
             "typical resistors and capacitors, no trim bank. Record 0006 defines the "
             "tests. The 16 MHz nominal sizing centre is a design target.", "",
             f"Integrated netlist SHA-256 `{grade.sha(DUT)}`.", "",
             "| Run | Graded / requested | Passing | Backend | ngspice | PDK |",
             "|---|---:|---:|---|---|---|"]
    for name, expected in EXPECTED.items():
        group = [row for row in rows if row["run"] == name]
        info = runs.get(name, {})
        lines.append(f"| {name} | {len(group)} / {len(expected)} | "
                     f"{sum(row['pass'] for row in group)} | {info.get('backend', '—')} | "
                     f"{info.get('engine_version', '—')} | {info.get('pdk', {}).get('version', '—')} |")
    if problems:
        lines += ["", "## Outstanding verification", ""] + [f"- {p}" for p in problems]
    lines += ["", "## Startup and steady duty", "",
              "| MOS | °C | VDD | MHz | Long startup (ns) | Worst short (ns) | "
              "Min pulse / period | Partial swings | Min duty (%) | Max duty (%) |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        if row["run"] != "start":
            continue
        segs = [row["long"], *row["short"]]
        worst = (f"{max(s['startup_ns'] for s in row['short']):.2f}"
                 if all(s["starts"] for s in row["short"]) else "non-start")
        duty = row["duty"]
        duty_span = (f"{duty['min_pct']:.3f} | {duty['max_pct']:.3f}"
                     if duty["cycles"] else "— | —")
        lines.append(f"| {row['mos']} | {row['temp_c']} | {row['vdd']} | "
                     f"{segs[0].get('f_final_mhz', math.nan):.4f} | "
                     f"{segs[0].get('startup_ns', math.nan):.2f} | {worst} | "
                     f"{min(s.get('min_pulse_frac', 0) for s in segs):.4f} | "
                     f"{sum(s.get('partial_swings', 0) for s in segs)} | "
                     f"{duty_span} |")
    lines += ["", "## Ramp", "",
              "| MOS | °C | VDD | Final pbias (V) | Final nbias (V) | MHz | Good cycles |",
              "|---|---:|---:|---:|---:|---:|---|"]
    for row in rows:
        if row["run"] == "ramp":
            lines.append(f"| {row['mos']} | {row['temp_c']} | {row['vdd']} | "
                         f"{row['pbias_end_v']:.4f} | {row['nbias_end_v']:.4f} | "
                         f"{row.get('f_mhz', math.nan):.4f} | {row['oscillates']} |")
    lines += ["", "## Standby", "",
              "| MOS | °C | VDD | Last-window current (nA) | Maximum OUT (µV) | Settled |",
              "|---|---:|---:|---:|---:|---|"]
    for row in rows:
        if row["run"].startswith("standby"):
            lines.append(f"| {row['mos']} | {row['temp_c']} | {row['vdd']} | "
                         f"{1e9 * row['idd_a']:.3f} | {1e6 * row['vout_max_windows_v'][-1]:.5g} | "
                         f"{row['settled']} |")
    lines += ["", "`points.json` holds each segment, every steady-window duty, disabled-node "
              "samples (OP, then four short disables), the ramp results, all nine standby windows "
              "and run provenance."]
    return "\n".join(lines) + "\n"


def main(work):
    rows, runs, problems = collect(work)
    commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, text=True).strip()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = HERE.parent / "records" / f"{stamp}-{commit}"
    out.mkdir(exist_ok=False)
    payload = {"stage": "schematic", "netlist_sha256": grade.sha(DUT), "parasitic_ff": 17.37,
               "load_ff": 20, "res": "res_typ", "cap": "cap_typ", "trim": "none",
               "disabled_levels": bench.STATE, "runs": runs, "points": rows, "problems": problems}
    (out / "points.json").write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
    (out / "record.md").write_text(render(rows, runs, problems))
    print(out)
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
