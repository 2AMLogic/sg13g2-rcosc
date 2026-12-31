import json, sys, re
from itertools import product
from pathlib import Path
sys.path.insert(0, "sim/held-code")
import held_code as h
from attribution import device
base = Path("design/rcosc_core.spice").read_text()
codes = h.read_codes(Path("sim/held-code/records/20261231-160500-d96dd31/codes.json"))
CORNERS = [("tt","typ","typ"),("ss","wcs","wcs"),("ss","typ","typ"),("sf","typ","typ"),
           ("sf","wcs","typ"),("ff","wcs","typ"),("ff","bcs","wcs"),("fs","wcs","wcs")]
PTS = [(1.08,-40),(1.08,25),(1.08,125),(1.2,25),(1.32,-40),(1.32,125)]
def edit(t, **devs):
    for n, p in devs.items():
        t = device(t, n, **p)
    return t
def run(cands, W):
    W = Path(W)
    entries = []
    for (name, text), c, (v, T) in product(cands.items(), CORNERS, PTS):
        entries.append((f"{name}--{h.point_id(c, codes[c], v, T)}", h.screen_deck(text, c, codes[c], v, T, "2.4u")))
    h.write_request(W, entries, 600)
    for n, t in cands.items():
        (W / f"cand-{n}.txt").write_text(t)
    r = json.loads((W/"request.json").read_text()); r["options"]["max_workers"] = 8
    (W/"request.json").write_text(json.dumps(r))
def grade(W):
    W = Path(W)
    res = {}
    for unit in (W/"out").iterdir():
        if "--" not in unit.name or not (unit/"stdout.bin").exists(): continue
        n, pid = unit.name.split("--", 1)
        log = (unit/"stdout.bin").read_text(errors="replace")
        m = {k: re.findall(rf"^{k}\s*=\s*(\S+)", log, re.M) for k in ("rise10","rise30","idd")}
        c, code, v, T = h.parse_id(pid)
        f = 20/(float(m["rise30"][0])-float(m["rise10"][0])) if m["rise30"] else float("nan")
        res.setdefault(n, {})[(c, v, T)] = (f, abs(float(m["idd"][0])) if m["idd"] else 0)
    for n, d in sorted(res.items()):
        errs = [(f/d[(c,1.2,25)][0]-1, "-".join(c), v, T) for (c,v,T),(f,_) in d.items() if (c,1.2,25) in d]
        lo, hi = min(errs), max(errs)
        nom = d.get((CORNERS[0],1.2,25), (0,0))
        print(f"{n:14} lo {lo[0]*100:+.2f} {lo[1:]}  hi {hi[0]*100:+.2f} {hi[1:]}  f={nom[0]/1e6:.2f} idd={nom[1]*1e6:.0f}uA pts={len(d)}")
if __name__ == "__main__":
    L = lambda **k: edit(base, **k)
    cands = {
     "base": base,
     "rb80": L(XRb={"l":"80u"}),
     "rb60": L(XRb={"l":"60u"}),
     "tail2": L(XMh3={"w":"20u"}, XMl3={"w":"40u"}),
     "st2": L(XMh6={"w":"4u"}, XMh7={"w":"10u"}),
     "drv2": L(XMd2p={"w":"32u"}, XMd2n={"w":"16u"}),
     "latch2": L(**{f"XMq{i}":{"w":"4u" if i in (1,2,5,6) else "2u"} for i in range(1,9)}),
     "pairw2": L(XMh1={"w":"2u"}, XMh2={"w":"2u"}, XMl1={"w":"2u"}, XMl2={"w":"2u"}),
     "rt70": L(XRt={"l":"70u"}),
     "lad60": L(XR1={"l":"60u"}, XR2={"l":"144u"}, XR3={"l":"60u"}),
     "lad74": L(XR1={"l":"74u"}, XR2={"l":"116u"}, XR3={"l":"74u"}),
     "ptail2": L(XMl3={"w":"40u"}),
    }
    run(cands, sys.argv[1])
