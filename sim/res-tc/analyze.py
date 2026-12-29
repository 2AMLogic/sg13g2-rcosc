#!/usr/bin/env python3
"""Grade the #3 runs and write a new record under `records/`.

    PDK_ROOT=... python3 analyze.py REPORT.json...

One `klt sim` report per request of `make_requests.py`, told apart by netlist
name. Every run must be complete; the override and mismatch controls are
asserted before anything is written. An existing record is never overwritten.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import math
import os
import statistics as st
import subprocess
import sys
from pathlib import Path

import make_requests as rq

HERE = Path(__file__).resolve().parent
RUNS = ("rt", "pair", "joint", "volt", "rc", "mc", "mcoff")
UNITS = {"rt": 39, "pair": 117, "joint": 26, "volt": 3, "rc": 351,
         "mc": 900, "mcoff": 20}
VOLTS = (0.01, 0.1, 0.3, 0.6, 0.9, 1.2, 1.32)
T = rq.TEMPS
TYP = (260, 1360)


def load(paths):
    runs = {}
    for path in paths:
        report = json.loads(Path(path).read_text())
        name = Path(report["netlist"]["path"]).stem
        assert name not in runs, f"two reports for {name}"
        runs[name] = report
    assert set(runs) == set(RUNS), f"need {RUNS}, got {sorted(runs)}"
    for name, report in runs.items():
        corners = report["corners"]
        assert len(corners) == UNITS[name], (name, len(corners))
        for c in corners:
            assert c["status"] == "pass", (name, c["corner_id"], c["status"])
            c["v"] = {m["name"]: m["value"] for m in c["measurements"]}
            assert all(math.isfinite(x) for x in c["v"].values()), c["corner_id"]
    return runs


def ohms(corner, name, volts=rq.BIAS):
    return volts / -corner["v"][f"i_{name}"]


def combo(c):
    return (c["params"]["rsh_rppd"], c["params"]["rsh_rhigh"])


def drift(curve):
    """Remaining drift from the 25 C value: (most negative, most positive)."""
    d = [curve[t] / curve[25] - 1 for t in T]
    return min(d), max(d)


def pct(x, digits=3):
    return f"{100 * x:+.{digits}f} %"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(out)


def singles(run, points):
    r = {}
    for c in run["corners"]:
        for name in c["v"]:
            tag = name[2:]
            r.setdefault((c["process"], tag), {})[c["temperature_c"]] = ohms(c, tag)
    points["rt_ohm"] = {f"{p}/{tag}": curve for (p, tag), curve in r.items()}
    tags = [rq.tag(k, w, n) for k in rq.TYPES for w in rq.WIDTHS for n in rq.SQUARES]
    shown = (-40, 0, 25, 85, 125)
    rows = [[t.split("_")[0], f"{float(t.split('_')[1][1:].replace('p', '.')):g}",
             t.split("_n")[1], f"{r['res_typ', t][25]:.1f}",
             *[pct(r["res_typ", t][x] / r["res_typ", t][25] - 1, 2)
               for x in shown if x != 25]]
            for t in tags]
    same = max(abs(r[p, t][x] / r[p, t][25] - r["res_typ", t][x] / r["res_typ", t][25])
               for p in ("res_bcs", "res_wcs") for t in tags for x in T)
    head = ["type", "w (um)", "l/w", "R at 25 C (ohm)",
            *[f"{x} C" for x in shown if x != 25]]
    return r, table(head, rows), same


def pairs(runs, rt, points):
    r = {}
    for c in runs["pair"]["corners"]:
        for name in ("pair", "one_rppd", "one_rhigh", "one_rsil"):
            r.setdefault((combo(c), name), {})[c["temperature_c"]] = ohms(c, name)
    combos = sorted({k[0] for k in r})
    assert len(combos) == 9
    points["pair_ohm"] = {f"rppd{a}-rhigh{b}/{n}": v for ((a, b), n), v in r.items()}

    # the override moved only the intended resistor
    close = lambda a, b: math.isclose(a, b, rel_tol=1e-8)
    for (p, h) in combos:
        for t in T:
            assert close(r[(p, h), "one_rppd"][t], r[(p, TYP[1]), "one_rppd"][t])
            assert close(r[(p, h), "one_rhigh"][t], r[(TYP[0], h), "one_rhigh"][t])
            assert close(r[(p, h), "one_rsil"][t], r[TYP, "one_rsil"][t])
    for kind, i in (("one_rppd", 0), ("one_rhigh", 1)):
        values = {c[i]: r[c, kind][25] for c in combos}
        assert len({round(v, 3) for v in values.values()}) == 3, (kind, values)
    joint = {(c["process"], c["temperature_c"]): c for c in runs["joint"]["corners"]}
    worst_match = 0.0
    for section, key in (("res_bcs", (234, 1020)), ("res_wcs", (286, 1700))):
        for t in T:
            for name in ("pair", "one_rppd", "one_rhigh"):
                got = ohms(joint[section, t], name)
                worst_match = max(worst_match, abs(r[key, name][t] / got - 1))
    assert worst_match < 1e-8, worst_match
    # typical here and the single-resistor run agree on a shared geometry
    for t in T:
        assert close(r[TYP, "one_rppd"][t], rt["res_typ", "rppd_w1_n20"][t])

    witness = table(
        ["rsh_rppd", "rsh_rhigh", "lone rppd", "lone rhigh", "lone rsil"],
        [[p, h, *[f"{r[(p, h), n][25]:.2f}" for n in
                  ("one_rppd", "one_rhigh", "one_rsil")]] for p, h in combos])
    rsil_joint = [ohms(joint[s, 25], "one_rsil") for s in ("res_bcs", "res_wcs")]
    ref = r[TYP, "pair"][25]
    rows = [[p, h, f"{r[(p, h), 'pair'][25]:.1f}",
             pct(r[(p, h), "pair"][25] / ref - 1, 2),
             *map(pct, drift(r[(p, h), "pair"]))] for p, h in combos]
    by_t = table(["T (C)", "typical R (ohm)", "drift from 25 C", "lowest of 9", "highest of 9"],
                 [[t, f"{r[TYP, 'pair'][t]:.2f}", pct(r[TYP, "pair"][t] / ref - 1),
                   *[pct(f(r[c, "pair"][t] / r[c, "pair"][25] - 1 for c in combos))
                     for f in (min, max)]] for t in T])
    return {
        "typ": drift(r[TYP, "pair"]),
        "r25": ref,
        "worst_lo": min((drift(r[c, "pair"])[0], c) for c in combos),
        "worst_hi": max((drift(r[c, "pair"])[1], c) for c in combos),
        "corners": table(["rsh_rppd", "rsh_rhigh", "R at 25 C", "vs typical",
                          "drift min", "drift max"], rows),
        "by_t": by_t, "witness": witness, "match": worst_match,
        "rsil_joint": rsil_joint,
    }


def rc(run, points):
    t = {}
    for c in run["corners"]:
        cap = c["process"].split("-")[-1]
        for name in ("pair", "ref"):
            t[name, combo(c), cap, c["temperature_c"]] = c["v"][f"t_{name}"] - rq.T_EDGE
    points["rc_time_s"] = {f"{n}/rppd{p}-rhigh{h}/{cap}/{x}C": v
                           for (n, (p, h), cap, x), v in t.items()}
    out = {}
    for name in ("pair", "ref"):
        base = t[name, TYP, "cap_typ", 25]
        # the lone rppd does not see rhigh: its three rhigh values are copies
        keys = [k for k in t if k[0] == name]
        freq = {k: base / t[k] - 1 for k in keys}
        held = {k: t[name, k[1], k[2], 25] / t[k] - 1 for k in keys}
        lo, hi = min(freq, key=freq.get), max(freq, key=freq.get)
        out[name] = {
            "t_ref": base,
            "freq": (freq[lo], freq[hi]), "at": (lo[1:], hi[1:]),
            "trim": (min(t[k] for k in keys) / base, max(t[k] for k in keys) / base),
            "held": (min(held.values()), max(held.values())),
            "at25": (min(v for k, v in freq.items() if k[3] == 25),
                     max(v for k, v in freq.items() if k[3] == 25)),
        }
    base = t["pair", TYP, "cap_typ", 25]
    out["table"] = table(
        ["rsh_rppd", "rsh_rhigh", "cap", "f at -40 C", "f at 25 C", "f at 125 C"],
        [[p, h, cap, *[pct(base / t["pair", (p, h), cap, x] - 1, 2) for x in (-40, 25, 125)]]
         for p, h in sorted({k[1] for k in t}) for cap in ("cap_bcs", "cap_typ", "cap_wcs")])
    return out


def voltage(run, points):
    r = {}
    for c in run["corners"]:
        for i, v in enumerate(VOLTS):
            # these ammeters sit in series with the resistor: current is positive
            r["pair", c["temperature_c"], v] = -ohms(c, f"pair_{i}", v)
            r["high", c["temperature_c"], v] = -ohms(c, f"high_{i}", v * 0.5)
    points["volt_ohm"] = {f"{n}/{t}C/sweep{v}": x for (n, t, v), x in r.items()}
    temps = sorted({k[1] for k in r})
    ref = lambda t: r["pair", t, 0.6]
    end = max(abs(r["pair", t, v] / ref(t) - 1) for t in temps for v in VOLTS)
    offset = max(abs(r["high", t, v] / ref(t) - 1) for t in temps for v in VOLTS)
    rows = [[t, v, f"{r['pair', t, v]:.3f}", f"{r['high', t, v]:.3f}"]
            for t in temps for v in VOLTS]
    return end, offset, table(
        ["T (C)", "sweep value V", "R, far end at 0 V, V across (ohm)",
         "R, far end at 0.6 V, V/2 across (ohm)"], rows)


def mismatch(runs, points):
    s = {}
    for c in runs["mc"]["corners"]:
        key = (c["temperature_c"], c["monte_carlo"]["sample_index"])
        assert key not in s
        s[key] = {n[2:]: ohms(c, n[2:]) for n in c["v"]}
    n = len({k[1] for k in s})
    assert n == 300 and len(s) == 900
    names = list(s[25, 0])
    col = lambda name, t=25: [s[t, i][name] for i in range(n)]
    points["mismatch_ohm"] = {f"{name}/{t}C": col(name, t)
                              for name in names for t in (-40, 25, 125)}
    centre = col("pair_off")[0]  # mm=0: no spread, but not the res_typ value
    for t in (-40, 25, 125):
        assert st.pstdev(col("pair_off", t)) == 0, "mm=0 control moved"
    for a, b in (("pair_a", "pair_b"), ("rppd_a", "rppd_b"), ("rhigh_a", "rhigh_b")):
        assert all(x != y for x, y in zip(col(a), col(b))), (a, "not independent")
    for c in runs["mcoff"]["corners"]:
        assert c["v"] == runs["mcoff"]["corners"][0]["v"], "res_typ control moved"
    off = runs["mcoff"]["corners"][0]
    nominal = ohms(off, "pair_a")

    rows, stats = [], {}
    for name in ("pair_a", "pair_b", "rppd_a", "rppd_b", "rhigh_a", "rhigh_b"):
        nom = nominal if name.startswith("pair") else ohms(off, name)
        x = col(name)
        sigma, mean = st.stdev(x) / nom, st.fmean(x) / nom - 1
        stats[name] = (sigma, mean)
        row = [name, f"{nom:.2f}", pct(sigma, 3)[1:], pct(mean)]
        if name.startswith("pair"):
            row.append(pct(st.fmean(x) / centre - 1))
        else:
            row.append("-")
        rows.append(row)
    d = {t: [s[t, i]["pair_a"] / s[25, i]["pair_a"] - 1 for i in range(n)]
         for t in (-40, 125)}
    nom_d = {t: s[t, 0]["pair_off"] / s[25, 0]["pair_off"] - 1 for t in (-40, 125)}
    return {
        "n": n, "stats": stats,
        "corr": st.correlation(col("pair_a"), col("pair_b")),
        "off": centre / nominal - 1,
        "table": table(["instance", "res_typ R at 25 C", "sigma",
                        "mean vs res_typ", "mean vs mm=0"], rows),
        "drift": table(["T (C)", "mm=0 drift", "mean", "sigma", "min", "max"],
                       [[t, pct(nom_d[t]), pct(st.fmean(d[t])),
                         pct(st.stdev(d[t]))[1:], pct(min(d[t])), pct(max(d[t]))]
                        for t in (-40, 125)]),
    }


def provenance(runs):
    rows, seen = [], {}
    for name in RUNS:
        env = runs[name]["environment"]
        for f in env["netlist_closure"]:
            path = HERE / Path(f["path"]).name
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            assert digest == f["sha256"].removeprefix("sha256:"), f"{path} changed since the run"
            seen[path.name] = digest
        remote = env.get("remote") or {}
        rows.append([name, len(runs[name]["corners"]),
                     env.get("backend", {}).get("resolved", "?"),
                     remote.get("job_id", "-"), env["engine_version"]])
    return (table(["run", "units", "backend", "batch job", "ngspice"], rows),
            table(["netlist", "sha256"], [[k, f"`{v}`"] for k, v in sorted(seen.items())]))


def main() -> None:
    runs = load(sys.argv[1:])
    points: dict = {}
    pdk = (Path(os.environ["PDK_ROOT"]) / "ihp-sg13g2/.fetched-version").read_text().strip()
    jobs, hashes = provenance(runs)
    sizing = json.loads((HERE / "sizing.json").read_text())
    rt, rt_table, same = singles(runs["rt"], points)
    p = pairs(runs, rt, points)
    r = rc(runs["rc"], points)
    end, offset, v_table = voltage(runs["volt"], points)
    m = mismatch(runs, points)
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, check=True,
                         capture_output=True, text=True).stdout.strip()
    rid = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S") + "-" + sha
    pr, ref = r["pair"], r["ref"]
    span = lambda x, d=2: f"{pct(x[0], d)} to {pct(x[1], d)}"
    where = lambda k: f"rsh_rppd {k[0][0]}, rsh_rhigh {k[0][1]}, {k[1]}, {k[2]} C"
    wl, wh = p["worst_lo"], p["worst_hi"]
    text = f"""# Timing-resistor temperature study, record {rid} (#3)

**Schematic stage.** No extraction, no interconnect, no contacts beyond the PDK
resistor model's own ends. PDK IHP SG13G2 {pdk}; ngspice versions, jobs and
netlist hashes below. Every number is from `points.json` beside this file.

**The PDK corners give no spread on the temperature coefficients.** `res_bcs`,
`res_typ` and `res_wcs` change sheet resistance only; tc1 and tc2 are the same
in all of them (single resistors: drift in bcs/wcs differs from typical by at
most {100 * same:.4f} points). The corner results below say nothing about how
well the cancellation holds if silicon tc differs from the model.

## The pair

`rppd` {sizing['rppd']['count']} x w={sizing['rppd']['w_um']} um, l={sizing['rppd']['l_um']} um,
in series with `rhigh` {sizing['rhigh']['count']} x w={sizing['rhigh']['w_um']} um, l={sizing['rhigh']['l_um']} um;
straight segments (no bends). Typical R at 25 C: {p['r25']:.1f} ohm.
Drift metric: max |R(T)/R(25 C) - 1| over -40 to 125 C, minimised at typical.

- Typical remaining drift: **{pct(p['typ'][0])} / {pct(p['typ'][1])}**.
- Worst over the nine independent sheet-resistance combinations:
  **{pct(wl[0])}** (rppd {wl[1][0]}, rhigh {wl[1][1]}) and
  **{pct(wh[0])}** (rppd {wh[1][0]}, rhigh {wh[1][1]}).

Bias {rq.BIAS} V across the pair, far end and substrate at 0 V.

{p['by_t']}

## Single resistors (res_typ, {rq.BIAS} V across, far end and substrate at 0 V, ends included)

Drift from each device's own 25 C value. All 13 temperatures and all three
sections are in `points.json`.

{rt_table}

## Independent sheet-resistance corners (pair dimensions held)

{p['corners']}

**The override changed only the intended resistor.** `corners.params` alters
`rsh_rppd` and `rsh_rhigh` in the `res_typ` section. Lone resistors (w=1 um,
l=20 um, 25 C) in the same decks:

{p['witness']}

Checked at all 13 temperatures: the lone `rppd` follows `rsh_rppd` only, the
lone `rhigh` follows `rsh_rhigh` only, the lone `rsil` does not move. The
(234, 1020) and (286, 1700) combinations match separate runs in the PDK's own
`res_bcs` and `res_wcs` sections to {p['match']:.1e} relative (those sections
also move `rsil`, to {p['rsil_joint'][0]:.2f} and {p['rsil_joint'][1]:.2f} ohm).

## RC time and the spread the trim must cover (for #5)

Bench: a {rq.V_STEP} V step charges one `cap_cmim` (w=l=25.8 um) plus a fixed
{rq.C_PAR}F parasitic allowance; t is the time to 1 - 1/e. No MOS device, no
comparator delay, no switch resistance, no trim bank. f is proportional to 1/t,
relative to typical resistors, `cap_typ`, 25 C (t = {pr['t_ref'] * 1e9:.3f} ns).
Grid: 9 sheet-resistance combinations x 3 capacitor sections x 13 temperatures.

| | compensated pair | single `rppd` w=0.5 l=78 um (the #4 draft) |
|---|---|---|
| frequency spread, all corners, -40 to 125 C | **{span(pr['freq'])}** | {span(ref['freq'])} |
| frequency spread, all corners, 25 C only | {span(pr['at25'])} | {span(ref['at25'])} |
| RC multiplier relative to typical that the trim must absorb | {pr['trim'][0]:.4f} to {pr['trim'][1]:.4f} | {ref['trim'][0]:.4f} to {ref['trim'][1]:.4f} |
| left after an ideal continuous trim at 25 C, code held, -40 to 125 C | {span(pr['held'], 3)} | {span(ref['held'], 3)} |

Extremes of the pair: low at {where(pr['at'][0])}; high at {where(pr['at'][1])}.
The spread is set by sheet resistance and capacitance, which this pair does not
reduce; what compensation changes is the last row. That row is RC drift only; it is not a frequency accuracy of the oscillator.
The fixed allowance does not move with the capacitor corner; a real parasitic would.

{r['table']}

## Voltage dependence of the pair (res_typ)

Largest change from the 0.6 V value over 0.01 to 1.32 V across: {100 * end:.5f} %.
With the far end raised 0.6 V above the substrate: {100 * offset:.5f} %.

{v_table}

The model does not include: self-heating (`sw_et=0`), so no power-dependent
rise; any measurable voltage coefficient of the body or end resistance, or
substrate-bias (depletion) dependence, at these voltages (the flat result above
is a property of the model, not evidence about silicon); stress, hysteresis or
ageing. Noise was not analysed.

## Local mismatch

Section `res_typ_mismatch`, {m['n']} samples, base seed 1 (`seed_scope: shared`,
so one sample is the same devices at -40, 25 and 125 C). `a` and `b` are two
instances in one deck; `rppd_*` / `rhigh_*` are lone w=1 um, l=20 um devices.

{m['table']}

Correlation of pair a with pair b: {m['corr']:+.3f}; no sample had equal values,
so each instance is varied separately. Controls: an `mm_ok=0` pair in the same
deck has sigma 0 over all samples and temperatures; 20 samples in `res_typ` are
all identical.

**The mismatch section is not centred on `res_typ`.** The `mm_ok=0` pair sits
{pct(m['off'])} from the `res_typ` pair. `resistors_mod_mismatch.lib` sets
`sw_mman=1` and draws each `nsmm_*` as `gauss(1, 1, ...)`: the number of standard
deviations is centred on 1, and turning the draw off leaves it at exactly 1.
The offset is a property of the PDK model file, not of the circuit; do not read
it as a predicted silicon shift. Sigma is the figure to use.

Drift of one mismatched pair from its own 25 C value:

{m['drift']}

## Runs

{jobs}

{hashes}

`r3_cmc` is loaded as OSDI. Requests: `*.request.json`, written by
`make_requests.py`; sizing: `size.py` (`sizing.json`).
"""
    out = HERE / "records" / rid
    out.mkdir(parents=True)
    (out / "record.md").write_text(text)
    (out / "points.json").write_text(json.dumps(points, indent=1) + "\n")
    print(out / "record.md")


if __name__ == "__main__":
    main()
