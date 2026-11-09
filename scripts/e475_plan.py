"""E475 s2: build the karabas plan (fixed pin-to-pin wires for J5-RN5 and RN5-U6 only) from the s1 lay board.
A wire = copper component (segments joined at ends, vias join layers) whose pad refs are exactly {J5,RN5} or {RN5,U6}.
usage: python3 scripts/e475_plan.py [--drop 3,7] (wire ids from the plan's "wires" list to leave to Freerouting); needs pcbnew.
Writes data/trunks-e475/karabas.json (segments, vias: the format trunk_fix.apply reads) and prints one JSON line."""
import json, sys, os, math
import pcbnew
LAY = "runs/builder/e475/s1/rowH8/lay.kicad_pcb"
SETS = [{"J5", "RN5"}, {"RN5", "U6"}]
OUT = "data/trunks-e475/karabas.json"
drop_ids = set(int(x) for x in sys.argv[sys.argv.index("--drop") + 1].split(",") if x) if "--drop" in sys.argv else set()
b = pcbnew.LoadBoard(LAY)
mm = pcbnew.ToMM
pads = list(b.GetPads())
items = []
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = (mm(t.GetPosition().x), mm(t.GetPosition().y))
        items.append(dict(k="v", net=t.GetNetname(), a=p, b=p, w=mm(t.GetWidth()), dr=mm(t.GetDrillValue()), lay=None, li=None))
    else:
        items.append(dict(k="s", net=t.GetNetname(), a=(mm(t.GetStart().x), mm(t.GetStart().y)), b=(mm(t.GetEnd().x), mm(t.GetEnd().y)),
                          w=mm(t.GetWidth()), lay=b.GetLayerName(t.GetLayer()), li=t.GetLayer()))
n = len(items)
par = list(range(n))


def f(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


def near(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1]) < 0.003


for i in range(n):
    for j in range(i + 1, n):
        x, y = items[i], items[j]
        if x["net"] != y["net"]:
            continue
        if x["k"] == "s" and y["k"] == "s" and x["lay"] != y["lay"]:
            continue
        for p in (x["a"], x["b"]):
            if any(near(p, q) for q in (y["a"], y["b"])):
                v = pcbnew.VECTOR2I(int(round(p[0] * 1e6)), int(round(p[1] * 1e6)))
                lyr = x["li"]
                if x["k"] == "s" and y["k"] == "s" and any(pd.GetNetname() == x["net"] and pd.IsOnLayer(lyr) and pd.HitTest(v) for pd in pads):
                    continue  # two wires meet on a shared pad: they stay two wires
                par[f(i)] = f(j)
                break
comps = {}
for i in range(n):
    comps.setdefault(f(i), []).append(i)
keep, wid, info = [], 0, []
DBG = []
for ids in comps.values():
    refs = set()
    for i in ids:
        it = items[i]
        for p in (it["a"], it["b"]):
            v = pcbnew.VECTOR2I(int(round(p[0] * 1e6)), int(round(p[1] * 1e6)))
            for pad in pads:
                if pad.GetNetname() == it["net"] and pad.HitTest(v) and (it["k"] == "v" or pad.IsOnLayer(it["li"])):
                    refs.add(pad.GetParentFootprint().GetReference())
    DBG.append(tuple(sorted(refs)))
    if refs in SETS:
        wid += 1
        info.append([wid, items[ids[0]]["net"], sorted(refs)])
        if wid in drop_ids:
            continue
        keep += [items[i] for i in ids]
segs = [dict(net=e["net"], layer=e["lay"], w=e["w"], a=[round(e["a"][0], 4), round(e["a"][1], 4)], b=[round(e["b"][0], 4), round(e["b"][1], 4)])
        for e in keep if e["k"] == "s"]
vias = [dict(net=e["net"], x=e["a"][0], y=e["a"][1], dia=e["w"], drill=e["dr"]) for e in keep if e["k"] == "v"]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
st = dict(wires_in_sets=wid, wires_laid=wid - len(drop_ids), segments=len(segs), vias=len(vias), dropped=sorted(drop_ids))
json.dump(dict(stats=st, segments=segs, vias=vias, wires=info), open(OUT, "w"))
print(json.dumps(st))
import collections
print(collections.Counter(DBG).most_common(12))
