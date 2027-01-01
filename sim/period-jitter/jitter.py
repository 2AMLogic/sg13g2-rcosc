#!/usr/bin/env python3
"""Decks for the period-jitter study (issue #9). Analysis is in analyze.py.

ngspice applies no device noise in transient analysis, so the jitter is built
from two things ngspice does compute (method and limits in README.md):

* each noisy device's current-noise spectrum, from `.noise` on that device
  alone at the terminal voltages it has at each phase of the oscillation;
* the shift of the output edges when a small charge is injected into each
  circuit node at each phase (a deterministic transient).

    jitter.py baseline WORK     stage 1: steady waveforms, bias-cell check
    jitter.py measure  WORK     stage 2: charge injections
    jitter.py noise    WORK     stage 2b: device noise spectra
    jitter.py validate WORK     stage 3: direct transient-noise comparison
    jitter.py env      WORK     which PDK build the workers have
    jitter.py submit WORK STAGE submit that stage to the batch fleet
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
NETLIST = REPO / "design/netlist/rcosc_enabled.spice"
ROOT = "$PDK_ROOT/ihp-sg13g2/libs.tech/ngspice"

# name: (mos, res, cap, temperature C, supply V)
CORNERS = {
    "tt_27_1p20": ("tt", "typ", "typ", 27, 1.20),
    "ss_125_1p08_wcs": ("ss", "wcs", "wcs", 125, 1.08),
    "ss_m40_1p08_wcs": ("ss", "wcs", "wcs", -40, 1.08),
    "ff_125_1p32_bcs": ("ff", "bcs", "bcs", 125, 1.32),
    "ff_m40_1p32_bcs": ("ff", "bcs", "bcs", -40, 1.32),
    "sf_125_1p08": ("sf", "typ", "typ", 125, 1.08),
    "fs_125_1p08": ("fs", "typ", "typ", 125, 1.08),
}
NOMINAL = "tt_27_1p20"

STEP = 100e-12          # maximum timestep (and print step)
FINE_STEP = 50e-12
N_PHASE = 120
FINE_N_PHASE = 240
T_SAVE = 1.0e-6         # edges and waveforms are taken after this
T_BASE_END = 1.6e-6
OPTIONS = (".option method=gear reltol=1e-4 abstol=1e-12 vntol=1e-7 "
           "chgtol=1e-16 cshunt=1e-17")
CHARGE = {"cap": 1.0e-15}
CHARGE_DEFAULT = 0.1e-15
BLOCK = 4               # periods per injection: lags -1, 0, 1, 2
LAGS = (-1, 0, 1, 2)
R_CHECK_V = 1e-3        # resistor noise check: near equilibrium
# direct transient-noise comparison (nominal corner)
# not 100 ps: a sample instant on the 10 ns EN edge stops ngspice with
# "timestep too small"
NOISE_NT = 100.03e-12
NOISE_PERIODS = 1200
TARGET_SIGMA = 30e-12
TIMEOUT = {"env": 300, "baseline": 600, "measure": 1700, "noise": 600,
           "validate": 3000}
GATE_V, GATE_W = 0.7, 0.02


# --------------------------------------------------------------- netlist

def parse_netlist():
    subckts, name, lines = {}, None, []
    for raw in NETLIST.read_text().splitlines():
        tok = raw.strip().lower().split()
        if not tok:
            continue
        if tok[0] == ".subckt":
            name, ports, lines = tok[1], tok[2:], []
            subckts[name] = (ports, lines)
        elif tok[0] == ".ends":
            name = None
        elif name and tok[0].startswith("x"):
            lines.append(tok)
    return subckts


def flatten(top="rcosc_enabled", prefix="xosc.", ports=None):
    """Primitive devices of `top` with flat node names."""
    subckts = parse_netlist()
    out = []

    def walk(sub, pre, nodemap):
        _, lines = subckts[sub]
        for tok in lines:
            inst = tok[0]
            plain = [t for t in tok[1:] if "=" not in t]
            params = [t for t in tok[1:] if "=" in t]
            model, nodes = plain[-1], plain[:-1]
            flat = [n if n == "0" else nodemap.get(n, pre + n) for n in nodes]
            if model in subckts:
                walk(model, pre + inst + ".",
                     dict(zip(subckts[model][0], flat)))
            else:
                out.append({"name": pre + inst, "model": model,
                            "nodes": flat, "params": " ".join(params)})

    top_ports = subckts[top][0]
    walk(top, prefix, dict(zip(top_ports, ports or
                               ["vdd", "0", "en", "out", "cap"])))
    return out


def noisy_devices(devices=None):
    return [d for d in (devices or flatten()) if d["model"] != "cap_cmim"]


def is_mos(dev):
    return dev["model"].startswith("sg13_lv_")


def current_terminals(dev):
    """The two nodes the device's noise current flows between."""
    n = dev["nodes"]
    return (n[0], n[2]) if is_mos(dev) else (n[0], n[1])


def injection_nodes():
    """Every node a noise current can enter, rails and the driven EN aside."""
    nodes = []
    for dev in noisy_devices():
        for node in current_terminals(dev):
            if node not in ("0", "vdd", "en") and node not in nodes:
                nodes.append(node)
    return sorted(nodes)


def wave_nodes():
    nodes = []
    for dev in noisy_devices():
        for node in dev["nodes"]:
            if node != "0" and node not in nodes:
                nodes.append(node)
    return sorted(set(nodes) | {"out", "cap"})


# ------------------------------------------------------------------ decks

def header(corner, title):
    mos, res, cap, temp, _ = CORNERS[corner]
    return [f"* period jitter (issue #9): {title}, {corner}, schematic",
            f".lib {ROOT}/models/cornerMOSlv.lib mos_{mos}",
            f".lib {ROOT}/models/cornerRES.lib res_{res}",
            f".lib {ROOT}/models/cornerCAP.lib cap_{cap}",
            f".temp {temp}"]


def control_head():
    return [".control",
            f"pre_osdi {ROOT}/osdi/psp103.osdi",
            f"pre_osdi {ROOT}/osdi/psp103_nqs.osdi",
            f"pre_osdi {ROOT}/osdi/r3_cmc.osdi",
            "set num_threads=1", "set measureprec=12", "set numdgt=12"]


def dut(corner):
    vdd = CORNERS[corner][4]
    return [NETLIST.read_text(),
            f"Vdd vdd 0 {vdd}",
            f"Ven en 0 PWL(0 0 10n 0 11n {vdd})",
            "Xosc vdd 0 en out cap rcosc_enabled",
            "Cpar cap 0 17.37f",
            "Cload out 0 20f",
            OPTIONS]


def edge_loop(count):
    return ["let k = 1", f"while k <= {count}",
            "  meas tran tx when v(out)=vth rise=$&k",
            "  let k = k + 1", "end"]


def tran_deck(corner, title, sources, stop, step, edges, save, extra=()):
    vth = CORNERS[corner][4] / 2
    body = [c.replace("vth", f"{vth}") for c in edge_loop(edges)]
    return "\n".join(
        header(corner, title) + dut(corner) + list(sources) + control_head() +
        [f"save {save}",
         f"tran {step:.6g} {stop:.12g} {T_SAVE:.6g} {step:.6g}",
         *extra, *body, ".endc", ".end", ""])


def baseline_deck(corner, step=STEP):
    nodes = " ".join(f"v({n})" for n in wave_nodes())
    return tran_deck(corner, "steady waveform", [], T_BASE_END, step, 7, nodes,
                     extra=["set wr_singlescale", "set wr_vecnames",
                            f"wrdata wave.txt {nodes}"])


def bias_check_deck():
    """The bias cell alone at its enabled DC point: in-circuit .noise, and the
    transfer from a current across each device, to test that isolated-device
    spectra add up to it."""
    corner = NOMINAL
    ports = ["vdd", "0", "en", "eni", "enb", "pbias", "nbias"]
    devs = noisy_devices(flatten("rcosc_bias", "xb.", ports))
    sub = NETLIST.read_text()
    vdd = CORNERS[corner][4]
    lines = header(corner, "bias cell noise check") + [
        sub, f"Vdd vdd 0 {vdd}", f"Ven en 0 dc {vdd} ac 0",
        "Xb vdd 0 en eni enb pbias nbias rcosc_bias"]
    for i, dev in enumerate(devs):
        a, b = current_terminals(dev)
        lines.append(f"I{i} {a} {b} dc 0 ac 0")
    nodes = sorted({n for d in devs for n in d["nodes"] if n != "0"})
    lines += control_head() + ["op"]
    lines += [f"echo OP {n} $&v({n})" if "." not in n else
              f"let q = v({n})\necho OP {n} $&q" for n in nodes]
    lines += ["noise v(nbias) ven dec 1 1 1e9", "setplot previous",
              "print onoise_spectrum", "destroy all"]
    for i, dev in enumerate(devs):
        lines += [f"alter i{i} ac = 1", "ac dec 1 1 1e9", f"echo XFER {i}",
                  "print vm(nbias)", "destroy all", f"alter i{i} ac = 0"]
    return "\n".join(lines + [".endc", ".end", ""])


# --------------------------------------------------- waveform and phases

def read_edges(stdout):
    # the .meas line carries full precision
    return [float(v) for v in
            re.findall(r"^tx\s+=\s+(\S+)", stdout, re.M)]


def read_wave(path):
    lines = path.read_text().split("\n")
    names = [n[2:-1] if n.startswith("v(") else n for n in lines[0].split()]
    cols = list(zip(*[list(map(float, l.split())) for l in lines[1:] if l]))
    return dict(zip(names, cols))


def interp(times, values, t):
    lo, hi = 0, len(times) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if times[mid] <= t:
            lo = mid
        else:
            hi = mid
    f = (t - times[lo]) / (times[hi] - times[lo])
    return values[lo] + f * (values[hi] - values[lo])


def phase_grid(wave, t0, period, count, vdd):
    """`count` quadrature points over one period from the edge at t0: 35 % of
    them spread uniformly, the rest by how fast the fastest node moves."""
    fine = 4000
    ts = [t0 + period * i / fine for i in range(fine + 1)]
    cols = [[interp(wave["time"], wave[n], t) for t in ts]
            for n in wave if n != "time"]
    arc = [0.0]
    for i in range(fine):
        arc.append(arc[-1] + max(abs(c[i + 1] - c[i]) for c in cols) / vdd)
    cum = [0.35 * i / fine + 0.65 * arc[i] / arc[-1] for i in range(fine + 1)]
    xs = [period * i / fine for i in range(fine + 1)]
    edges = [interp(cum, xs, k / count) for k in range(count + 1)]
    edges[0], edges[-1] = 0.0, period
    return [((a + b) / 2, b - a) for a, b in zip(edges, edges[1:])]


def load_baseline(work, corner, label=None):
    unit = stage_dir(work, "baseline", f"base__{label or corner}")
    edges = read_edges(stdout_of(unit))
    wave = read_wave(unit / "wave.txt")
    # edges[0] is the first edge after T_SAVE
    period = (edges[-1] - edges[1]) / (len(edges) - 2)
    return wave, edges, period


def half_width(w):
    return min(max(w / 2, 25e-12), 150e-12)


def injection_deck(corner, node, phases, t0, period, step):
    """Two blocks per phase (+Q, then -Q), BLOCK periods each. The charge
    goes in `phi` after the block's second edge, so the block's periods are
    lags -1, 0, 1, 2."""
    q = CHARGE.get(node, CHARGE_DEFAULT)
    pts = [(0.0, 0.0)]
    block = 0
    for phi, w in phases:
        hw = half_width(w)
        for sign in (1, -1):
            centre = t0 + BLOCK * block * period + phi
            amp = sign * q / hw
            pts += [(centre - hw, 0.0), (centre, amp), (centre + hw, 0.0)]
            block += 1
    pwl = "\n+ ".join(f"{t:.12g} {a:.6g}" for t, a in pts)
    count = BLOCK * block + 1
    stop = t0 + (count + 1) * period
    return tran_deck(corner, f"charge injection at {node}",
                     [f"Iinj 0 {node} PWL(\n+ {pwl})"], stop, step, count,
                     "v(out)")


def injection_units(label, node_index, phases):
    """(unit id, phase slice) of each injection deck for one node of a case,
    in phase order. measure() writes these and analyze.py reads them back."""
    # the fine run is split so one deck stays within the unit timeout
    chunks = 4 if label == "fine" else 1
    size = len(phases) // chunks
    for c in range(chunks):
        yield (f"inj__{label}__{node_index:02d}__{c}",
               phases[c * size:(c + 1) * size])


def noise_keys(corner, wave, t0, phases):
    """Terminal voltages of every noisy device at every phase, rounded to
    2 mV and shared between devices of the same geometry."""
    vdd = CORNERS[corner][4]
    devs = noisy_devices()
    groups, index, table = [], {}, {}
    for dev in devs:
        key = (dev["model"], dev["params"])
        if key not in groups:
            groups.append(key)
    for dev in devs:
        g = groups.index((dev["model"], dev["params"]))
        rows = []
        for phi, _ in phases:
            v = []
            for n in dev["nodes"]:
                if n == "0":
                    v.append(0.0)
                elif n == "vdd":
                    v.append(vdd)
                else:
                    v.append(interp(wave["time"], wave[n], t0 + phi))
            bias = (g,) + tuple(int(round(x / 0.002)) for x in v)
            rows.append(index.setdefault(bias, len(index)))
        table[dev["name"]] = rows
    return groups, list(index), table


def noise_deck(corner, groups, biases):
    lines = header(corner, "isolated-device noise spectra")
    for g, (model, params) in enumerate(groups):
        if model.startswith("sg13_lv_"):
            for t in "dgsb":
                lines.append(f"V{t}{g} {t}{g} 0 dc 0 ac {1 if t == 'd' else 0}")
            lines += [f"Vx{g} d{g} dx{g} 0", f"H{g} h{g} 0 Vx{g} 1",
                      f"X{g} dx{g} g{g} s{g} b{g} {model} {params}"]
        else:
            lines += [f"Vd{g} d{g} 0 dc 0 ac 1", f"Vs{g} s{g} 0 dc 0",
                      f"Vb{g} b{g} 0 dc 0", f"Vx{g} d{g} dx{g} 0",
                      f"H{g} h{g} 0 Vx{g} 1",
                      f"X{g} dx{g} s{g} b{g} {model} {params}"]
    lines += control_head()
    for i, bias in enumerate(biases):
        g, *volts = bias
        terms = "dgsb" if groups[g][0].startswith("sg13_lv_") else "dsb"
        for t, v in zip(terms, volts):
            lines.append(f"alter v{t}{g} = {v * 0.002:.6g}")
        lines += [f"noise v(h{g}) vd{g} dec 1 1 1e9", "setplot previous"]
        lines += [f"let a{j} = onoise_spectrum[{j}]" for j in range(10)]
        lines.append(f"echo N {i} " + " ".join(f"$&a{j}" for j in range(10)))
        lines.append("destroy all")
    # resistors against 4kT/R at a stated bias
    for g, (model, _) in enumerate(groups):
        if not model.startswith("sg13_lv_"):
            lines += [f"alter vd{g} = {R_CHECK_V}", f"alter vs{g} = 0", f"alter vb{g} = 0",
                      "op", f"let i = abs(vx{g}#branch)", f"echo RI {g} $&i",
                      "destroy all", f"noise v(h{g}) vd{g} dec 1 1 1e9",
                      "setplot previous", "let a = onoise_spectrum[6]",
                      f"echo RN {g} $&a", "destroy all"]
    return "\n".join(lines + [".endc", ".end", ""])


def bias_iso_deck(work):
    """Isolated-device spectra at the bias cell's DC point."""
    import analyze
    volts = analyze.bias_check(work)[0]
    ports = ["vdd", "0", "en", "eni", "enb", "pbias", "nbias"]
    devs = noisy_devices(flatten("rcosc_bias", "xb.", ports))
    groups, biases, _ = analyze.bias_points(volts, devs)
    return noise_deck(NOMINAL, groups, biases)


# ----------------------------------------------------------------- stages

def stage_dir(work, stage, unit_id):
    """Where klt puts a unit's files."""
    base = work / stage / "out"
    hits = [p for p in base.rglob(unit_id) if p.is_dir()]
    if not hits:
        raise SystemExit(f"no output for unit {unit_id} under {base}")
    return hits[0]


def stdout_of(unit):
    for name in ("stdout.bin", "stdout.log"):
        if (unit / name).exists():
            return (unit / name).read_text(errors="replace")
    raise SystemExit(f"no stdout in {unit}: {[p.name for p in unit.iterdir()]}")


def write_stage(work, stage, units):
    d = work / stage
    d.mkdir(parents=True, exist_ok=True)
    decks = []
    for unit_id, text, outputs in units:
        (d / f"{unit_id}.spice").write_text(text)
        entry = {"id": unit_id, "deck": f"{unit_id}.spice", "timeout_s": TIMEOUT[stage]}
        if outputs:
            entry["outputs"] = outputs
        decks.append(entry)
    request = {"backend": "batch", "models": {"pdk": "ihp-sg13g2"},
               "decks": decks,
               "options": {"max_workers": 8},
               "batch": {"max_units_per_job": 16, "max_concurrent_jobs": 10,
                         "job_timeout_s": 3600,
                         "capacity_wait_s": 1800}}
    (d / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{stage}: {len(decks)} decks in {d}")


def baseline(work):
    units = [(f"base__{c}", baseline_deck(c), ["wave.txt"]) for c in CORNERS]
    units.append(("base__fine", baseline_deck(NOMINAL, FINE_STEP), ["wave.txt"]))
    units.append(("bias_check", bias_check_deck(), None))
    write_stage(work, "baseline", units)


def measure(work):
    units, meta = [], {}
    runs = [(c, c, STEP, N_PHASE) for c in CORNERS]
    runs.append(("fine", NOMINAL, FINE_STEP, FINE_N_PHASE))
    for label, corner, step, count in runs:
        wave, edges, period = load_baseline(work, corner, label)
        t0 = edges[1]
        phases = phase_grid(wave, t0, period, count, CORNERS[corner][4])
        groups, biases, table = noise_keys(corner, wave, t0, phases)
        meta[label] = {"corner": corner, "t0": t0, "period": period,
                       "phases": phases, "groups": groups, "table": table,
                       "cap": [interp(wave["time"], wave["cap"], t0 + p)
                               for p, _ in phases],
                       "biases": len(biases), "step": step}
        for n, node in enumerate(injection_nodes()):
            for unit_id, part in injection_units(label, n, phases):
                units.append((unit_id, injection_deck(
                    corner, node, part, t0, period, step), None))
    units.append(("bias_iso", bias_iso_deck(work), None))
    (work / "meta.json").write_text(json.dumps(meta))
    write_stage(work, "measure", units)


def validate(work):
    """Transient runs with a real random current (trnoise) at one node, sized
    from the sensitivity prediction so they can disagree with it."""
    import analyze
    meta = json.loads((work / "meta.json").read_text())
    m = meta[NOMINAL]
    cases, units = {}, []
    wanted = [("floor", "cap", 0.0, False), ("cap_x1", "cap", 1.0, False),
              ("cap_x2", "cap", 2.0, False), ("cmp_x1", "xosc.xch.oa", 1.0, False),
              ("ladder_x1", "xosc.vh", 1.0, False),
              ("gated_x1", "cap", 1.0, True)]
    for name, node, scale, gated in wanted:
        unit_sigma = analyze.injected_sigma(work, m, node, 1.0, gated)
        rms = scale * TARGET_SIGMA / unit_sigma
        if gated:
            sources = [
                f"Vnz nz 0 dc 0 trnoise({rms:.6g} {NOISE_NT:.6g} 0 0)",
                "Rnz nz 0 1k",
                f"Binj 0 {node} I = v(nz)*0.5*(1+tanh((v(cap)-{GATE_V})/{GATE_W}))"]
        else:
            sources = [f"Iinj 0 {node} dc 0 trnoise({rms:.6g} {NOISE_NT:.6g} 0 0)"]
        count = NOISE_PERIODS + 1
        stop = T_SAVE + (count + 2) * m["period"]
        units.append((f"val__{name}",
                      tran_deck(NOMINAL, f"transient noise at {node}", sources,
                                stop, STEP, count, "v(out)"), None))
        cases[name] = {"node": node, "rms_a": rms, "gated": gated,
                       "scale": scale}
    (work / "validate.json").write_text(json.dumps(cases))
    write_stage(work, "validate", units)


def noise(work):
    """The isolated-device spectra decks, from the same meta.json."""
    meta = json.loads((work / "meta.json").read_text())
    units = []
    for label, m in meta.items():
        wave = load_baseline(work, m["corner"], label)[0]
        groups, biases, table = noise_keys(m["corner"], wave, m["t0"],
                                           m["phases"])
        assert table == m["table"]
        units.append((f"noise__{label}",
                      noise_deck(m["corner"], groups, biases), None))
    write_stage(work, "noise", units)


def pdk_probe(work):
    """What PDK a fleet worker actually has: deck-list reports do not say."""
    files = " ".join(f"{ROOT}/{f}" for f in (
        "models/cornerMOSlv.lib", "models/cornerRES.lib",
        "models/cornerCAP.lib", "models/sg13g2_moslv_mod.lib",
        "models/sg13g2_moslv_parm.lib", "models/resistors_mod.lib",
        "osdi/psp103.osdi", "osdi/psp103_nqs.osdi", "osdi/r3_cmc.osdi"))
    deck = "\n".join([
        "* PDK identification (issue #9)", "v1 a 0 1", "r1 a 0 1", ".control",
        "shell cat $PDK_ROOT/ihp-sg13g2/.fetched-version",
        f"shell sha256sum {files}", "op", ".endc", ".end", ""])
    write_stage(work, "env", [("pdk_probe", deck, None)])


def submit(work, stage):
    d = work / stage
    return subprocess.call(
        ["klt", "sim", str(d / "request.json"), "--wait-for-capacity", "600",
         "-o", str(d / "out"), "--report-out", str(d / "report.json")])


def main(argv):
    cmd, work = argv[0], Path(argv[1]).resolve()
    if cmd == "submit":
        return submit(work, argv[2])
    {"baseline": baseline, "measure": measure, "noise": noise,
     "validate": validate, "env": pdk_probe}[cmd](work)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
