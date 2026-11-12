"""E516 step 1: table P8000's wire-blocked opens by blocker bundle (no job). Writes runs/builder/e516/blockers.json."""
import importlib.util, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

AUT = ROOT / "runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator.json"
OUT = ROOT / "runs/builder/e516"
aut = json.load(open(AUT))
routed = ROOT / aut["routed"]
inp = ROOT / aut["input"]
des = Path(aut["designer"])
bun = json.load(open(OUT / "bundles.json"))["list"]
CLR, W = 0.15, 0.2032
PITCH = W + CLR  # lay pitch of parallel wires


def designer(path):
    t = path.read_text()
    names = {int(n): (s or s2) for n, s, s2 in re.findall(r'\(net (\d+) (?:"([^"]*)"|([^\s()"]+))\)', t)}
    segs = [(float(a), float(b), float(c), float(d), l, names.get(int(n), "")) for a, b, c, d, l, n in
            re.findall(r"\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\) \(width [\d.]+\) \(layer (\w+)\) \(net (\d+)\)", t)]
    vias = [names.get(int(n), "") for n in re.findall(r"\(via \(at [\d.-]+ [\d.-]+\) \(size [\d.]+\)(?: \(drill [\d.]+\))? \(layers [^)]*\) \(net (\d+)\)", t)]
    return segs, vias


dsegs, dvias = designer(des)
rb = A.parse_board(routed)
nets = rb["nets"]
rl = rb["layers"]
nbun = {}
for i, b in enumerate(bun):
    for n in b["nets"]:
        nbun[n] = i

# 1. per open
rows = []
for o in aut["list"]:
    bl = [x for x in o["blockers"] if x in nbun]
    rows.append(dict(net=o["net"], own_bundle=nbun.get(o["net"]), blockers=o["blockers"],
                     bundle_blockers={x: nbun[x] for x in bl}))
n_bb = sum(1 for r in rows if r["bundle_blockers"])
cnt = {}
for r in rows:
    for bi in set(r["bundle_blockers"].values()):
        cnt[bi] = cnt.get(bi, 0) + 1


def dist_pts_segs(px, py, segs):
    return min((A._pt_seg(px, py, s) for s in segs), default=1e9)


# 2. per blocking bundle
per = {}
for bi in sorted(cnt):
    b = bun[bi]
    ns = set(b["nets"])
    ours = [t for t in rb["tracks"] if nets[t[6]] in ns]
    dm = [s for s in dsegs if s[5] in ns]
    ol = {}
    for t in ours:
        ol[rl[t[5]]] = ol.get(rl[t[5]], 0) + math.hypot(t[2] - t[0], t[3] - t[1])
    dl = {}
    for s in dm:
        dl[s[4]] = dl.get(s[4], 0) + math.hypot(s[2] - s[0], s[3] - s[1])
    # overlap: share of our length within 1 mm of designer copper of the same net
    tot = near = 0.0
    for t in ours:
        L = math.hypot(t[2] - t[0], t[3] - t[1])
        k = max(1, int(L / 0.5))
        for j in range(k):
            f = (j + .5) / k
            px, py = t[0] + (t[2] - t[0]) * f, t[1] + (t[3] - t[1]) * f
            ds = [s for s in dm if s[5] == nets[t[6]]]
            tot += L / k
            if dist_pts_segs(px, py, ds) <= 1.0:
                near += L / k
    ov = round(near / tot, 2) if tot else None
    # 3. free width along the designer's path: sample every 2 mm, perpendicular scan on each layer
    need = round(len(ns) * PITCH, 2)
    others = [t for t in rb["tracks"] if nets[t[6]] not in ns]
    opads = [p for p in rb["pads"] if nets[p[7]] not in ns]
    ovias = [v for v in rb["vias"] if nets[v[4]] not in ns]

    def blocked(x, y, li):
        for t in others:
            if t[5] == li and A._pt_seg(x, y, t) < CLR + W / 2 + t[4] / 2:
                return True
        for p in opads:
            if (p[6] >> li) & 1 and math.hypot(x - p[0], y - p[1]) < CLR + W / 2 + max(p[2], p[3]) / 2:
                return True
        for v in ovias:
            if math.hypot(x - v[0], y - v[1]) < CLR + W / 2 + v[2] / 2:
                return True
        return False

    samples = []
    for s in dm:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        for j in range(max(1, int(L / 2))):
            d = (j + .5) * (L / max(1, int(L / 2)))
            samples.append((s[0] + ux * d, s[1] + uy * d, -uy, ux, s[4]))
    ok = 0
    for x, y, nx, ny, lay in samples:
        li = 0 if lay.startswith("F") else len(rl) - 1
        best = 0.0
        for lj in (li, len(rl) - 1 - li):
            if blocked(x, y, lj):
                continue
            wid = 0.0
            for sg in (1, -1):
                d = 0.0
                while d < 6 and not blocked(x + sg * nx * d, y + sg * ny * d, lj):
                    d += 0.1
                wid += d
            best = max(best, wid)
        ok += best >= need
    per[bi] = dict(a=b["a"], b=b["b"], wires=b["wires"], opens_blocked=cnt[bi],
                   ours_mm=round(sum(ol.values())), ours_layers={k: round(v) for k, v in ol.items()}, ours_vias=b["ours_vias"],
                   designer_mm=round(sum(dl.values())), designer_layers={k: round(v) for k, v in dl.items()},
                   designer_vias=sum(1 for v in dvias if v in ns), overlap_1mm=ov, need_mm=need,
                   path_samples=len(samples), room_share=round(ok / len(samples), 2) if samples else None)
json.dump(dict(rows=rows, opens_with_bundle_blocker=n_bb, per_bundle=per), open(OUT / "blockers.json", "w"), indent=1)
print("opens", len(rows), "with bundle blocker", n_bb)
for r in rows:
    print(r["net"][:14], "own", r["own_bundle"], "bb", sorted(set(r["bundle_blockers"].values())), len(r["blockers"]))
for bi, p in per.items():
    print(bi, p["a"], p["b"], p["wires"], "ob", p["opens_blocked"], "ours", p["ours_mm"], p["ours_vias"], "des", p["designer_mm"], p["designer_vias"], "ov", p["overlap_1mm"], "room", p["room_share"])
