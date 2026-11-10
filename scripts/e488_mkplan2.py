import json, math, os
R = "/home/advait/pcb-sandbox/"
KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]; KEY = "1efb10c525127ea8.json"
base = json.load(open(R + "runs/builder/e487/plans/C/" + KEY))
best = json.load(open(R + "runs/builder/e488/rule2/10_0_2.json"))
pads = json.load(open(R + "runs/builder/e488/pads2.json"))
out = dict(base)
out["segments"] = [s for s in base["segments"] if s["net"] not in KK] + best["segments"]
out["vias"] = [v for v in base["vias"] if v["net"] not in KK] + best["vias"]
d = R + "data/trunks-e488-rule/"; os.makedirs(d, exist_ok=True); json.dump(out, open(d + KEY, "w"))
res = {}
for n in KK:
    P = [p for p in pads if p["net"] == n]; S = [s for s in best["segments"] if s["net"] == n]
    par = list(range(len(P) + len(S)))
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for i, p in enumerate(P):
        for j, s in enumerate(S):
            if any(math.dist((p["x"], p["y"]), e) < 0.05 for e in (s["a"], s["b"])): par[f(i)] = f(len(P) + j)
    for i, a in enumerate(S):
        for j, b in enumerate(S):
            if i < j and a["layer"] == b["layer"] and any(math.dist(x, y) < 0.05 for x in (a["a"], a["b"]) for y in (b["a"], b["b"])): par[f(len(P) + i)] = f(len(P) + j)
    res[n[-3:]] = dict(pads=len(P), groups=len({f(i) for i in range(len(P))}), segs=len(S))
print(res, "segs", len(out["segments"]), "vias", len(out["vias"]), "base", len(base["segments"]), len(base["vias"]))
