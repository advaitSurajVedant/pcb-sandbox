"""E548 step 1 (offline, informational): blind corridor rule on karabas v71 t1 routed board.
Corridor per bundle = convex hull of the bundle's end points (ends_a, ends_b, from the INPUT board's pin ends) buffered by max pitch.
Candidate = single net (in no bundle, not power by name, <=10 pads) whose v71 copper has >= MINLEN mm inside a corridor.
Pick = candidate with a detour: every Euclid-MST pad edge whose straight line touches a corridor routes by A* (2 layers, vias,
other-net v71 copper as obstacle, corridor forbidden, own copper free) with length <= 3x the edge length.
Answer key (designer-path nets) is used ONLY for the final comparison. usage: taskset -c 0,1 uv run python scripts/e548_step1.py"""
import heapq, importlib.util, json, math, os, re, sys
os.sched_setaffinity(0, {0, 1})
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("A", ROOT / "tools/autopsy.py"); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
BASE = ROOT / "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
OUT = ROOT / "runs/builder/e548"
G = 0.1; CLR = 0.15; HW = 0.125; MINLEN = 1.0; MAXRATIO = 3.0; VIA_R = 0.4 + CLR; VIA_COST = 3.0
KEY = ["A11", "D1", "D2", "D5", "D7", "KB5", "KB6", "HALT", "NMI", "RFSH", "WAIT", "RESET"]
norm = lambda n: re.sub(r"[/~{}]", "", n)

b = A.parse_board(BASE / "routed.kicad_pcb")
bun = json.load(open(OUT / "bundles.json"))["list"]
nets = b["nets"]
xs = [p[0] for p in b["pads"]]; ys = [p[1] for p in b["pads"]]
X0, Y0 = min(xs) - 10, min(ys) - 10
W, H = int((max(xs) + 10 - X0) / G) + 1, int((max(ys) + 10 - Y0) / G) + 1
gx, gy = np.meshgrid(np.arange(W) * G + X0, np.arange(H) * G + Y0)


def stamp(mask, x1, y1, x2, y2, r):
    i0, i1 = max(int((min(y1, y2) - r - Y0) / G), 0), min(int((max(y1, y2) + r - Y0) / G) + 2, H)
    j0, j1 = max(int((min(x1, x2) - r - X0) / G), 0), min(int((max(x1, x2) + r - X0) / G) + 2, W)
    if i0 >= i1 or j0 >= j1: return
    px, py = gx[i0:i1, j0:j1], gy[i0:i1, j0:j1]
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy or 1e-9
    u = np.clip(((px - x1) * dx + (py - y1) * dy) / L, 0, 1)
    mask[i0:i1, j0:j1] |= np.hypot(px - x1 - u * dx, py - y1 - u * dy) <= r


# per-net coverage per layer (inflated by clr + half own track), count of covering nets
cover = {}  # (net, layer) -> bool mask
def cov(n, ly):
    return cover.setdefault((n, ly), np.zeros((H, W), bool))
for t in b["tracks"]:
    stamp(cov(t[6], t[5]), t[0], t[1], t[2], t[3], t[4] / 2 + CLR + HW)
for p in b["pads"]:
    r = max(p[2], p[3]) / 2 + CLR + HW
    for ly in ((p[5],) if p[5] in (0, 1) else (0, 1)):
        stamp(cov(p[7], ly), p[0], p[1], p[0], p[1], r)
vias = {}
for v in b["vias"]:
    for ly in (0, 1): stamp(cov(v[4], ly), v[0], v[1], v[0], v[1], v[2] / 2 + CLR + HW)
cnt = [np.zeros((H, W), np.int16) for _ in (0, 1)]
for (n, ly), m in cover.items():
    if n > 0: cnt[ly] += m

# corridors
corr = np.zeros((H, W), bool); bnets = set(); BM = []
VARIANT = (sys.argv[1] if len(sys.argv) > 1 else 'single')
def hull(pts):
    pts = sorted(set(map(tuple, pts)))
    if len(pts) < 3: return pts
    cr = lambda o, a, c: (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
for bd in bun:
    bnets |= set(bd["nets"])
    pts = bd["ends_a"] + bd["ends_b"]
    h = hull(pts); pitch = max(bd["pitch_a"], bd["pitch_b"])
    m = np.zeros((H, W), bool)
    for k in range(len(h)):
        x1, y1 = h[k]; x2, y2 = h[(k + 1) % len(h)]
        stamp(m, x1, y1, x2, y2, pitch)
    if len(h) >= 3:  # fill the interior (convex)
        ins = np.ones((H, W), bool)
        for k in range(len(h)):
            x1, y1 = h[k]; x2, y2 = h[(k + 1) % len(h)]
            ins &= ((x2 - x1) * (gy - y1) - (y2 - y1) * (gx - x1)) >= 0
        m |= ins
    corr |= m; BM.append((set(bd['nets']), m))
print("corridor cells", int(corr.sum()), "bundle nets", len(bnets))

def corr_for(name):
    if VARIANT == 'single': return CORR
    m = np.zeros((H, W), bool)
    for ns, bm in BM:
        if name not in ns: m |= bm
    return m


CORR = corr
POW = re.compile(r"GND|VCC|VDD|VSS|^\+|3V3|5V|VBUS|VIN", re.I)
npads = {}
for p in b["pads"]: npads.setdefault(p[7], []).append(p)
cand = {}
for n, name in enumerate(nets):
    if n == 0 or (VARIANT == 'single' and name in bnets) or POW.search(name) or not (2 <= len(npads.get(n, [])) <= 10): continue
    L = 0.0
    corr = corr_for(name)
    for t in b["tracks"]:
        if t[6] != n: continue
        d = math.hypot(t[2] - t[0], t[3] - t[1]); k = max(int(d / G), 1)
        for s_ in range(k):
            f = (s_ + .5) / k
            i, j = int((t[1] + (t[3] - t[1]) * f - Y0) / G), int((t[0] + (t[2] - t[0]) * f - X0) / G)
            if corr[i, j]: L += d / k
    if L >= MINLEN: cand[n] = L
print("candidates", len(cand))


def astar(n, a, c, ratio=MAXRATIO):
    corr = corr_for(nets[n])
    own = [cover.get((n, ly)) for ly in (0, 1)]
    blk = [(cnt[ly] - (own[ly] if own[ly] is not None else 0)) > 0 for ly in (0, 1)]
    blk = [bk | corr for bk in blk]
    ia, ja = int((a[1] - Y0) / G), int((a[0] - X0) / G); ic, jc = int((c[1] - Y0) / G), int((c[0] - X0) / G)
    R = int(0.6 / G)
    for ly in (0, 1):
        for (i, j) in ((ia, ja), (ic, jc)):
            blk[ly][max(i - R, 0):i + R + 1, max(j - R, 0):j + R + 1] = False
    dist = math.hypot(a[0] - c[0], a[1] - c[1]); lim = ratio * dist + 2
    # via validity: both layers free in a via-radius disc: approximated by both free at cell
    pq = []; best = {}
    starts = [0, 1]
    for ly in starts: heapq.heappush(pq, (0, 0.0, ly, ia, ja)); best[(ly, ia, ja)] = 0.0
    exp = 0
    while pq:
        f, g, ly, i, j = heapq.heappop(pq)
        if g > best.get((ly, i, j), 1e9) + 1e-9: continue
        if (i, j) == (ic, jc): return g
        exp += 1
        if exp > 600000: return None
        for di, dj, w in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            ni, nj = i + di, j + dj
            if 0 <= ni < H and 0 <= nj < W and not blk[ly][ni, nj]:
                ng = g + w * G
                if ng > lim: continue
                if ng < best.get((ly, ni, nj), 1e9):
                    best[(ly, ni, nj)] = ng
                    heapq.heappush(pq, (ng + math.hypot(ni - ic, nj - jc) * G, ng, ly, ni, nj))
        o = 1 - ly
        if not blk[o][i, j]:
            ng = g + VIA_COST
            if ng < best.get((o, i, j), 1e9):
                best[(o, i, j)] = ng
                heapq.heappush(pq, (ng + math.hypot(i - ic, j - jc) * G, ng, o, i, j))
    return None


def mst(pts):
    inn = {0}; e = []
    while len(inn) < len(pts):
        bst = min(((i, j) for i in inn for j in range(len(pts)) if j not in inn), key=lambda ij: math.dist(pts[ij[0]], pts[ij[1]]))
        e.append(bst); inn.add(bst[1])
    return e


rows = []
for n, L in sorted(cand.items()):
    pts = [(p[0], p[1]) for p in npads[n]]
    res = []
    for i, j in mst(pts):
        a, c = pts[i], pts[j]
        corr = corr_for(nets[n])
        seg = np.zeros((H, W), bool); stamp(seg, a[0], a[1], c[0], c[1], G)
        if not (seg & corr).any(): continue
        res.append(astar(n, a, c))
    ok = bool(res) and all(r is not None for r in res)
    rows.append({"net": nets[n], "in_corr_mm": round(L, 1), "edges_tested": len(res), "detour_ok": ok,
                 "key": norm(nets[n]) in KEY, "lens": [None if r is None else round(r, 1) for r in res]})
    print(rows[-1]["net"], rows[-1]["in_corr_mm"], ok, flush=True)

picks = [r for r in rows if r["detour_ok"] and r["edges_tested"] > 0]
cands_key = [r["net"] for r in rows if r["key"]]
hits = [r["net"] for r in picks if r["key"]]
summ = {"candidates": len(rows), "cand_key": cands_key, "picks": len(picks), "hits": hits, "n_hits": len(hits),
        "others": [r["net"] for r in picks if not r["key"]], "n_other": len(picks) - len(hits),
        "key_missed": [k for k in KEY if k not in {norm(h) for h in hits}]}
json.dump({"summary": summ, "rows": rows}, open(OUT / ("step1.json" if VARIANT == "single" else "step1_" + VARIANT + ".json"), "w"), indent=1)
print(json.dumps(summ)[:1500])
