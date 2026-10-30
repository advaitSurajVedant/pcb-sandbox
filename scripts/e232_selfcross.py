"""E232: per bundle, crossings between its own wires (top view, any layer), ours vs designer; vias near ours."""
import importlib.util, json, glob, math, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)

def inter(a, b):
    def o(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)
    d1 = o(*a[:2], *a[2:4], *b[:2]); d2 = o(*a[:2], *a[2:4], *b[2:4])
    d3 = o(*b[:2], *b[2:4], *a[:2]); d4 = o(*b[:2], *b[2:4], *a[2:4])
    if d1 * d2 < 0 and d3 * d4 < 0:
        t = d3 / (d3 - d4)
        return (a[0] + t * (a[2] - a[0]), a[1] + t * (a[3] - a[1]))
    return None

def crossings(by, nets):
    out = []
    for i, n in enumerate(nets):
        for m in nets[i + 1:]:
            for s in by.get(n, []):
                for t in by.get(m, []):
                    p = inter(s, t)
                    if p:
                        out.append(p)
    return out

def cluster(pts, r=0.5):
    cl = []
    for p in pts:
        if not any(math.hypot(p[0] - q[0], p[1] - q[1]) < r for q in cl):
            cl.append(p)
    return cl

rows, tot = [], dict(bundles=0, oc=0, dc=0, ov=0, dv=0, near=0, wires=0, multi=0)
for f in sorted(glob.glob("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/*.json")):
    a = json.load(open(f))
    if a.get("clean") or "routed" not in a:
        continue
    b = ap.parse_board(Path(a["routed"])); bi = ap.parse_board(Path(a["input"]))
    dpath = a.get("designer")
    d = ap.parse_board(Path(dpath)) if dpath and Path(dpath).exists() else None
    seg_in = ap.ratsnest(bi, max_pads=5000)
    bund = ap.find_bundles(bi, a["input"], seg_in)
    ob, db = ap._segs_by_net(b), (ap._segs_by_net(d) if d else {})
    r = dict(board=a["board"].split("__")[-1][:22], bundles=len(bund), oc=0, dc=0, ov=0, dv=0, near=0, multi=0)
    for bd in bund:
        nets = bd["nets"]
        oc = cluster(crossings(ob, nets)); dc = cluster(crossings(db, nets)) if d else []
        ov = [v for v in b["vias"] if b["nets"][v[4]] in nets]
        dv = [v for v in d["vias"] if d["nets"][v[4]] in nets] if d else []
        near = sum(1 for v in ov if any(math.hypot(v[0] - c[0], v[1] - c[1]) <= 1.0 for c in oc))
        r["oc"] += len(oc); r["dc"] += len(dc); r["ov"] += len(ov); r["dv"] += len(dv); r["near"] += near
        r["multi"] += len(oc) >= 3 and len(dc) == 0
        if r["board"].startswith("P8000") or "P8000" in a["board"]:
            print(a["board"], nets[:3], "ours", len(oc), "des", len(dc), "vias", len(ov), len(dv))
    rows.append(r)
    for k in ("bundles", "oc", "dc", "ov", "dv", "near", "multi"):
        tot[k if k != "bundles" else "bundles"] += r[k]
    print(r)
print("TOTAL", tot)
json.dump(dict(rows=rows, total=tot), open("runs/builder/e232.json", "w"))
