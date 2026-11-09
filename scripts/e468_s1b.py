"""E468 s1 items 3-4 (python3, no pcbnew): ribbons in each part's escape zone, via pitch/size, J5/J6 approach. Reads runs/builder/e468/s1.json"""
import json, math, collections
rows = json.load(open("runs/builder/e468/s1.json"))
lay = json.load(open("data/trunks-e465/karabas.json"))["segments"]
by = collections.defaultdict(list)
for r in rows: by[r["comp"]].append(r)
M = 0.3


def clip_len(a, b, bb):
    n = 200; k = 0
    for i in range(n):
        t = (i + .5) / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if bb[0] - M <= x <= bb[2] + M and bb[1] - M <= y <= bb[3] + M: k += 1
    return math.dist(a, b) * k / n


out = {}
for c, L in by.items():
    bbs = [r["bbox"] for r in L if r.get("bbox")]
    bb = [min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)]
    own = {r["net"] for r in L}
    z = collections.Counter()
    for s in lay:
        l = clip_len(s["a"], s["b"], bb)
        if l > 0.05: z[s["net"] + ("*" if s["net"] in own else "")] += l
    vs = [(tuple(v), d) for r in L for v, d in zip(r["via_pos"], r["via_d"])]
    vs = list({v for v, d in vs})
    dia = sorted({d for r in L for d in r["via_d"]})
    nn = sorted(round(min(math.dist(v, w) for w in vs if w != v), 2) for v in vs) if len(vs) > 1 else []
    ap = collections.Counter()
    for r in L:
        if not r["first"]: continue
        a, b, ly = r["first"][0]
        pc = r["pc"]
        far = b if math.dist(a, pc) < math.dist(b, pc) else a
        far = a if math.dist(a, pc) > math.dist(b, pc) else b
        dx, dy = far[0] - pc[0], far[1] - pc[1]
        ang = round(math.degrees(math.atan2(dy, dx)) / 45) * 45 % 360
        cx, cy = r["comp_c"]; ox, oy = pc[0] - cx, pc[1] - cy
        side = ("E" if ox > 0 else "W") if abs(ox) >= abs(oy) else ("S" if oy > 0 else "N")
        ap[f"{ang}deg(pad side {side}, {ly})"] += 1
    out[c] = dict(bbox=[round(x, 1) for x in bb], zone_mm=[round(bb[2] - bb[0], 1), round(bb[3] - bb[1], 1)],
                  ribbons={k: round(v, 1) for k, v in z.most_common(12)}, via_dia=dia, via_nn_pitch=nn, approach=dict(ap))
json.dump(out, open("runs/builder/e468/s1b.json", "w"), indent=1)
for c, o in out.items():
    print(c, o["zone_mm"], "dia", o["via_dia"], "nn", o["via_nn_pitch"][:6], o["approach"])
    print("   ribbons", o["ribbons"])
