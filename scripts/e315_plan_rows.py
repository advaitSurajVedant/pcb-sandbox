"""E315 step 2A: plan Aleste's bus via rows without routing and without designer copper as input.
Per bundle (tools/autopsy.py find_bundles on the v40 input): ribbon axis = centre of its pins at end a -> end b.
A row is needed when (1) its ends are forced onto different layers by SMD pins, (2) after a 2-colouring of the straight
ribbons by crossing it still crosses a same-layer ribbon, or (3) v40 left one of its wires open as class via (autopsy).
A row = one via per wire at VP pitch across the ribbon (one line, else two staggered lines), put at the first free spot
along the axis (t from the middle outwards). Fits = every via clears foreign pads (any layer), the edge, and the rows
already placed. Rules: via 1.0, clearance 0.15, edge 0.3 (autopsy 'rules', Aleste).
Run: uv run python scripts/e315_plan_rows.py  -> runs/builder/e315/viarows.json (plan) + printed table."""
import importlib.util, json, math
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
INP = "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
AUT = "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"
OLD = "runs/builder/e315/viarows_designer.json"
VIA, CLR, EDGE = 1.0, 0.15, 0.3
PITCH = VIA + CLR + 0.05

bi = A.parse_board(Path(INP))
found = A.find_bundles(bi, INP, A.ratsnest(bi, max_pads=5000))
aut = json.load(open(AUT))
openvia = {o["net"] for o in aut["list"] if o["class"] == "via"}
nets = bi["nets"]
pads = bi["pads"]
edges = bi["edges"]


def segs_edge():
    out = []
    for e in edges:
        pts = e
        for i in range(0, len(pts) - 3, 2):
            out.append((pts[i], pts[i + 1], pts[i + 2], pts[i + 3]))
    return out


ESEG = segs_edge()


def pt_seg(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L))
    return math.hypot(px - x0 - t * dx, py - y0 - t * dy)


def pad_dist(p, x, y):
    a = math.radians(-p[4])
    dx, dy = x - p[0], y - p[1]
    lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    ex, ey = max(abs(lx) - p[2] / 2, 0), max(abs(ly) - p[3] / 2, 0)
    return math.hypot(ex, ey)


def via_ok(x, y, own, placed):
    r = VIA / 2
    for p in pads:
        if abs(p[0] - x) > 8 or abs(p[1] - y) > 8:
            continue
        if p[7] in own:
            continue
        if pad_dist(p, x, y) < r + CLR:
            return False
    for s in ESEG:
        if pt_seg(x, y, *s) < r + EDGE:
            return False
    for q in placed:
        if math.hypot(q[0] - x, q[1] - y) < VIA + CLR:
            return False
    return True


def inpoly_edge(x, y):   # ray cast on outline segments: is (x,y) on the board
    c = 0
    for x0, y0, x1, y1 in ESEG:
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c += 1
    return c % 2 == 1


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


# bundles, each net once
seen, B = set(), []
for b in found:
    ns = [n for n in b["nets"] if n not in seen]
    seen.update(ns)
    ea = [tuple(p) for p in b["ends_a"]]
    eb = [tuple(p) for p in b["ends_b"]]
    ca, cb = cen(ea), cen(eb)
    # forced layer at each end: pads at those points that are SMD-only (mask != 3)
    def forced(c, ends):
        ms = set()
        for p in pads:
            if any(abs(p[0] - e[0]) < 0.05 and abs(p[1] - e[1]) < 0.05 for e in ends) and p[6] in (1, 2):
                ms.add(p[6])
        return ms
    B.append(dict(a=b["a"], b=b["b"], nets=ns, ea=ea, eb=eb, ca=ca, cb=cb, fa=forced(ca, ea), fb=forced(cb, eb),
                  open_via=[n for n in ns if n in openvia]))
B = [x for x in B if x["nets"]]

# 2-colouring of the straight ribbons by crossing (greedy, most-crossed first)
adj = {i: set() for i in range(len(B))}
for i in range(len(B)):
    for j in range(i + 1, len(B)):
        if cross(B[i]["ca"], B[i]["cb"], B[j]["ca"], B[j]["cb"]):
            adj[i].add(j); adj[j].add(i)
col = {}
for i in sorted(adj, key=lambda i: -len(adj[i])):
    cnt = [0, 0]
    for j in adj[i]:
        if j in col:
            cnt[col[j]] += 1
    col[i] = 0 if cnt[0] <= cnt[1] else 1
conflict = {i for i in adj if any(col.get(j) == col[i] for j in adj[i])}
for i, x in enumerate(B):
    x["why"] = []
    if x["fa"] and x["fb"] and x["fa"] != x["fb"]:
        x["why"].append("ends_on_different_layers")
    if i in conflict:
        x["why"].append("crosses_same_layer_bundle")
    if x["open_via"]:
        x["why"].append("v40_open_via")


def plan_row(x, placed):
    ea = x["ea"]
    ca, cb = x["ca"], x["cb"]
    L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
    if L < 1e-6:
        return None
    u = ((cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L)
    n = (-u[1], u[0])
    order = sorted(range(len(x["nets"])), key=lambda k: (ea[min(k, len(ea) - 1)][0] - ca[0]) * n[0] + (ea[min(k, len(ea) - 1)][1] - ca[1]) * n[1])
    k = len(x["nets"])
    own = {nets.index(m) for m in x["nets"] if m in nets}
    ts = sorted([0.05 + 0.025 * i for i in range(37)], key=lambda t: abs(t - 0.5))
    for stagger in (False, True):
        for t in ts:
            s = t * L
            vs = []
            for r, _ in enumerate(order):
                off = (r - (k - 1) / 2) * PITCH
                du = (0.7 if (stagger and r % 2) else 0.0)
                vs.append((ca[0] + u[0] * (s + du) + n[0] * off, ca[1] + u[1] * (s + du) + n[1] * off))
            if not all(inpoly_edge(*v) for v in vs):
                continue
            tmp = list(placed)
            ok = True
            for v in vs:
                if not via_ok(v[0], v[1], own, tmp):
                    ok = False; break
                tmp.append(v)
            if ok:
                return dict(t=round(t, 3), stagger=stagger, vias=[[round(v[0], 3), round(v[1], 3)] for v in vs])
    return None


placed, rows = [], []
need = sorted([x for x in B if x["why"]], key=lambda x: (-len(x["open_via"]), len(x["nets"])))
for x in need:
    r = plan_row(x, placed)
    if r:
        placed.extend(map(tuple, r["vias"]))
    rows.append(dict(a=x["a"], b=x["b"], wires=len(x["nets"]), why=x["why"], open_via_nets=x["open_via"], fits=bool(r), row=r))
fit = [r for r in rows if r["fits"]]
ov = sorted(openvia & seen)
cov = {n for r in fit for n in r["open_via_nets"]}
des = {}
try:
    d = json.load(open(OLD))
    des = dict(bundles_with_rows=sum(1 for z in d if z["vias_in_rows"]), vias_in_rows=sum(z["vias_in_rows"] for z in d), bundles=len(d))
except Exception:
    pass
res = dict(bundles=len(B), bus_nets=len(seen), need_change=len(need), rows_planned=len(rows), rows_fit=len(fit),
           wires_covered=sum(r["wires"] for r in fit), crossing_conflicts=len(conflict),
           open_via_bus_nets=len(ov), open_via_with_fit=len(cov), designer=des)
Path("runs/builder/e315").mkdir(parents=True, exist_ok=True)
json.dump(dict(summary=res, rows=rows), open("runs/builder/e315/viarows.json", "w"), indent=1)
print(json.dumps(res))
for r in rows[:6]:
    print(r["a"], r["b"], r["wires"], r["why"], r["fits"])
