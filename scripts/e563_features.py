"""E563: pre-routing features of the starter boards vs v72-v71 opens. Offline. Starter board only (pads, nets, layers, outline)."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("a", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(s)
sys.modules["a"] = A
s.loader.exec_module(A)
SU = "dev-v2-rs2"


def opens(ver, run):
    out = {}
    for l in open(ROOT / f"runs/eval/fr-keepout@{ver}-e14-{run}/{SU}/results.jsonl"):
        r = json.loads(l)
        out[r["board"]] = (r["tiers"]["detail"]["unconnected_legal"], str(ROOT / f"runs/eval/fr-keepout@{ver}-e14-{run}/{SU}/{r['board']}/s0/input.kicad_pcb"))
    return out


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    P = np.array(pts)
    d = np.full(n, 1e18)
    par = np.zeros(n, int)
    used = np.zeros(n, bool)
    d[0] = 0
    e = []
    for k in range(n):
        i = int(np.argmin(np.where(used, 1e18, d)))
        used[i] = True
        if k:
            e.append((par[i], i))
        dd = np.hypot(*(P - P[i]).T)
        m = (dd < d) & ~used
        d[m] = dd[m]
        par[m] = i
    return [(tuple(P[a]), tuple(P[b])) for a, b in e]


def orient(ax, ay, bx, by, cx, cy):
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def feats(path):
    b = A.parse_board(path)
    pads = b["pads"]
    nets = {}
    for p in pads:
        if p[7] > 0:
            nets.setdefault(p[7], []).append((p[0], p[1]))
    segs = []
    for n, pts in nets.items():
        pts = list(dict.fromkeys(pts))
        for a, c in mst(pts):
            segs.append((n, a, c))
    nc = len(segs)
    S = np.array([[a[0], a[1], c[0], c[1]] for _, a, c in segs])
    N = np.array([n for n, _, _ in segs])
    X = 0
    for i in range(nc - 1):
        a = S[i]
        T = S[i + 1:]
        d1 = orient(a[0], a[1], a[2], a[3], T[:, 0], T[:, 1])
        d2 = orient(a[0], a[1], a[2], a[3], T[:, 2], T[:, 3])
        d3 = orient(T[:, 0], T[:, 1], T[:, 2], T[:, 3], a[0], a[1])
        d4 = orient(T[:, 0], T[:, 1], T[:, 2], T[:, 3], a[2], a[3])
        X += int(np.sum((d1 * d2 < 0) & (d3 * d4 < 0) & (N[i + 1:] != N[i])))
    ln = np.hypot(S[:, 0] - S[:, 2], S[:, 1] - S[:, 3])
    poly = max(b["edges"], key=len)
    xs, ys = poly[0::2], poly[1::2]
    area = 0.5 * abs(sum(xs[i] * ys[i - 1] - xs[i - 1] * ys[i] for i in range(len(xs)))) / 100.0
    if area <= 0:
        area = (max(xs) - min(xs)) * (max(ys) - min(ys)) / 100.0
    P = np.array([[p[0], p[1]] for p in pads])
    fine = 0
    for i in range(len(P)):
        dd = np.hypot(*(P - P[i]).T)
        dd[i] = 1e9
        fine += dd.min() < 0.65
    return dict(conns=nc, cross_per_conn=X / max(nc, 1), conn_per_cm2=nc / area, layers=len(b["layers"]),
                pads_per_cm2=len(pads) / area, long_share=float(np.mean(ln > 20)), fine_share=fine / len(P))


v71 = {r: opens("v71", r) for r in ("t1", "t2", "t3", "q1")}
v72 = {r: opens("v72", r) for r in ("t1", "t2", "t3", "q1")}
rows = []
for kind, runs in (("t", ["t1", "t2", "t3"]), ("q", ["q1"])):
    for bd in v71[runs[0]]:
        a = np.mean([v71[r][bd][0] for r in runs])
        c = np.mean([v72[r][bd][0] for r in runs])
        f = feats(v71[runs[0]][bd][1])
        f.update(board=bd.replace("pcbench__", "")[:32], kind=kind, v71=a, v72=c, label=c - a)
        rows.append(f)
(ROOT / "runs/builder").mkdir(exist_ok=True)
(ROOT / "runs/builder/e563").mkdir(exist_ok=True)
json.dump(rows, open(ROOT / "runs/builder/e563/rows.json", "w"), indent=1)
F = ["cross_per_conn", "conn_per_cm2", "layers", "pads_per_cm2", "long_share", "fine_share"]
L = ["| board | run | v71 | v72 | d | conns | " + " | ".join(F) + " |", "|" + "---|" * (6 + len(F))]
for r in sorted(rows, key=lambda r: r["label"]):
    L.append(f"| {r['board']} | {r['kind']} | {r['v71']:.1f} | {r['v72']:.1f} | {r['label']:+.1f} | {r['conns']} | "
             + " | ".join(f"{r[k]:.3g}" for k in F) + " |")
H = ["aleste", "balthazar", "p8000"]
U = ["120-channel", "pslab", "karabas", "pwm"]


def grp(r):
    n = r["board"].lower()
    return "H" if any(h in n for h in H) else "U" if any(h in n for h in U) else "free"


L += ["", "Best threshold per feature (H=Aleste,Balthazar,P8000; U=120-ch,PSLab,karabas,pwm; others free):"]
for k in F:
    h = [r[k] for r in rows if grp(r) == "H"]
    u = [r[k] for r in rows if grp(r) == "U"]
    best = None
    for th in sorted(set(r[k] for r in rows)):
        for sgn in (1, -1):
            ok = sum((r[k] >= th) == (sgn > 0) for r in rows if grp(r) == "H") + \
                 sum((r[k] >= th) != (sgn > 0) for r in rows if grp(r) == "U")
            if best is None or ok > best[0]:
                best = (ok, th, sgn)
    L.append(f"- {k}: H={[round(x, 3) for x in h]} U={[round(x, 3) for x in u]} best {best[0]}/7 "
             f"H side {'>=' if best[2] > 0 else '<'} {best[1]:.3g}")
(ROOT / "runs/builder/e563/table.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
