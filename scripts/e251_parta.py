"""E251 part A: of the via opens plain A did not find on Aleste, which are found alone (no finisher copper) and which not."""
import json, math, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402

d = json.load(open(MF.AUT))
opens = [o for o in d["list"] if o["class"] == "via"]
routed, inp = MF.EV / "routed.kicad_pcb", MF.EV / "fr-work/input.kicad_pcb"
F = MF.Finisher(routed, inp)
laid = {}
key = lambda o: (o["net"], tuple(o["a"]), tuple(o["b"]))
for o in sorted(opens, key=lambda o: o["length"]):
    r = F.lay(o)
    if r:
        laid[key(o)] = r
        F.paint(F.idx[o["net"]], r["w"], r["segs"], r["vias"])
notf = [o for o in opens if key(o) not in laid]
print("A found", len(laid), "not", len(notf), flush=True)
F2 = MF.Finisher(routed, inp)   # fresh: no finisher copper
alone, never = [], []
for o in notf:
    r = F2.lay(o)
    (alone if r else never).append((o, r))


def sd(p, a, b):
    ax, ay, bx, by = b[0] - a[0], b[1] - a[1], 0, 0
    L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def clash(r, w):
    out = collections.Counter()
    for k, r2 in laid.items():
        hit = False
        lim = w / 2 + r2["w"] / 2 + F.rules["clearance"]
        for L, ax, ay, bx, by in r["segs"]:
            for L2, cx, cy, dx, dy in r2["segs"]:
                if L != L2:
                    continue
                for t in (0, .25, .5, .75, 1):
                    p = (ax + t * (bx - ax), ay + t * (by - ay))
                    if sd(p, (cx, cy), (dx, dy)) < lim:
                        hit = True
        if hit:
            out[k[0]] += 1
    return out
blk = collections.Counter()
nb = 0
for o, r in alone:
    c = clash(r, r["w"])
    if c:
        nb += 1
        blk.update(c)
print("found alone", len(alone), "of which clash with an A wire", nb, "top blockers", blk.most_common(6))
print("never alone", len(never))
ex = []
for o, _ in never[:3]:
    ex.append({"net": o["net"], "a": o["a"], "b": o["b"], "w": o["width"], "len": round(o["length"], 1)})
print(json.dumps(ex))
json.dump({"A_found": len(laid), "alone": len(alone), "alone_clash": nb, "never": len(never),
           "never_list": [{"net": o["net"], "a": o["a"], "b": o["b"], "w": o["width"], "len": o["length"]} for o, _ in never]},
          open("runs/builder/e251/parta.json", "w"))
