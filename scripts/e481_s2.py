"""E481 s2: what does each fixed bus wire / hop via hit? Writes runs/builder/e481/s2.json (+ s2_items.csv). No job.
Rules from the board's project file: Default class clearance 0.2, min_hole_clearance 0.25, min_hole_to_hole 0.25,
min_copper_edge_clearance 0.3, keepout rect on F.Cu from the DSN. Starter board has no copper at all (0 tracks/vias/zones)."""
import json, sys, math, csv, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("autopsy", R/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
W = R/"runs/builder/e478/s3/work/B-aleste"
plan = json.load(open(R/"data/trunks-e478/1efb10c525127ea8.json"))
pro = json.load(open(W/"input.kicad_pro"))["board"]["design_settings"]["rules"]
CL = 0.2; HC = pro["min_hole_clearance"]; HH = pro["min_hole_to_hole"]; EC = pro["min_copper_edge_clearance"]
KEEP = (220.3, 236.9, 36.17, 42.57)  # x0,x1,y0,y1 mm, F.Cu (from board.dsn keepout)
b = ap.parse_board(W/"input.kicad_pcb"); nm = b["nets"]
segs = [(tuple(s["a"]), tuple(s["b"]), s["layer"], s["net"], s["w"]) for s in plan["segments"] if s.get("type") == "fix"]
vias = [(v["x"], v["y"], v["net"], v["dia"], v.get("hop")) for v in plan["vias"]]
VD = 0.5  # via drill (Via[0-1]_1000:500)
def lay(l): return 1 if l == "F.Cu" else 2
def psd(p, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)
def ss(a, c, d, e):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if o(a, c, d)*o(a, c, e) < 0 and o(d, e, a)*o(d, e, c) < 0: return 0.0
    return min(psd(a, d, e), psd(c, d, e), psd(d, a, c), psd(e, a, c))
def pad_d(pt, pad):  # distance from point to pad outline (negative inside)
    x, y, w, h, ang, shape = pad[:6]
    c, s = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    dx, dy = pt[0]-x, pt[1]-y; u, v = dx*c-dy*s, dx*s+dy*c
    if shape == 1: return math.hypot(u, v)-w/2
    qx, qy = abs(u)-w/2, abs(v)-h/2
    if shape == 2 and abs(w-h) > 1e-6:  # oval: stadium
        r = min(w, h)/2; ex = max(w, h)/2-r
        if w >= h: return math.hypot(max(abs(u)-ex, 0), v)-r
        return math.hypot(u, max(abs(v)-ex, 0))-r
    return math.hypot(max(qx, 0), max(qy, 0))+min(max(qx, qy), 0)
def seg_pad(a, c, pad, w):  # gap between segment copper (width w) and pad copper
    n = max(1, int(math.dist(a, c)/0.05)); m = 1e9
    for i in range(n+1):
        t = i/n; m = min(m, pad_d((a[0]+t*(c[0]-a[0]), a[1]+t*(c[1]-a[1])), pad))
    return m-w/2
pads_by_cell = {}
for p in b["pads"]:
    pads_by_cell.setdefault((int(p[0]//5), int(p[1]//5)), []).append(p)
def near_pads(pt, r=4):
    cx, cy = int(pt[0]//5), int(pt[1]//5)
    for i in range(cx-1, cx+2):
        for j in range(cy-1, cy+2): yield from pads_by_cell.get((i, j), [])
def short(n): return n.split("/")[-1]
edge = [(b["edges"][0][i], b["edges"][0][i+1]) for i in range(0, len(b["edges"][0]), 2)]
edge.append(edge[0])
def edge_gap(a, c): return min(ss(a, c, edge[i], edge[i+1]) for i in range(len(edge)-1))
items = []  # dict: kind, idx, net, hits[(type, other, gap)], loc
for i, s in enumerate(segs): items.append({"kind": "wire", "i": i, "net": s[3], "layer": s[2], "hits": []})
for i, v in enumerate(vias): items.append({"kind": "via", "i": i, "net": v[2], "layer": "both", "hits": [], "hop": v[4]})
# pads
for it in items:
    if it["kind"] == "wire":
        a, c, l, n, w = segs[it["i"]]; pts = [a, c]
    else:
        v = vias[it["i"]]; a = c = (v[0], v[1]); l = None; n = v[2]; w = v[3]
    mid = ((a[0]+c[0])/2, (a[1]+c[1])/2); it["xy"] = mid
    seen = set()
    for p in list(near_pads(a))+list(near_pads(c)):
        if id(p) in seen: continue
        seen.add(id(p))
        if nm[p[7]] == n: continue
        if l is not None and not (p[6] & lay(l)): continue
        g = seg_pad(a, c, p, w)
        if g < CL: it["hits"].append(("other-net pad" + (" (overlap)" if g < 0 else ""), nm[p[7]], round(g, 3)))
        if p[8] > 0:  # drill of other-net pad vs our copper
            gh = ss(a, c, (p[0], p[1]), (p[0], p[1]))-w/2-p[8]/2
            if gh < HC and not (g < CL): it["hits"].append(("other-net pad hole", nm[p[7]], round(gh, 3)))
    if edge_gap(a, c)-w/2 < EC: it["hits"].append(("board edge", "", round(edge_gap(a, c)-w/2, 3)))
    if l == "F.Cu" or l is None:
        kx = [KEEP[0], KEEP[1]]; ky = [KEEP[2], KEEP[3]]
        for q in (a, c, mid):
            if kx[0]-w/2 <= q[0] <= kx[1]+w/2 and ky[0]-w/2 <= q[1] <= ky[1]+w/2: it["hits"].append(("keepout", "", 0)); break
# planned-vs-planned pairs (each pair once, recorded on both items)
pairs = []
def add_pair(i1, i2, typ, gap):
    items[i1]["hits"].append((typ, items[i2]["net"], round(gap, 3))); items[i2]["hits"].append((typ, items[i1]["net"], round(gap, 3))); pairs.append((typ, round(gap, 3)))
nw = len(segs)
for i in range(nw):
    for j in range(i+1, nw):
        if segs[i][3] == segs[j][3] or segs[i][2] != segs[j][2]: continue
        g = ss(segs[i][0], segs[i][1], segs[j][0], segs[j][1])-(segs[i][4]+segs[j][4])/2
        if g < CL: add_pair(i, j, "other-net wire" + (" (crossing/overlap)" if g < 0 else ""), g)
for k, v in enumerate(vias):
    for i in range(nw):
        s = segs[i]
        if s[3] == v[2]: continue
        g = ss((v[0], v[1]), (v[0], v[1]), s[0], s[1])-v[3]/2-s[4]/2
        if g < CL: add_pair(nw+k, i, "via copper vs other-net wire", g)
        else:
            gh = ss((v[0], v[1]), (v[0], v[1]), s[0], s[1])-VD/2-s[4]/2
            if gh < HC: add_pair(nw+k, i, "via hole vs other-net wire", gh)
    for k2 in range(k+1, len(vias)):
        u = vias[k2]
        if u[2] == v[2] and math.dist((u[0], u[1]), (v[0], v[1])) > 0.01: continue
        d = math.dist((u[0], u[1]), (v[0], v[1]))
        if d < 0.01: add_pair(nw+k, nw+k2, "co-located hole", d); continue
        if u[2] == v[2]: continue
        if d-VD < HH: add_pair(nw+k, nw+k2, "via hole-to-hole", d-VD)
        elif d-(v[3]+u[3])/2 < CL: add_pair(nw+k, nw+k2, "via copper vs via copper", d-(v[3]+u[3])/2)
# co-located same-net check (same net, same point, different via entries)
colo = []
for k in range(len(vias)):
    for k2 in range(k+1, len(vias)):
        if math.dist(vias[k][:2], vias[k2][:2]) < 0.01: colo.append((vias[k][2], vias[k2][2], vias[k][4], vias[k2][4]))
# locations: hop rows (within 3 mm of a plan via) / ribbon ends (within 3 mm of net chain end) / spread
ends = {}
for s in segs:
    for q in (s[0], s[1]): ends.setdefault(s[3], []).append(q)
def chain_ends(n):
    pts = ends[n]; cnt = {}
    for q in pts: cnt[(round(q[0], 2), round(q[1], 2))] = cnt.get((round(q[0], 2), round(q[1], 2)), 0)+1
    return [q for q, c in cnt.items() if c == 1]
cends = {n: chain_ends(n) for n in ends}
for it in items:
    if not it["hits"]: it["loc"] = "clean"; continue
    p = it["xy"]
    if it["kind"] == "via": it["loc"] = "hop via"; continue
    if any(math.dist(p, (v[0], v[1])) < 3 for v in vias): it["loc"] = "near hop (<3mm)"
    elif any(math.dist(p, q) < 3 for q in cends.get(it["net"], [])): it["loc"] = "near ribbon end (<3mm)"
    else: it["loc"] = "spread"
def cat(h): return h[0].split(" (")[0]
from collections import Counter
byt = Counter(); items_hit = Counter()
for it in items:
    ts = {cat(h) for h in it["hits"]}
    for t in ts: items_hit[t] += 1
    if not ts: items_hit["clean"] += 1
pairc = Counter(t.split(" (")[0] for t, g in pairs)
padhits = Counter(cat(h) for it in items for h in it["hits"] if h[0].startswith(("other-net pad", "board", "keepout")))
overlap = sum(1 for it in items for h in it["hits"] if "overlap" in h[0] or "crossing" in h[0])
out = {"rules": {"clearance": CL, "hole_clearance": HC, "hole_to_hole": HH, "edge": EC, "keepout": KEEP, "via_drill": VD},
       "items": {"wires": len(segs), "vias": len(vias)}, "items_with_a_hit": len(items)-items_hit["clean"], "items_by_type": dict(items_hit),
       "hit_events_by_type": dict(padhits), "plan_vs_plan_pairs": dict(pairc), "plan_vs_plan_total": len(pairs),
       "pad_edge_keepout_hit_events": sum(padhits.values()), "overlap_events_item_side": overlap,
       "colocated": colo, "loc_counts": dict(Counter(it["loc"] for it in items)),
       "wire_hits_by_loc": dict(Counter(it["loc"] for it in items if it["kind"] == "wire" and it["hits"])),
       "hit_nets": dict(Counter(short(it["net"]) for it in items if it["hits"])),
       "hit_other_nets_top": Counter(h[1] for it in items for h in it["hits"] if h[1]).most_common(6)}
json.dump(out, open(R/"runs/builder/e481/s2.json", "w"), indent=1, default=str)
with open(R/"runs/builder/e481/s2_items.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["kind", "idx", "net", "layer", "x", "y", "loc", "hits"])
    for it in items: w.writerow([it["kind"], it["i"], short(it["net"]), it["layer"], round(it["xy"][0], 2), round(it["xy"][1], 2), it["loc"], "; ".join(f"{h[0]}:{short(h[1])}:{h[2]}" for h in it["hits"])])
print(json.dumps({k: out[k] for k in ("items_with_a_hit", "items_by_type", "plan_vs_plan_pairs", "pad_edge_keepout_hit_events", "colocated", "loc_counts", "wire_hits_by_loc")}))
