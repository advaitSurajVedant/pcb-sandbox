import json, math, sys, collections
import numpy as np
R = "/home/advait/pcb-sandbox/"
pads = json.load(open(R + "runs/builder/e488/pads.json"))
KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]
KEY = "1efb10c525127ea8.json"
SRC = {"designer": "data/trunks-e484/", "E485B": "data/trunks-e485-F/", "E381": "runs/builder/e381/aleste/plan/"}
bynet = collections.defaultdict(list)
for p in pads:
    bynet[p["net"]].append(p)


def mst(ps):
    if len(ps) < 2:
        return []
    E = []
    d = {i: (math.dist((ps[0]["x"], ps[0]["y"]), (q["x"], q["y"])), 0) for i, q in enumerate(ps) if i}
    while d:
        i = min(d, key=lambda k: d[k][0]); j = d[i][1]; E.append((j, i)); del d[i]
        for k in d:
            dd = math.dist((ps[i]["x"], ps[i]["y"]), (ps[k]["x"], ps[k]["y"]))
            if dd < d[k][0]:
                d[k] = (dd, i)
    return [((ps[a]["x"], ps[a]["y"]), (ps[b]["x"], ps[b]["y"]), ps[a]["net"]) for a, b in E]


CONN = {}
for n, ps in bynet.items():
    if n and not n.startswith("unconnected") and "GND" not in n and n not in KK:
        CONN[n] = mst(ps)
CL = [c for v in CONN.values() for c in v]


def segx(p, q, a, b):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p, q, a) * o(p, q, b) < 0 and o(a, b, p) * o(a, b, q) < 0


def crossers(segs):
    s = set()
    for a, b, n in CL:
        for p, q in segs:
            if segx(p, q, a, b):
                s.add((a, b)); break
    return s


def dist_pt_seg(pt, p, q):
    p, q, pt = map(np.array, (p, q, pt)); d = q - p; L = d @ d
    t = 0 if L == 0 else max(0, min(1, (pt - p) @ d / L))
    return float(np.linalg.norm(pt - (p + t * d)))


def plen(segs):
    return sum(math.dist(p, q) for p, q in segs)


if __name__ == "__main__":
    out = {}
    print("conns", len(CL), {n[-3:]: len(bynet[n]) for n in KK})
    for name, d in SRC.items():
        pl = json.load(open(R + d + KEY)); out[name] = {}
        for n in KK:
            ss = [s for s in pl["segments"] if s["net"] == n]
            vv = [v for v in pl.get("vias", []) if v["net"] == n]
            allsegs = [(tuple(s["a"]), tuple(s["b"])) for s in ss]
            xs = [c[0] for s in allsegs for c in s]; ys = [c[1] for s in allsegs for c in s]
            lay = collections.Counter()
            for s in ss:
                lay[s["layer"]] += math.dist(s["a"], s["b"])
            ss2 = sorted(ss, key=lambda s: (s["a"][0] + s["b"][0]))
            st = []
            for s in ss2:
                if st and st[-1]["layer"] == s["layer"]:
                    st[-1]["segs"].append(s)
                else:
                    st.append(dict(layer=s["layer"], segs=[s]))
            rows = []
            for k in st:
                sg = [(tuple(s["a"]), tuple(s["b"])) for s in k["segs"]]
                if plen(sg) < 3:
                    continue
                xx = [c[0] for s in sg for c in s]; yy = [c[1] for s in sg for c in s]
                npad = sum(1 for p in pads if p["net"] != n and min(dist_pt_seg((p["x"], p["y"]), a, b) for a, b in sg) - max(p["w"], p["h"]) / 2 < 1.0)
                rows.append(dict(layer=k["layer"], bbox=[round(min(xx)), round(min(yy)), round(max(xx)), round(max(yy))], mm=round(plen(sg), 1), crossers=len(crossers(sg)), pads1mm=npad))
            out[name][n[-3:]] = dict(layer_mm={k: round(v, 1) for k, v in lay.items()}, vias=len(vv), len_mm=round(plen(allsegs), 1),
                                     bbox=[round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))] if xs else None,
                                     crossers=len(crossers(allsegs)), n_stretch=len(rows), stretches=rows[:14])
    json.dump(out, open(R + "runs/builder/e488/s1_table.json", "w"))
    for name in out:
        for n, v in out[name].items():
            print(name, n, v["len_mm"], v["layer_mm"], "vias", v["vias"], "cross", v["crossers"], "st", v["n_stretch"], v["bbox"])
