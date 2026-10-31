"""E266 part A: split the same-layer-apart bus length (A of E255) into loose / interleaved / diverged. Informational.
Per sample point (0.25 mm) of net n1's routed wire that is NOT beside n2 (autopsy rule): nearest parallel n2 wire on the
same layer; diverged = none within 3 pitches; loose = corridor to the target spot (w+0.2 from n2) has no other-net copper
within w/2+0.2+its half width; interleaved otherwise."""
import importlib.util, json, math, sys
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib  # noqa: E402,F401
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
CELL = 2.0


def build_grid(b):
    g = {}

    def put(layer, x0, y0, x1, y1, item):
        for gx in range(int(min(x0, x1) // CELL) - 1, int(max(x0, x1) // CELL) + 2):
            for gy in range(int(min(y0, y1) // CELL) - 1, int(max(y0, y1) // CELL) + 2):
                g.setdefault((gx, gy, layer), []).append(item)
    for tr in b["tracks"]:
        put(tr[5], tr[0], tr[1], tr[2], tr[3], ("s", (tr[0], tr[1], tr[2], tr[3], tr[4], tr[5]), tr[6], tr[4] / 2))
    nl = len(b["layers"])
    for v in b["vias"]:
        for l in range(nl):
            if v[5] >> l & 1:
                put(l, v[0], v[1], v[0], v[1], ("p", v, v[4], v[2] / 2))
    for p in b["pads"]:
        r = max(p[2], p[3]) / 2
        for l in range(nl):
            if p[6] >> l & 1:
                put(l, p[0], p[1], p[0], p[1], ("p", p, p[7], r))
    return g


def clear_at(g, x, y, layer, net_ok, need):
    for it in g.get((int(x // CELL), int(y // CELL), layer), ()):
        if it[2] in net_ok:
            continue
        d = ap._pt_seg(x, y, it[1]) if it[0] == "s" else math.hypot(x - it[1][0], y - it[1][1])
        if d < need + it[3]:
            return False
    return True


def run(name):
    d = RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(rt)
    open_nets = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    ob = ap._segs_by_net(b)
    nid = {n: i for i, n in enumerate(b["nets"])}
    g = build_grid(b)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    T = dict(kept=0.0, loose=0.0, inter=0.0, div=0.0, open=0.0)
    sh = []
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        nets = bd["nets"]
        for n1, n2 in zip(nets, nets[1:]):
            if owner[n1] != i or owner[n2] != i:
                continue
            s1, s2 = ob.get(n1) or [], ob.get(n2) or []
            if n1 in open_nets or n2 in open_nets:
                T["open"] += sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in s1)
                continue
            ok = {nid.get(n1, -9), nid.get(n2, -9), 0}
            for s in s1:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                dmax = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
                far = max(3 * pp, 3 * (s[4] + 0.15))
                n = max(1, int(L / 0.25))
                w = L / n
                for k in range(n):
                    px, py = s[0] + ux * (k + .5) * w, s[1] + uy * (k + .5) * w
                    best = None
                    for o in s2:
                        if o[5] != s[5]:
                            continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                            continue
                        dd = ap._pt_seg(px, py, o)
                        if best is None or dd < best[0]:
                            best = (dd, o)
                    if best is None or best[0] > far:
                        T["div"] += w
                        continue
                    if best[0] <= dmax:
                        T["kept"] += w
                        continue
                    o = best[1]
                    dx, dy = o[2] - o[0], o[3] - o[1]
                    t = max(0, min(1, ((px - o[0]) * dx + (py - o[1]) * dy) / (dx * dx + dy * dy)))
                    qx, qy = o[0] + t * dx, o[1] + t * dy
                    dist = best[0]
                    ex, ey = (px - qx) / dist, (py - qy) / dist
                    tgt = s[4] + 0.2
                    m = int((dist - tgt) / 0.1)
                    free = all(clear_at(g, qx + ex * (tgt + j * 0.1), qy + ey * (tgt + j * 0.1), s[5], ok, s[4] / 2 + 0.2)
                               for j in range(m + 1))
                    if free:
                        T["loose"] += w
                        sh.append(dist - tgt)
                    else:
                        T["inter"] += w
    T["board"] = name
    T["mean_shift"] = round(sum(sh) / max(len(sh), 1), 2)
    return T


if __name__ == "__main__":
    full = [p.name for p in RUN.iterdir() if (p / "s0").is_dir()]
    names = [next(f for f in full if f.startswith(n)) for n in sys.argv[1:]]
    with Pool(4) as p:
        res = p.map(run, names)
    out = ROOT / "runs/builder/e266"
    out.mkdir(parents=True, exist_ok=True)
    (out / "split.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print({k: (round(v) if isinstance(v, float) else v) for k, v in r.items()})
