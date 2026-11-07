"""E414 s2: set lifts (whole board) + radius lifts; each connection laid alone on a fresh Fin.
usage: python3 scripts/e414_pairs.py <wi>   (scratch; informational)"""
import json, sys, itertools, math, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = int(sys.argv[1])
sys.argv = ["x", str(wi)]
src = (ROOT / "scripts/e414_lift.py").read_text()
pre = src.split('arms = [("ctl"')[0]
pre = pre.replace("wi = int(sys.argv[1])", "wi = %d" % wi)
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e414_lift.py")}
exec(pre, g)
pcbnew, F, A, inp, BASE, NETS, D = g["pcbnew"], g["F"], g["A"], g["inp"], g["BASE"], g["NETS"], g["D"]
Fin, border = g["g"]["Fin"], g["border"]
CAND = ["GND", "CHUK_P_GND", "RESET", "VCC", "CHUK_P1_C"]
MM = 1e6


def segd(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near(t, a, b, r):
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        return segd((p.x / MM, p.y / MM), a, b) <= r
    s, e = t.GetStart(), t.GetEnd()
    n = max(2, int(math.hypot(e.x - s.x, e.y - s.y) / (0.5 * MM)))
    for i in range(n + 1):
        x = (s.x + (e.x - s.x) * i / n) / MM
        y = (s.y + (e.y - s.y) * i / n) / MM
        if segd((x, y), a, b) <= r:
            return True
    return False


def make(tag, lift, line=None, r=None):
    dst = D / ("s2_w%d_%s.kicad_pcb" % (wi, tag))
    bd = pcbnew.LoadBoard(str(BASE))
    n = 0
    for t in list(bd.GetTracks()):
        nm = t.GetNetname()
        if nm in NETS or nm not in lift:
            continue
        if r is None or near(t, line[0], line[1], r):
            bd.RemoveNative(t)
            n += 1
    pcbnew.SaveBoard(str(dst), bd)
    F._sidecars(BASE, dst)
    return dst, n


def keyof(o):
    return "%s %s->%s" % (o["net"], tuple(o["a"]), tuple(o["b"]))


def lay_alone(dst, which=None):
    r0 = A.autopsy(str(dst), str(inp))
    res = {}
    for o in [o for o in r0["list"] if o["net"] in NETS]:
        if which and keyof(o) != which:
            continue
        Fn = Fin(str(dst), str(inp))
        x = Fn.lay(o)
        row = {"found": bool(x), "obj": o}
        if not x:
            b = border(Fn, o)
            row["other2"] = sum(v for k, v in b["own3_border"].items() if k != o["net"])
            row["own"] = b["own3_border"].get(o["net"], 0)
        res[keyof(o)] = row
    return res


out = {"sq": wi, "sets": {}, "radius": {}, "objs": {}}
t0 = time.time()
sets = [(a,) for a in CAND] + list(itertools.combinations(CAND, 2)) + list(itertools.combinations(CAND, 3)) + list(itertools.combinations(CAND, 4)) + [tuple(CAND)]
for s in sets:
    dst, n = make("_".join(s), set(s))
    res = lay_alone(dst)
    for k, v in res.items():
        out["objs"][k] = [v["obj"]["a"], v["obj"]["b"], v["obj"]["net"]]
    out["sets"]["+".join(s)] = {"lifted": n, "res": {k: v["found"] for k, v in res.items()},
                                "border": {k: [v["own"], v["other2"]] for k, v in res.items() if not v["found"]}}
    print(wi, s, n, [int(v["found"]) for v in res.values()], int(time.time() - t0), flush=True)
    json.dump(out, open(D / ("s2_w%d.json" % wi), "w"), indent=1, default=str)
for key, (a, b, net) in out["objs"].items():
    best = None
    for s in sets:
        if out["sets"]["+".join(s)]["res"].get(key):
            best = s
            break
    if not best:
        out["radius"][key] = {"set": None}
        continue
    rr = {"set": list(best)}
    for r in (2, 5, 10, None):
        dst, n = make("r%s_%s" % (r, abs(hash(key)) % 9999), set(best), (a, b), r)
        res = lay_alone(dst, key)
        found = [v["found"] for v in res.values()]
        rr[str(r)] = {"lifted": n, "found": found}
        print(wi, key, r, n, found, flush=True)
        if found and found[0]:
            break
    out["radius"][key] = rr
    json.dump(out, open(D / ("s2_w%d.json" % wi), "w"), indent=1, default=str)
print("done", wi)
