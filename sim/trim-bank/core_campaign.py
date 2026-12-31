#!/usr/bin/env python3
"""Generate reproducible klt deck lists for the trim bank on the #4 core."""

import argparse
import csv
import json
import math
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path

import analyze
import make_requests
from make_requests import (
    BANK,
    BLOCK,
    COARSE_PINS,
    CODES,
    CONTROL_PINS,
    CPAR_UNIT,
    CPAR_VC,
    FAST,
    FINE_PINS,
    HERE,
    MOS,
    PASSIVE,
    SLOW,
    TYP,
    bank_instance,
    probes,
    thermometer,
    trim_units,
    unit_parasitics,
)

CORE = HERE.parents[1] / "design/rcosc_core.spice"
CORNERS = list(product(MOS, PASSIVE, PASSIVE))
MODEL_DIR = "$PDK_ROOT/ihp-sg13g2/libs.tech/ngspice"
CTIM_LENGTH = "9.5u"  # record 0010
SUPPLIES = analyze.HOLD_VDDS
SEED = 20251229
SAMPLES = analyze.MC_SAMPLES
STANDIN_SEED = 20261230
STANDIN_SAMPLES = 12
PAIRED_STAGES = ("mismatch", "standin_mismatch")


def gates(code):
    if not 0 <= code < CODES:
        raise ValueError(f"trim code outside operating range: {code}")
    coarse, fine = divmod(code, BLOCK)
    return set(COARSE_PINS[:coarse] + FINE_PINS[:fine])


@lru_cache(maxsize=1)
def cell_models():
    """Check every instance and pin against the schematic before using symmetry."""
    cards = [
        line
        for line in (HERE / BANK).read_text().replace("\n+ ", " ").splitlines()
        if line and not line.startswith("*")
    ]
    if cards[0].split() != [".subckt", "rcosc_trim", "vc", "vss", *CONTROL_PINS] or cards[-1] != ".ends":
        raise ValueError("unexpected bank interface")
    instances = dict(line.split(maxsplit=1) for line in cards[1:-1])
    caps, switches = set(), set()
    for cap, switch, node, gate in trim_units():
        cap_card = instances.pop("X" + cap).split(maxsplit=2)
        sw_card = instances.pop("X" + switch).split(maxsplit=4)
        if cap_card[:2] != ["vc", node] or sw_card[:4] != [node, gate, "vss", "vss"]:
            raise ValueError(f"unexpected unit topology at {node}")
        caps.add(cap_card[-1])
        switches.add(sw_card[-1])
    if instances or len(cards) != 2 * len(trim_units()) + 2 or len(caps) != 1 or len(switches) != 1:
        raise ValueError("nominal reduction requires identical, independent cells")
    return caps.pop(), switches.pop()


def bank_counts(code):
    """Count the expanded bank's units by switch state."""
    on = gates(code)
    return Counter(pin in on for _, _, _, pin in trim_units())


def nominal_bank(code, ideal, node_load=CPAR_UNIT):
    """Parallel copies: sense one cell at its actual voltage and mirror its input current."""
    cap, switch = cell_models()
    cards = []
    for closed, n in sorted(bank_counts(code).items()):
        tag, gate = ("on", "vdd") if closed else ("off", "0")
        cards += [
            f"Vs{tag} vc top{tag} 0",
            f"Xc{tag} top{tag} b{tag} {cap}",
            f"Cp{tag} b{tag} 0 {node_load:.6g}",
        ]
        if ideal:
            cards.append(f"Rsw{tag} b{tag} 0 {1 if closed else '1G'}")
        else:
            cards.append(f"Xm{tag} b{tag} {gate} 0 0 {switch}")
        cards.append(f"F{tag} vc 0 Vs{tag} {n - 1}")
    return "\n".join(cards)


def expanded_bank(code):
    on = gates(code)
    pins = " ".join("vdd" if pin in on else "0" for pin in CONTROL_PINS)
    return "\n".join([(HERE / BANK).read_text(), f"Xt vc 0 {pins} rcosc_trim", *unit_parasitics()])


def model_cards(corner, mismatch):
    suffix = "_mismatch" if mismatch else ""
    return "\n".join(
        f".lib {MODEL_DIR}/models/corner{lib}.lib {family}_{section}{suffix}"
        for lib, family, section in zip(("MOSlv", "RES", "CAP"), ("mos", "res", "cap"), corner)
    )


PRELOADS = "\n".join(
    f"pre_osdi {MODEL_DIR}/osdi/{lib}.osdi" for lib in ("psp103", "psp103_nqs", "r3_cmc")
)


def circuit(corner, code, vdd, bank, refined, mismatch=False, length=CTIM_LENGTH, timing_load=CPAR_VC):
    solver = (
        "reltol=1e-5 abstol=1e-13 vntol=1e-9 chgtol=1e-16"
        if refined
        else "reltol=1e-4 abstol=1e-12 vntol=1e-8 chgtol=1e-15"
    )
    return f"""* Integrated core and trim at {"/".join(corner)}, code {code}
.temp 25
.option {solver}
{model_cards(corner, mismatch)}
{CORE.read_text()}
Vdd vdd 0 {vdd:g}
Xcore vdd 0 out vc rcosc_core ctim_l={length}
Cload out 0 20f
Cpar vc 0 {timing_load:.6g}
.ic v(vc)=0
{bank}
"""


def crossings(node, rise_level, fall_level):
    return "\n".join(
        f"meas tran {edge}{i} WHEN v({node})={level:g} {edge}={i}"
        for edge, level in (("rise", rise_level), ("fall", fall_level))
        for i in (10, 20, 30)
    )


def deck(
    corner,
    code,
    *,
    vdd=1.2,
    refined=False,
    expanded=False,
    ideal=False,
    stop="3.2u",
    length=CTIM_LENGTH,
    timing_load=CPAR_VC,
    node_load=CPAR_UNIT,
):
    bank = expanded_bank(code) if expanded else nominal_bank(code, ideal, node_load)
    step = "0.05n" if refined else "0.1n"
    return (
        circuit(corner, code, vdd, bank, refined, length=length, timing_load=timing_load)
        + f""".save v(out) v(vc)
.control
{PRELOADS}
set num_threads=1
set measureprec=12
tran {step} {stop} 0 {step}
{crossings("out", vdd / 2, vdd / 2)}
quit
.endc
.end
"""
    )


def mismatch_deck(seed, mismatch, standin=False):
    # Change only the ideal gate drive between two transients. Ngspice's reset
    # draws devices once, before the pair. Vcode is independent of that draw.
    bank_cards = (HERE / BANK).read_text()
    drive = "Vcode code 0 127"
    replicas = probes("Vcp cp 0 PWL(0 0 150n 0.15)")
    if standin:
        # Reuse the historical fixed-delay circuit with a live trim word.
        body = make_requests.deck(1.2, code_expr="v(code)", bank_cards=bank_cards)
        body += f".temp 25\n{model_cards(TYP, mismatch)}\n{drive}\n{replicas}\n"
        node = "vc"
        edges = crossings(node, 0.8, 0.4)
    else:
        bank = "\n".join(
            [
                bank_cards,
                ".param vdd_val=1.2",
                drive,
                thermometer("v(code)"),
                bank_instance(),
                *unit_parasitics(),
                replicas,
            ]
        )
        body = circuit(TYP, "127/128", 1.2, bank, False, mismatch)
        node = "out"
        edges = crossings(node, 0.6, 0.6)
    measure = (
        edges + "\nmeas tran i_rp FIND i(vrp) AT=5n"
        "\nmeas tran i_cp AVG i(vcp) FROM=20n TO=120n"
        "\nmeas tran i_sw FIND i(vsp) AT=5n"
        "\nmeas tran tc7 FIND v(tc7) AT=5n\nmeas tran tf14 FIND v(tf14) AT=5n"
    )
    if standin:
        # The historical bench's ramp current varied between codes. Read the
        # sampled PDK device itself at the end of each solve.
        measure += "\nset numdgt=15\nlet c_model = @c.xcp.c1[capacitance]\nprint c_model"
    return (
        body
        + f""".save v({node}) v(vc) i(vcp) i(vrp) i(vsp) v(tc7) v(tf14)
.control
{PRELOADS}
set num_threads=1
set measureprec=12
setseed {seed}
reset
foreach code 127 128
alter Vcode = $code
echo MEASURE_CODE $code
tran 0.1n 2.5u 0 0.1n
{measure}
destroy $curplot
end
quit
.endc
.end
"""
    )


def key(corner, code):
    return f"{'-'.join(corner)}-{code:03}"


def read_stage(work, stage):
    with (work / f"{stage}.csv").open() as stream:
        return list(csv.DictReader(stream))


def frequency(row):
    return 20 / (float(row["rise30"]) - float(row["rise10"]))


def frequencies(rows):
    by_corner = {}
    for row in rows:
        corner, code = row["id"].rsplit("-", 1)
        fs = by_corner.setdefault(tuple(corner.split("-")), {})
        if int(code) in fs:
            raise ValueError(f"duplicate frequency: {row['id']}")
        fs[int(code)] = frequency(row)
    return by_corner


def reference_corners(endpoints):
    # Rank the actual endpoint measurements. Different corners can set the
    # extremes at the two ends of the bank.
    refs = [TYP]
    for code in (0, CODES - 1):
        ranked = sorted(CORNERS, key=lambda c: endpoints[c][code])
        refs.extend((ranked[-1], ranked[0]))
    return list(dict.fromkeys(refs))


def calibration(work):
    rows = read_stage(work, "cal")
    if (work / "topup.csv").exists():
        rows += read_stage(work, "topup")
    fs = frequencies(rows)
    result, unresolved = analyze.select_calibration({"-".join(c): f for c, f in fs.items()})
    if unresolved:
        raise ValueError(f"missing measured calibration brackets: {unresolved}")
    return result


def stage_points(stage, work):
    if stage in ("sizing", "range"):
        for corner in CORNERS:
            for code in (0, CODES - 1):
                # The slowest code-255 corner needs more than 3.2 us for 30 edges.
                yield (
                    key(corner, code),
                    deck(corner, code, stop="3.6u",
                         length="9u" if stage == "sizing" else CTIM_LENGTH),
                )
        return
    if stage == "loads":
        # Core-only routed cap, an extra 50 fF of bus, and a fully overlapped
        # 2.55 um square M5 plate over M4 (68 aF/um²), respectively.
        for tag, corner, code, bus, node in [
            ("routed-core", FAST, CODES - 1, 17.37e-15, CPAR_UNIT),
            ("extra-bus", SLOW, 0, 100e-15, CPAR_UNIT),
            ("m4-plane", SLOW, 0, CPAR_VC, 2.55**2 * 68e-18),
        ]:
            yield tag, deck(corner, code, timing_load=bus, node_load=node)
        return
    if stage in PAIRED_STAGES:
        standin = stage == "standin_mismatch"
        start = STANDIN_SEED if standin else SEED
        modes = (
            (("control", 3), ("mismatch", STANDIN_SAMPLES))
            if standin
            else (("mismatch", SAMPLES), ("control", 3))
        )
        for mode, count in modes:
            for seed in range(start, start + count):
                yield f"{mode}-{seed}", mismatch_deck(seed, mode == "mismatch", standin)
        return
    if stage == "supply":
        for row in calibration(work):
            corner, code = row["corner"], row["code"]
            for vdd in SUPPLIES:
                for mode in ("real", "ideal"):
                    name = f"{key(corner, code)}-{vdd:.2f}-{mode}"
                    yield name, deck(corner, code, vdd=vdd, ideal=mode == "ideal", stop="2.5u")
        return

    endpoints = frequencies(read_stage(work, "range"))
    refs = reference_corners(endpoints)
    if stage in ("sweep", "refined", "expanded"):
        for corner in refs:
            codes = range(CODES) if stage != "expanded" else (0, 127, 128, CODES - 1)
            for code in codes:
                # Keep the same 20-period measurement. End the solve a few
                # periods after crossing 30, using the measured endpoint periods.
                alpha = code / (CODES - 1)
                period = (1 - alpha) / endpoints[corner][0] + alpha / endpoints[corner][CODES - 1]
                stop = f"{math.ceil(34e9 * period)}n"
                yield (
                    key(corner, code),
                    deck(
                        corner, code, stop=stop, refined=stage == "refined", expanded=stage == "expanded"
                    ),
                )
        return
    if stage in ("cal", "topup"):
        prior = frequencies(read_stage(work, "cal")) if stage == "topup" else {}
        for corner in CORNERS:
            fs = prior.get(corner, endpoints[corner])
            if stage == "topup":
                best = min(fs, key=lambda n: (abs(fs[n] - analyze.F_TARGET), n))
                if (
                    best - 1 in fs
                    and best + 1 in fs
                    and fs[best - 1] >= analyze.F_TARGET >= fs[best + 1]
                ):
                    continue
            a, b = min(fs), max(fs)
            code = round(a + (b - a) * (1 / analyze.F_TARGET - 1 / fs[a]) / (1 / fs[b] - 1 / fs[a]))
            for n in range(max(0, code - 2), min(CODES, code + 3)):
                if n not in prior.get(corner, {}):
                    yield key(corner, n), deck(corner, n, stop="2.15u")
        return
    raise ValueError(stage)


def write(stage, work):
    directory = work / stage
    directory.mkdir(parents=True, exist_ok=True)
    entries = []
    # Wall-clock budgets for a shared runner. The transient settings are in the deck.
    timeout = 7200 if stage in PAIRED_STAGES else {"expanded": 3000, "refined": 1200}.get(stage, 300)
    for name, text in stage_points(stage, work):
        path = directory / f"{name}.spice"
        path.write_text(text)
        entries.append(
            {
                "id": name,
                "deck": path.name,
                "timeout_s": timeout,
            }
        )
    if not entries:
        if stage != "topup" or (directory / "request.json").exists():
            raise ValueError(f"{stage}: empty selection or obsolete request in {directory}")
        print("Every calibration window has a measured bracket.")
        return
    request = {"engine": "ngspice", "models": {"pdk": "ihp-sg13g2"}, "decks": entries}
    (directory / "request.json").write_text(json.dumps(request, indent=1) + "\n")
    print(f"{stage}: {len(entries)} decks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage",
        choices=(
            "sizing",
            "range",
            "sweep",
            "refined",
            "expanded",
            "cal",
            "topup",
            "supply",
            *PAIRED_STAGES,
            "loads",
        ),
    )
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    write(args.stage, args.work)
