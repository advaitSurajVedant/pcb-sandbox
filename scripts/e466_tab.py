"""E466 s1: table A (our loose ends vs same-net pads) and table B (designer pin-end geometry). Run with /usr/bin/python3"""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
ends = json.load(open("runs/builder/e465/s9_ends.json"))
ours = pcbnew.LoadBoard("runs/builder/e465/s8/locked.kicad_pcb")
des = pcbnew.LoadBoard("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
COMP = ("U2", "U1", "U6", "RN5", "J5", "J6")


def pxy(p):
    return (mm(p.GetPosition().x), mm(p.GetPosition().y))


A = []
for e in ends:
    nm = e["net"]
    best = None
    for p in ours.GetPads():
        if p.GetNetname() != nm:
            continue
        d = math.dist(pxy(p), e["end"])
        if best is None or d < best[0]:
            best = (d, p)
    if not best:
        continue
    d, p = best
    ref = p.GetParentFootprint().GetReference()
    A.append(dict(net=nm, layer=e["layer"], end=e["end"], pad=ref + "." + p.GetNumber(), d=round(d, 2),
                  padtype="th" if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else "smd",
                  padlayer=ours.GetLayerName(p.GetLayer()), comp=ref))


def rule(a):
    if a["padtype"] == "smd" and a["padlayer"] != a["layer"]:
        return "layer change needed (SMD pad on F.Cu, ribbon on B.Cu)"
    if a["d"] >= 1.5:
        return "lay start/end offset 1.5-4 mm outside pin row, no fan stub"
    return "pad-hit trim (fit() shortens lane end)"


for a in A:
    a["rule"] = rule(a)
tabA = collections.Counter((a["rule"], a["comp"]) for a in A)

dp = {}
for p in des.GetPads():
    dp[(p.GetParentFootprint().GetReference(), p.GetNumber())] = p
tr = list(des.GetTracks())
vias = [t for t in tr if t.GetClass() == "PCB_VIA"]
segs = [t for t in tr if t.GetClass() == "PCB_TRACK"]
rows = []
for a in A:
    if a["comp"] not in COMP:
        continue
    ref, num = a["pad"].split(".")
    p = dp.get((ref, num))
    if p is None or p.GetNetname() != a["net"]:
        c2 = [q for (r, n), q in dp.items() if r == ref and q.GetNetname() == a["net"]]
        if not c2:
            continue
        p = c2[0]
    c = pxy(p)
    pl = des.GetLayerName(p.GetLayer())
    vs = sorted(((math.dist((mm(v.GetPosition().x), mm(v.GetPosition().y)), c), v) for v in vias if v.GetNetname() == a["net"]), key=lambda x: x[0])
    d1, v = vs[0] if vs else (None, None)
    stub = sum(mm(s.GetLength()) for s in segs if s.GetNetname() == a["net"] and s.GetLayer() == p.GetLayer() and
               min(math.dist((mm(s.GetStart().x), mm(s.GetStart().y)), c), math.dist((mm(s.GetEnd().x), mm(s.GetEnd().y)), c)) < (d1 or 0) + 0.1)
    rows.append(dict(net=a["net"], pad=ref + "." + num, padlayer=pl, first_via_d=round(d1, 2) if d1 else None,
                     stub=round(stub, 2), via=[round(mm(v.GetDrill()), 2), round(mm(v.GetWidth(pcbnew.F_Cu)), 2)] if v else None,
                     vxy=[round(mm(v.GetPosition().x), 2), round(mm(v.GetPosition().y), 2)] if v else None,
                     pxy=[round(c[0], 2), round(c[1], 2)]))
byc = collections.defaultdict(list)
for r in rows:
    byc[r["pad"].split(".")[0]].append(r)
summ = {}
for c, rs in byc.items():
    vv = [r for r in rs if r["vxy"]]
    ds = [r["first_via_d"] for r in vv]
    xs = [r["vxy"] for r in vv]
    if xs:
        ax = 0 if (max(x[0] for x in xs) - min(x[0] for x in xs)) > (max(x[1] for x in xs) - min(x[1] for x in xs)) else 1
        ss = sorted(xs, key=lambda q: q[ax])
        gaps = [round(abs(q[ax] - p_[ax]), 2) for p_, q in zip(ss, ss[1:])]
        perp = sorted({round(x[1 - ax], 1) for x in xs})
    else:
        gaps, perp = [], []
    summ[c] = dict(n=len(rs), with_via=len(vv), via_d=[min(ds), max(ds)] if ds else None,
                   via_size=sorted({tuple(r["via"]) for r in vv}), pad_layers=sorted({r["padlayer"] for r in rs}),
                   stub_med=sorted(r["stub"] for r in rs)[len(rs) // 2], gap_min=min(gaps) if gaps else None, perp_rows=len(perp))
ov = [(round(mm(v.GetDrill()), 2), round(mm(v.GetWidth(pcbnew.F_Cu)), 2)) for v in ours.GetTracks() if v.GetClass() == "PCB_VIA"]
json.dump(dict(A=A, tabA={"%s | %s" % k: v for k, v in tabA.items()}, B=rows, Bsum=summ, our_via=collections.Counter(ov).most_common(3)),
          open("runs/builder/e466/s1.json", "w"), indent=0)
for k, v in sorted(tabA.items()):
    print(v, k)
for c, s in summ.items():
    print(c, s)
print("ours via", collections.Counter(ov).most_common(2))
