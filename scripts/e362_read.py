import json, glob, os, pcbnew

def norm(l):
    if l == "Front" or l.startswith("F.Cu"): return "F.Cu"
    if l == "Back" or l.startswith("B.Cu"): return "B.Cu"
    return l
rows = []
tot = {}
for b in sorted(glob.glob("runs/builder/e362/oracle/*/r*")):
    short = b.split("/")[4]
    plan = json.load(open(f"router/e358/{short}/plan.json"))
    bd = pcbnew.LoadBoard(b + "/routed.kicad_pcb")
    L = {}
    for t in bd.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            n = t.GetNetname(); l = norm(bd.GetLayerName(t.GetLayer()))
            L.setdefault(n, {}); L[n][l] = L[n].get(l, 0) + t.GetLength() / 1e6
    ok = 0; on = 0; allmm = 0
    for n, l in plan.items():
        d = L.get(n, {}); s = sum(d.values()); a = d.get(l, 0)
        on += a; allmm += s
        if s and a / s >= .8: ok += 1
    r = json.load(open(b + "/run.json"))
    rows.append((short[:10], b[-2:], len(plan), ok, round(on), round(allmm), r["opens"], r["causes"]["wires"]))
    t = tot.setdefault(short[:10], [0, 0, 0, 0, 0]); t[0] += len(plan); t[1] += ok; t[2] += on; t[3] += allmm; t[4] += r["causes"]["wires"]
out = ["board rep held kept>=.8 mm_on_plan mm_total opens wires"] + [" ".join(map(str, r)) for r in rows]
P = [sum(v[i] for v in tot.values()) for i in range(5)]
out.append("pooled held=%d kept=%d (%.2f) mm share=%.2f ; wires opens mean of 2 runs = %.1f (v57 31)" % (P[0], P[1], P[1] / P[0], P[2] / max(P[3], 1), P[4] / 2))
open("runs/builder/e362/read.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
