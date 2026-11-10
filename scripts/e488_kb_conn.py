"""E488 s1: check the karabas designer bus copper in data/trunks-e488 joins every pad of each net (union-find, 0.05 mm, layers), vs input pads."""
import json, math, subprocess, collections
R = "/home/advait/pcb-sandbox/"
subprocess.run(["/usr/bin/python3", R + "scripts/e488_pads.py", R + "runs/builder/e381/karabas/input.kicad_pcb", R + "runs/builder/e488/kb_pads.json"], check=True, capture_output=True)
pads = json.load(open(R + "runs/builder/e488/kb_pads.json"))
plan = json.load(open(R + "data/trunks-e488/c82febb9497cd46e.json"))
NETS = ["/KB4", "/KB5", "/KB6", "/KB7", "/D3", "/D4", "/D5", "/D6", "/SPECIAL", "/MAGIC", "/TURBO"]
print("via dia/drill", sorted({(v["dia"], v["drill"]) for v in plan["vias"] if v["net"] in NETS}), "seg w", sorted({s["w"] for s in plan["segments"] if s["net"] in NETS}))
res = {}
for n in NETS:
    P = [p for p in pads if p["net"] == n]
    nodes = []  # (x, y, layer-set)
    par = {}
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    items = []
    for p in P:
        items.append(("pad", p["x"], p["y"], {"F.Cu", "B.Cu"} if p["th"] else {"F.Cu"}, max(p["w"], p["h"]) / 2))
    for s in plan["segments"]:
        if s["net"] == n:
            items.append(("seg", s["a"], s["b"], {s["layer"]}, s["w"] / 2))
    for v in plan["vias"]:
        if v["net"] == n:
            items.append(("via", v["x"], v["y"], {"F.Cu", "B.Cu"}, v["dia"] / 2))
    for i in range(len(items)):
        par[i] = i
    def pts(it):
        return [tuple(it[1]), tuple(it[2])] if it[0] == "seg" else [(it[1], it[2])]
    def d_pt_seg(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            A, B = items[i], items[j]
            if not (A[3] & B[3]) or (A[0] != "seg" and B[0] != "seg"):
                if not (A[0] != "seg" and B[0] != "seg" and A[3] & B[3] and math.dist((A[1], A[2]), (B[1], B[2])) < 0.1):
                    continue
            if A[0] == "seg" and B[0] == "seg":
                ok = any(math.dist(p, q) < 0.05 for p in pts(A) for q in pts(B))
            elif A[0] == "seg":
                ok = d_pt_seg((B[1], B[2]), A[1], A[2]) <= B[4] + 0.05 if False else min(math.dist((B[1], B[2]), p) for p in pts(A)) <= B[4] + 0.05
            elif B[0] == "seg":
                ok = min(math.dist((A[1], A[2]), p) for p in pts(B)) <= A[4] + 0.05
            else:
                ok = math.dist((A[1], A[2]), (B[1], B[2])) < 0.1
            if ok:
                par[f(i)] = f(j)
    padroots = {f(i) for i, it in enumerate(items) if it[0] == "pad"}
    if len(padroots)>1:
        g=collections.defaultdict(list)
        for i,it in enumerate(items):
            if it[0]=="pad": g[f(i)].append((P[i]["ref"],P[i]["pad"],round(it[1]),round(it[2])))
        print(n,[v for v in g.values()])
    res[n] = dict(pads=len(P), pad_groups=len(padroots), segs=sum(1 for it in items if it[0] == "seg"), vias=sum(1 for it in items if it[0] == "via"))
bad = [n for n, r in res.items() if r["pad_groups"] > 1]
print(json.dumps(res)[:900]); print("nets not joined:", bad)
json.dump(res, open(R + "runs/builder/e488/kb_conn.json", "w"))
