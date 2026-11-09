"""E465 step 6: per arm, per snapshot: side-by-side mm per set and ribbon segments present. Writes runs/builder/e465/s6.json"""
import importlib.util, json, math, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("ap", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
SETS = {("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")}
W = R / "runs/builder/e465/s4/work"
lay = R / "runs/builder/e465/lay.kicad_pcb"
inp = W / "plain/input.kicad_pcb"


def sbs(path):
    r = ap.bundles_only(str(inp), str(path), None)
    out, seen = {}, set()
    for x in r["list"]:
        k = (x["a"], x["b"])
        if k in SETS and k not in seen:
            seen.add(k)
            out["%s-%s" % k] = x["ours_mm"]
    return out


bl = ap.bundles_only(str(inp))["list"]
net2set = {}
for x in bl:
    k = (x["a"], x["b"])
    if k in SETS:
        for n in x["nets"]:
            net2set.setdefault(n, "%s-%s" % k)
bb = ap.parse_board(lay)
rib = [(bb["nets"][t[6]], t[0], t[1], t[2], t[3], t[5]) for t in bb["tracks"]]


def present(path):
    b = ap.parse_board(path)
    by = {}
    for t in b["tracks"]:
        by.setdefault((b["nets"][t[6]], t[5]), []).append(t)
    res = {}
    for n, x1, y1, x2, y2, ly in rib:
        s = net2set.get(n, "?")
        ok = False
        for t in by.get((n, ly), ()):
            if (math.hypot(t[0] - x1, t[1] - y1) < .01 and math.hypot(t[2] - x2, t[3] - y2) < .01) or \
               (math.hypot(t[0] - x2, t[1] - y2) < .01 and math.hypot(t[2] - x1, t[3] - y1) < .01):
                ok = True
                break
        d = res.setdefault(s, [0, 0])
        d[1] += 1
        d[0] += ok
    return res


out = {"lay": {"sbs": sbs(lay), "present": present(lay)}, "unmapped": sorted({r[0] for r in rib if r[0] not in net2set})}
for arm in ("e465", "e465mov", "plain"):
    out[arm] = {}
    snaps = ["input.kicad_pcb"] + ["stages/" + p.name for p in sorted((W / arm / "stages").glob("*.kicad_pcb"))] + ["routed.kicad_pcb"]
    for s in snaps:
        p = W / arm / s
        out[arm][s] = {"sbs": sbs(p)} if arm == "plain" else {"sbs": sbs(p), "present": present(p)}
json.dump(out, open(R / "runs/builder/e465/s6.json", "w"))
print("ok")
