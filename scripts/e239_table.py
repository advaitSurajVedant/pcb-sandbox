"""E239 step 1: per bus table (laid, spine distance to the designer's wire, vias, first fail) -> stdout (<= 20 lines)"""
import collections
import json
import math

S = json.load(open("runs/builder/e239S/trace.json"))["twopass"]
rep = {r["bus"]: r for r in json.load(open("runs/builder/e239S/plan/spine_report.json"))}
des = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
mine = json.load(open("runs/builder/e239S/plan/plan.json"))["bundles"]
fails = collections.defaultdict(list)
for ln in open("runs/builder/e239S/last_stdout.txt"):
    if ln.startswith("DIRECTFAIL"):
        fails[ln.split()[1]].append(ln.split()[-2] if ln.split()[-1][0] in "DX" or "/" in ln.split()[-1] else ln.split()[-1])
by = collections.defaultdict(lambda: [0, 0])
for x in S:
    by[x["bundle"]][0] += x["laid"]
    by[x["bundle"]][1] += 1


def dist(a, b):
    """mean distance (mm) of a's points (sampled every 1 mm) to b's polyline points"""
    pts = []
    for u, v in zip(a, a[1:]):
        m = max(int(math.dist(u[:2], v[:2])), 1)
        pts += [(u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m) for q in range(m)]
    bb = []
    for u, v in zip(b, b[1:]):
        m = max(int(math.dist(u[:2], v[:2]) / 0.5), 1)
        bb += [(u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m) for q in range(m)]
    return sum(min(math.dist(p, q) for q in bb) for p in pts) / max(len(pts), 1)


for gk in list(range(9)) + [None]:
    ix = [k for k, w in enumerate(mine) if w["bundle"] == gk]
    if not ix:
        continue
    if gk is None:
        r = {"why": "single", "vias": "-", "order_ok": "-"}
        d = [round(dist(mine[k]["dpts"], des[k]["dpts"]), 1) if mine[k]["dpts"] else None for k in ix]
        print("singles", by[gk], "dist", d)
        continue
    r = rep[str(gk)]
    d = dist(mine[ix[0]]["dpts"], des[ix[0]]["dpts"]) if mine[ix[0]]["dpts"] else None
    kinds = collections.Counter(c for k in ix for c in fails.get(mine[k]["nets"][0], []))
    print("bus", gk, "n", r["n"], "laid", by[gk][0], "spine", r["why"], "vias", r.get("vias"), "order_ok", r.get("order_ok"),
          "dist_to_designer", None if d is None else round(d, 1), "directfail", dict(kinds))
