"""E329: trunk segments kept (exact) / moved (net has other copper where segment was) / ripped, in a snapshot.
usage: /usr/bin/python3 e329_count.py <board.kicad_pcb> [kept.json]"""
import json, sys
import pcbnew
kj = sys.argv[2] if len(sys.argv) > 2 else "runs/builder/e322_s3/kept.json"
k = json.load(open(kj))
b = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: round(v / 1e6, 3)
have = {}
for t in b.GetTracks():
    if t.GetClass() != "PCB_TRACK":
        continue
    l = b.GetLayerName(t.GetLayer())
    a, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
    have[(t.GetNetname(), l, min(a, e), max(a, e))] = 1
nets_with = {}
for key in have:
    nets_with[key[0]] = nets_with.get(key[0], 0) + 1
kept = 0
gone_nets = set()
for e in k["segments"]:
    a, c = (round(e["a"][0], 3), round(e["a"][1], 3)), (round(e["b"][0], 3), round(e["b"][1], 3))
    if (e["net"], e["layer"], min(a, c), max(a, c)) in have:
        kept += 1
    else:
        gone_nets.add(e["net"])
n = len(k["segments"])
tn = {e["net"] for e in k["segments"]}
print(json.dumps(dict(trunk_segments=n, kept_exact=kept, not_exact=n - kept, trunk_nets=len(tn),
                      nets_with_a_changed_seg=len(gone_nets))))

# coverage: share of trunk length with same-net same-layer copper within 0.02 mm (FR merges/splits segments)
import math
bynl = {}
for t in b.GetTracks():
    if t.GetClass() != "PCB_TRACK":
        continue
    bynl.setdefault((t.GetNetname(), b.GetLayerName(t.GetLayer())), []).append(
        (t.GetStart().x / 1e6, t.GetStart().y / 1e6, t.GetEnd().x / 1e6, t.GetEnd().y / 1e6))
def d(px, py, s):
    x1, y1, x2, y2 = s; dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - u * dx, py - y1 - u * dy)
tot = cov = 0.0
for e in k["segments"]:
    ln = math.hypot(e["a"][0] - e["b"][0], e["a"][1] - e["b"][1]); m = max(1, int(ln / 0.25))
    segs = bynl.get((e["net"], e["layer"]), [])
    for i in range(m):
        f = (i + .5) / m; px = e["a"][0] + f * (e["b"][0] - e["a"][0]); py = e["a"][1] + f * (e["b"][1] - e["a"][1])
        tot += ln / m
        if any(d(px, py, s) < 0.02 for s in segs): cov += ln / m
print(json.dumps(dict(trunk_len_mm=round(tot), covered_mm=round(cov), share=round(cov / tot, 3))))
