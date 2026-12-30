#!/usr/bin/env python3
"""Turn the runs of jitter.py into period jitter, grade the checks against
limits.json and write an append-only record.

    analyze.py WORK            write records/<stamp>-<sha>/

With S_i(phase) the one-sided current-noise spectrum of device i and
h_i(j, phase) the change of period j per unit charge injected at `phase`
into device i's current path (j = -1..2, relative to the block's edge):

    white:    var += sum_j integral h_i^2 W_i / 2 dphase
    flicker:  S_i = K_i(phase)/f^a, i(t) = sign(V_i) sqrt(K_i) n(t), n
              stationary with spectrum 1/f^a, so
              var += integral_fmin f^-a |H_i(f)|^2 df,
              H_i(f) = sum_j integral h_i m_i exp(-2 pi i f (phase - j T))
"""

from __future__ import annotations

import cmath
import datetime as dt
import gzip
import hashlib
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

import jitter as J

HERE = Path(__file__).resolve().parent
KB = 1.380649e-23
FMIN = 1.0              # observation of about one second
FMIN_ALT = 1e3
F_SPLIT = 1e4           # below this |H(f)| = |H(0)|


# ------------------------------------------------------------ sensitivity

def node_response(work, meta_label, label, node_index, node):
    """h[lag][phase] (s/C) and the measured actual phases for one node."""
    m = meta_label
    phases, period, t0 = m["phases"], m["period"], m["t0"]
    chunks = 4 if label == "fine" else 1
    size = len(phases) // chunks
    q = J.CHARGE.get(node, J.CHARGE_DEFAULT)
    h = [[] for _ in J.LAGS]
    even = [[] for _ in J.LAGS]
    slip = 0.0
    for c in range(chunks):
        unit = J.stage_dir(work, "measure", f"inj__{label}__{node_index:02d}__{c}")
        edges = J.read_edges(J.stdout_of(unit))
        expect = J.BLOCK * size * 2 + 1
        if len(edges) != expect:
            raise SystemExit(f"{unit.name}: {len(edges)} edges, not {expect}")
        for k in range(size):
            periods = []
            for s in (0, 1):
                first = J.BLOCK * (2 * k + s)
                periods.append([edges[first + i + 1] - edges[first + i]
                                for i in range(J.BLOCK)])
                nominal = t0 + J.BLOCK * (2 * k + s) * period
                slip = max(slip, abs(edges[first + 1] - nominal))
            for j in range(J.BLOCK):
                plus, minus = periods[0][j], periods[1][j]
                h[j].append((plus - minus) / (2 * q))
                even[j].append((plus + minus - 2 * period) / (2 * q))
    return h, even, slip


def responses(work, meta, label):
    out, slip, odd2, even2 = {}, 0.0, 0.0, 0.0
    widths = [w for _, w in meta[label]["phases"]]
    for n, node in enumerate(J.injection_nodes()):
        h, even, s = node_response(work, meta[label], label, n, node)
        out[node] = h
        slip = max(slip, s)
        for hj, ej in zip(h, even):
            odd2 += sum(w * x * x for w, x in zip(widths, hj))
            even2 += sum(w * x * x for w, x in zip(widths, ej))
    return out, slip, math.sqrt(even2 / odd2)


def device_h(resp, dev, count):
    """h for a noise current flowing a -> b through the device."""
    a, b = J.current_terminals(dev)
    zero = [[0.0] * count for _ in J.LAGS]
    ha, hb = resp.get(a, zero), resp.get(b, zero)
    return [[y - x for x, y in zip(ha[j], hb[j])] for j in range(len(J.LAGS))]


# ----------------------------------------------------------------- spectra

def fit_spectrum(asd):
    """S(f) = W + K / f^a + C f^2 from the ten points 1 Hz .. 1 GHz. Returns
    W, K, a, the largest relative residual of the fit, and an upper white
    level. The f^2 term (capacitive coupling, visible in devices that are
    nearly off) is left out of the jitter integral. The upper level is the
    largest of the spectrum less flicker from 1 MHz to 1 GHz;
    a second sigma computed with it bounds what the fit leaves out."""
    s = [x * x for x in asd]
    if not any(s):
        return 0.0, 0.0, 1.0, 0.0, 0.0
    w, c = min(s), 0.0
    k, a = 0.0, 1.0
    for _ in range(8):
        low, ten = s[0] - w, s[1] - w - c * 100
        if low > 1e-3 * w and ten > 0 and 0.5 < math.log10(low / ten) < 1.5:
            a, k = math.log10(low / ten), low
        else:
            a, k = 1.0, max(low, 0.0)
        w = max(s[6] - k / 1e6 ** a - c * 1e12, 0.0)
        c = max((s[9] - w - k / 1e9 ** a) / 1e18, 0.0)
    res = max(abs(w + k / (10.0 ** i) ** a + c * 100.0 ** i - s[i]) / s[i]
              for i in range(10) if s[i] > 0)
    upper = max([w] +
                [s[i] - k / (10.0 ** i) ** a for i in range(6, 10)])
    return w, k, a, res, upper


def noise_results(work, label):
    text = J.stdout_of(J.stage_dir(work, "noise", f"noise__{label}"))
    spectra, ri, rn = {}, {}, {}
    for line in text.splitlines():
        tok = line.split()
        if tok[:1] == ["N"]:
            spectra[int(tok[1])] = fit_spectrum([float(x) for x in tok[2:]])
        elif tok[:1] == ["RI"]:
            ri[int(tok[1])] = float(tok[2])
        elif tok[:1] == ["RN"]:
            rn[int(tok[1])] = float(tok[2])
    return spectra, ri, rn


def resistor_check(corner, ri, rn):
    t = J.CORNERS[corner][3] + 273.15
    errs = [abs(rn[g] ** 2 / (4 * KB * t * ri[g] / J.R_CHECK_V) - 1)
            for g in rn]
    return max(errs)


# -------------------------------------------------------------- integration

def freq_grid():
    fs = [F_SPLIT]
    while fs[-1] < 5e8:
        fs.append(fs[-1] + min(max(fs[-1] * 0.1, 1.0), 1e6))
    while fs[-1] < 2e10:
        fs.append(fs[-1] * 1.03)
    return fs


def flicker_integral(samples, a, fs, table):
    """integral_fmin^inf f^-a |H|^2 df for FMIN and FMIN_ALT.
    samples[j][k] = h * m * dphase."""
    flat = [x for row in samples for x in row]
    h0 = sum(flat) ** 2

    def low(fmin):
        if abs(a - 1) < 1e-6:
            return h0 * math.log(F_SPLIT / fmin)
        return h0 * (F_SPLIT ** (1 - a) - fmin ** (1 - a)) / (1 - a)

    vals = []
    for f, row in zip(fs, table):
        hf = sum(x * z for x, z in zip(flat, row))
        vals.append(f ** -a * abs(hf) ** 2)
    high = sum((fs[i + 1] - fs[i]) * (vals[i] + vals[i + 1]) / 2
               for i in range(len(fs) - 1))
    return low(FMIN) + high, low(FMIN_ALT) + high


def corner_jitter(work, meta, label):
    m = meta[label]
    phases, period = m["phases"], m["period"]
    count = len(phases)
    widths = [w for _, w in phases]
    resp, slip, nonlin = responses(work, meta, label)
    spectra, ri, rn = noise_results(work, label)
    if len(spectra) != m["biases"]:
        raise SystemExit(f"{label}: {len(spectra)} of {m['biases']} spectra")
    vdd = J.CORNERS[m["corner"]][4]
    wave = J.load_baseline(work, m["corner"], label)[0]
    fs = freq_grid()
    table = [[cmath.exp(-2j * math.pi * f * (phi - lag * period))
              for lag in J.LAGS for phi, _ in phases] for f in fs]
    devices, per_lag = {}, [0.0] * len(J.LAGS)
    upper_var = 0.0
    for dev in J.noisy_devices():
        h = device_h(resp, dev, count)
        rows = [spectra[i] for i in m["table"][dev["name"]]]
        white = 0.0
        for j in range(len(J.LAGS)):
            part = sum(w * x * x * r[0] / 2
                       for w, x, r in zip(widths, h[j], rows))
            per_lag[j] += part
            white += part
        upper_var += sum(w * x * x * (r[4] - r[0]) / 2
                      for j in range(len(J.LAGS))
                      for w, x, r in zip(widths, h[j], rows))
        flick = alt = 0.0
        alphas = [r[2] for r in rows if r[1] > 0]
        if alphas:
            a = statistics.median(alphas)
            ta, tb = J.current_terminals(dev)
            signs = []
            for phi, _ in phases:
                v = [0.0 if n == "0" else vdd if n == "vdd" else
                     J.interp(wave["time"], wave[n], m["t0"] + phi)
                     for n in (ta, tb)]
                signs.append(1.0 if v[0] >= v[1] else -1.0)
            mod = [s * math.sqrt(r[1]) for s, r in zip(signs, rows)]
            samples = [[x * mm * w for x, mm, w in zip(h[j], mod, widths)]
                       for j in range(len(J.LAGS))]
            flick, alt = flicker_integral(samples, a, fs, table)
        devices[dev["name"]] = {"white": white, "flicker": flick,
                                "flicker_1khz": alt}
    white = sum(d["white"] for d in devices.values())
    flick = sum(d["flicker"] for d in devices.values())
    alt = sum(d["flicker_1khz"] for d in devices.values())
    var = white + flick
    return {
        "corner": m["corner"], "period_s": period, "phases": count,
        "step_s": m["step"],
        "sigma_s": math.sqrt(var), "sigma_white_s": math.sqrt(white),
        "sigma_flicker_s": math.sqrt(flick),
        "sigma_fmin_1khz_s": math.sqrt(white + alt),
        "jitter_percent": 100 * math.sqrt(var) / period,
        "sigma_upper_hf_s": math.sqrt(var + upper_var),
        "spectrum_points_over_limit": sum(s[3] > 0.02
                                          for s in spectra.values()),
        "spectrum_points": len(spectra),
        "lag_variance_fraction_white": [p / white for p in per_lag],
        "even_to_odd_response": nonlin,
        "max_edge_slip_s": slip,
        "spectrum_fit_residual": max(s[3] for s in spectra.values()),
        "resistor_4ktr_error": resistor_check(m["corner"], ri, rn),
        "devices": devices,
    }


def injected_sigma(work, m, node, rms, gated):
    """Predicted period sigma for a trnoise current of `rms` at `node`:
    linearly interpolated samples every NT, so var = rms^2 NT integral h^2."""
    meta = {J.NOMINAL: m}
    n = J.injection_nodes().index(node)
    h = node_response(work, meta[J.NOMINAL], J.NOMINAL, n, node)[0]
    gate = [0.5 * (1 + math.tanh((v - J.GATE_V) / J.GATE_W))
            if gated else 1.0 for v in m["cap"]]
    var = sum(w * (x * g) ** 2
              for j in range(len(J.LAGS))
              for (_, w), x, g in zip(m["phases"], h[j], gate))
    return rms * math.sqrt(J.NOISE_NT * var)


def transient_results(work, meta):
    cases = json.loads((work / "validate.json").read_text())
    out = {}
    for name, case in cases.items():
        unit = J.stage_dir(work, "validate", f"val__{name}")
        edges = J.read_edges(J.stdout_of(unit))
        if len(edges) != J.NOISE_PERIODS + 1:
            raise SystemExit(f"{name}: {len(edges)} edges")
        periods = [b - a for a, b in zip(edges, edges[1:])]
        measured = statistics.pstdev(periods)
        predicted = injected_sigma(work, meta[J.NOMINAL], case["node"],
                                   case["rms_a"], case["gated"])
        out[name] = dict(case, periods=len(periods), measured_s=measured,
                         predicted_s=predicted,
                         mean_period_s=statistics.mean(periods))
    return out


def bias_check(work):
    text = J.stdout_of(J.stage_dir(work, "baseline", "bias_check"))
    volts, transfer, total, mode = {}, {}, [], None
    for line in text.splitlines():
        tok = line.split()
        if tok[:1] == ["OP"]:
            volts[tok[1]] = float(tok[2])
        elif tok[:1] == ["XFER"]:
            mode = int(tok[1])
            transfer[mode] = []
        elif len(tok) == 3 and tok[0].isdigit():
            # print table rows: index, frequency, value
            (total if mode is None else transfer[mode]).append(float(tok[2]))
    return volts, transfer, total


def bias_reconstruction(work):
    """Run the isolated-device noise for the bias cell's DC point (one local
    ngspice process is not enough on every host, so it goes with the stage)."""
    volts, transfer, total = bias_check(work)
    text = J.stdout_of(J.stage_dir(work, "measure", "bias_iso"))
    ports = ["vdd", "0", "en", "eni", "enb", "pbias", "nbias"]
    devs = J.noisy_devices(J.flatten("rcosc_bias", "xb.", ports))
    spectra = {}
    for line in text.splitlines():
        tok = line.split()
        if tok[:1] == ["N"]:
            spectra[int(tok[1])] = [float(x) for x in tok[2:]]
    groups, biases, table = bias_points(volts, devs)
    worst = 0.0
    for f in range(10):
        rebuilt = sum((spectra[table[d["name"]]][f] * transfer[i][f]) ** 2
                      for i, d in enumerate(devs))
        worst = max(worst, abs(math.sqrt(rebuilt) / total[f] - 1))
    return worst, len(devs)


def bias_points(volts, devs):
    vdd = J.CORNERS[J.NOMINAL][4]
    groups, biases, table = [], [], {}
    for d in devs:
        key = (d["model"], d["params"])
        if key not in groups:
            groups.append(key)
        v = [0.0 if n == "0" else vdd if n == "vdd" else volts[n]
             for n in d["nodes"]]
        table[d["name"]] = len(biases)
        biases.append((groups.index(key),) +
                      tuple(int(round(x / 0.002)) for x in v))
    return groups, biases, table


# ------------------------------------------------------------------ record

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fleet_environment(work, stage):
    env = json.loads((work / stage / "report.json").read_text())["environment"]
    remote = env.get("remote", {})
    jobs = [s.get("job_id") for s in remote.get("shards", [])] or [
        remote.get("job_id")]
    return {"ngspice": env.get("engine_version"),
            "klt": env.get("klt_version"), "jobs": jobs}


def write_evidence(path, work, meta):
    """What the numbers are computed from: responses, fitted spectra and the
    edge times of the transient-noise runs."""
    doc = {"injection_nodes": J.injection_nodes(), "corners": {}}
    for label, m in meta.items():
        resp = responses(work, meta, label)[0]
        spectra = noise_results(work, label)[0]
        doc["corners"][label] = {
            "period_s": m["period"], "phases": m["phases"],
            "cap_v": m["cap"], "device_spectrum_index": m["table"],
            "spectra_w_k_a_residual_upper":
                [[float(f"{x:.6g}") for x in spectra[i]]
                 for i in range(len(spectra))],
            "h_s_per_c": {n: [[float(f"{x:.6g}") for x in row] for row in h]
                          for n, h in resp.items()}}
    doc["transient_edges_s"] = {
        name: J.read_edges(J.stdout_of(
            J.stage_dir(work, "validate", f"val__{name}")))
        for name in json.loads((work / "validate.json").read_text())}
    path.write_bytes(gzip.compress(
        json.dumps(doc, separators=(",", ":")).encode(), 9, mtime=0))


def main(argv):
    work = Path(argv[0]).resolve()
    limits = json.loads((HERE / "limits.json").read_text())
    meta = json.loads((work / "meta.json").read_text())
    results = {}
    for label in meta:
        results[label] = corner_jitter(work, meta, label)
        print(label, results[label]["sigma_s"], results[label]["jitter_percent"])
    trans = transient_results(work, meta)
    bias_err, bias_n = bias_reconstruction(work)
    nom, fine = results[J.NOMINAL], results["fine"]

    floor = trans["floor"]["measured_s"]
    injected = {k: v for k, v in trans.items() if k != "floor"}
    checks = {
        "spectrum_fit_rel": max(r["spectrum_fit_residual"]
                                for r in results.values()),
        "resistor_vs_4kT_over_R_rel": max(r["resistor_4ktr_error"]
                                          for r in results.values()),
        "bias_cell_in_circuit_noise_rel": bias_err,
        "transient_injection_vs_prediction_rel": max(
            abs(v["measured_s"] / v["predicted_s"] - 1)
            for v in injected.values()),
        "amplitude_doubling_ratio_rel": abs(
            trans["cap_x2"]["measured_s"] /
            trans["cap_x1"]["measured_s"] / 2 - 1),
        "noise_off_floor_over_smallest_injected_sigma": floor / min(
            v["measured_s"] for v in injected.values()),
        "refined_timestep_and_phase_grid_sigma_rel": abs(
            fine["sigma_s"] / nom["sigma_s"] - 1),
        "lag_tail_variance_fraction": max(
            r["lag_variance_fraction_white"][-1] for r in results.values()),
    }
    grades = {k: {"value": v, "limit": limits[k], "pass": v <= limits[k]}
              for k, v in checks.items()}

    head = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                   cwd=HERE, text=True).strip()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = HERE / "records" / f"{stamp}-{head}"
    out.mkdir(parents=True)
    provenance = {
        "netlist": str(J.NETLIST.relative_to(J.REPO)),
        "netlist_sha256": sha(J.NETLIST),
        "code_sha256": {n: sha(HERE / n) for n in
                        ("jitter.py", "analyze.py", "limits.json")},
        "stages": {s: fleet_environment(work, s)
                   for s in ("env", "baseline", "measure", "noise", "validate")},
    }
    provenance["worker_pdk_files_sha256"] = dict(
        (line.split("/libs.tech/")[1], line.split()[0])
        for line in J.stdout_of(J.stage_dir(work, "env", "pdk_probe"))
        .splitlines() if "/libs.tech/" in line and len(line.split()) == 2)
    provenance["pdk_version"] = json.loads(
        (HERE.parent / "toolchain.json").read_text())["pdk_version"]
    write_evidence(out / "evidence.json.gz", work, meta)
    doc = {"results": results, "checks": grades, "transient": trans,
           "bias_cell_devices": bias_n, "provenance": provenance}
    (out / "results.json").write_text(json.dumps(doc, indent=1) + "\n")
    (out / "record.md").write_text(render(doc))
    print(out)
    return 0 if all(g["pass"] for g in grades.values()) else 1


def render(doc):
    res, checks = doc["results"], doc["checks"]
    nom = res[J.NOMINAL]
    prov = doc["provenance"]
    lines = [
        "# Period jitter, schematic", "",
        "Schematic netlist, no extraction, no trim bank (none is in the "
        "integrated netlist, so no trim code is held or chosen), 17.37 fF on "
        "the timing pin, 20 fF on the output, no supply noise. "
        "Sigma is the RMS of one period about its mean for observations of "
        "about 1 s (flicker lower limit 1 Hz).", "",
        f"Netlist sha256 `{prov['netlist_sha256']}`. PDK IHP-Open-PDK "
        f"{prov['pdk_version']} (worker model-file and OSDI digests in "
        f"results.json). ngspice {prov['stages']['measure']['ngspice']}, "
        f"batch fleet, klt {prov['stages']['measure']['klt']}.", "",
        "| Corner | MOS / R / C | °C | VDD | MHz | sigma (ps) | thermal (ps) "
        "| flicker (ps) | jitter (% of period) | sigma, 1 kHz limit (ps) "
        "| sigma, upper HF noise (ps) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for label, r in res.items():
        if label == "fine":
            continue
        mos, rc, cap, temp, vdd = J.CORNERS[r["corner"]]
        lines.append(
            f"| {label} | {mos}/{rc}/{cap} | {temp} | {vdd} | "
            f"{1e-6 / r['period_s']:.3f} | {r['sigma_s'] * 1e12:.3f} | "
            f"{r['sigma_white_s'] * 1e12:.3f} | "
            f"{r['sigma_flicker_s'] * 1e12:.3f} | {r['jitter_percent']:.4f} | "
            f"{r['sigma_fmin_1khz_s'] * 1e12:.3f} | "
            f"{r['sigma_upper_hf_s'] * 1e12:.3f} |")
    fine = res["fine"]
    lines += ["", f"Refined run (nominal, {fine['step_s'] * 1e12:g} ps maximum "
              f"step, {fine['phases']} phases): sigma "
              f"{fine['sigma_s'] * 1e12:.3f} ps against "
              f"{nom['sigma_s'] * 1e12:.3f} ps.", "",
              "## Largest contributors, nominal", "",
              "| Device | share of variance | of which flicker |",
              "|---|---:|---:|"]
    total = nom["sigma_s"] ** 2
    top = sorted(nom["devices"].items(),
                 key=lambda kv: -(kv[1]["white"] + kv[1]["flicker"]))
    for name, d in top[:10]:
        v = d["white"] + d["flicker"]
        lines.append(f"| `{name}` | {100 * v / total:.1f} % | "
                     f"{100 * d['flicker'] / v:.0f} % |")
    lines += ["", "## Checks against the declared limits", "",
              "| Check | value | limit | |", "|---|---:|---:|---|"]
    for k, c in checks.items():
        lines.append(f"| {k} | {c['value']:.4g} | {c['limit']} | "
                     f"{'pass' if c['pass'] else '**FAIL**'} |")
    lines += ["", "Spectrum fit: " + ", ".join(
        f"{label} {r['spectrum_points_over_limit']}/{r['spectrum_points']}"
        for label, r in res.items()) + " bias points over the fit limit."]
    lines += ["", "## Direct transient noise (nominal, "
              f"{J.NOISE_PERIODS} periods, one `trnoise` current, sample "
              f"interval {J.NOISE_NT * 1e12:g} ps)", "",
              "| Case | node | rms (A) | measured sigma (ps) | predicted (ps) |",
              "|---|---|---:|---:|---:|"]
    for k, v in doc["transient"].items():
        lines.append(f"| {k} | `{v['node']}` | {v['rms_a']:.3g} | "
                     f"{v['measured_s'] * 1e12:.4g} | "
                     f"{v['predicted_s'] * 1e12:.4g} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
