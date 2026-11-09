"""E475 s2 check: the plan (data/trunks-e475/karabas.json) on the karabas input. usage: python3 scripts/e475_check.py [plan.json]
Builds runs/builder/e475/s2/plan_board.kicad_pcb (input + plan copper), then: loose ends (a wire end not on a pad of its net / via),
pad hits (copper of another net touching a pad), clash pairs (copper of different nets closer than 0.2 mm, true shapes), side by side mm
(tools/autopsy.py bundles_only), and the DSN test: export DSN, trunk_fix.apply with the plan, count fixed wires/vias. Needs pcbnew."""
import json, sys, os, math, importlib.util
import pcbnew
B = "runs/structure-freeze/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/"
PLAN = sys.argv[1] if len(sys.argv) > 1 else "data/trunks-e475/karabas.json"
OD = "runs/builder/e475/s2/"
os.makedirs(OD, exist_ok=True)
CLR = 0.2
plan = json.load(open(PLAN))
b = pcbnew.LoadBoard(B + "input.kicad_pcb")
mm = pcbnew.ToMM
nm = lambda v: int(round(v * 1e6))
for e in plan["segments"]:
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(nm(e["a"][0]), nm(e["a"][1])))
    t.SetEnd(pcbnew.VECTOR2I(nm(e["b"][0]), nm(e["b"][1])))
    t.SetWidth(nm(e["w"]))
    t.SetLayer(b.GetLayerID(e["layer"]))
    t.SetNet(b.FindNet(e["net"]))
    b.Add(t)
for e in plan.get("vias", []):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(nm(e["x"]), nm(e["y"])))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetWidth(nm(e["dia"]))
    v.SetDrill(nm(e["drill"]))
    v.SetNet(b.FindNet(e["net"]))
    b.Add(v)
pcbnew.SaveBoard(OD + "plan_board.kicad_pcb", b)
tr = list(b.GetTracks())
pads = list(b.GetPads())
isvia = lambda t: t.GetClass() == "PCB_VIA"


def shape_dist(a, c, layer):
    sa = a.GetEffectiveShape(layer)
    sc = c.GetEffectiveShape(layer)
    return mm(sa.Collide(sc, 10 ** 9, None, None) and 0 or 0) if False else None


def clr(a, c, layer):
    sa, sc = a.GetEffectiveShape(layer), c.GetEffectiveShape(layer)
    return sa.Collide(sc, nm(CLR))  # True when closer than CLR (or touching)


def on(t, l):
    return t.IsOnLayer(l)


# loose ends: each end of a segment must be on a pad of its net on that layer, a via of its net, or another segment end of its net
ends = 0
loose = []
for t in tr:
    if isvia(t):
        continue
    for p in (t.GetStart(), t.GetEnd()):
        ok = any(q.GetNetname() == t.GetNetname() and q.IsOnLayer(t.GetLayer()) and q.HitTest(p) for q in pads)
        ok = ok or any(isvia(u) and u.GetNetname() == t.GetNetname() and u.HitTest(p) for u in tr)
        ok = ok or any((not isvia(u)) and u is not t and u.GetNetname() == t.GetNetname() and u.GetLayer() == t.GetLayer()
                       and (u.GetStart() == p or u.GetEnd() == p) for u in tr)
        if not ok:
            loose.append((t.GetNetname(), round(mm(p.x), 2), round(mm(p.y), 2)))
pad_hits = []
for t in tr:
    for q in pads:
        if q.GetNetname() == t.GetNetname():
            continue
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            if t.IsOnLayer(l) and q.IsOnLayer(l) and clr(t, q, l):
                pad_hits.append((t.GetNetname(), q.GetNetname(), q.GetParentFootprint().GetReference() + q.GetNumber()))
                break
clash = []
for i in range(len(tr)):
    for j in range(i + 1, len(tr)):
        a, c = tr[i], tr[j]
        if a.GetNetname() == c.GetNetname():
            continue
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            if a.IsOnLayer(l) and c.IsOnLayer(l) and clr(a, c, l):
                clash.append((a.GetNetname(), c.GetNetname(), "via" if isvia(a) or isvia(c) else "wire", round(mm(a.GetStart().x), 2), round(mm(a.GetStart().y), 2)))
                break
# side by side
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = ap
spec.loader.exec_module(ap)
des = B + "reference.kicad_pcb"
r = ap.bundles_only(B + "input.kicad_pcb", OD + "plan_board.kicad_pcb", des)
sbs = {}
for x in r["list"]:
    k = (x["a"], x["b"])
    if k in (("J5", "RN5"), ("RN5", "U6")) and k not in sbs:
        sbs[k] = x["ours_mm"]
# DSN test
sys.path.insert(0, ".")
dsn = OD + "input.dsn"
pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(B + "input.kicad_pcb"), dsn)
os.environ["E329_TRUNK_TYPE"] = "fix"
from router.fr_keepout import trunk_fix
text, info = trunk_fix.apply(open(dsn).read(), plan)
open(OD + "with_fixed.dsn", "w").write(text)
nfix = text.count("(type fix)")
wires = len(plan.get("wires", []))
out = dict(plan_wires=plan["stats"]["wires_laid"], segments=len(plan["segments"]), vias=len(plan.get("vias", [])),
           sbs={"%s-%s" % k: v for k, v in sbs.items()}, sbs_sum=round(sum(sbs.values()), 1), loose_ends=len(loose), pad_hits=len(pad_hits),
           clash_pairs=len(clash), clash_via=sum(1 for c in clash if c[2] == "via"), dsn_info=info, dsn_fixed_items=nfix)
json.dump(dict(out, loose=loose, pad_hits=pad_hits, clash=clash), open(OD + "check.json", "w"), indent=1)
print(json.dumps(out))
