"""E268: where and why diverged bus pairs part (v40 e14-c2). Informational. Reuses e266_split's diverged rule.
Per diverged pair (n1,n2): parting = diverged sample of n1 closest (euclid) to its pad end; classes TAKEN (designer pair
band >=50% filled by other nets on our board) > OBSTACLE (other net's via/pad within 1 mm of parting pt) > FANOUT
(parting <3 mm from pad) > WANDER. Also D012 column: vias within 3 mm of the bundle's pin rows, ours vs designer's."""
import json, math, sys
from collections import defaultdict
from multiprocessing import Pool
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
import e266_split as S  # noqa: E402
ap, ROOT, RUN = S.ap, S.ROOT, S.RUN
import e256_lib  # noqa: E402


def near(g, x, y, layer, r, skip):
    out = []
    for gx in range(int((x - r) // S.CELL), int((x + r) // S.CELL) + 1):
        for gy in range(int((y - r) // S.CELL), int((y + r) // S.CELL) + 1):
            for it in g.get((gx, gy, layer), ()):
                if it[2] in skip:
                    continue
                d = ap._pt_seg(x, y, it[1]) if it[0] == "s" else math.hypot(x - it[1][0], y - it[1][1])
                if d < r + it[3]:
                    out.append((it[0], it[2]))
    return out


def run(name):
    d = RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(rt)
    dd = ap.parse_board(e256_lib.norm_path(ap._designer(ROOT, name)))
    open_nets = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    ob, db = ap._segs_by_net(b), ap._segs_by_net(dd)
    nid = {n: i for i, n in enumerate(b["nets"])}
    g = S.build_grid(b)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    cls = defaultdict(float)
    fillers = defaultdict(float)
    pairs = []
    vo, vd = set(), set()
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        nets = bd["nets"]
        pins = [tuple(p) for p in bd["ends_a"] + bd["ends_b"]]
        own = [n for n in nets if owner[n] == i]
        # D012: vias within 3 mm of pin rows
        for bb, st, sh in ((b, vo, ob), (dd, vd, db)):
            for v in bb["vias"]:
                if bb["nets"][v[4]] in own and any(math.hypot(v[0] - p[0], v[1] - p[1]) < 3 for p in pins):
                    st.add((name, round(v[0], 2), round(v[1], 2)))
        for k, (n1, n2) in enumerate(zip(nets, nets[1:])):
            if owner[n1] != i or owner[n2] != i or n1 in open_nets or n2 in open_nets:
                continue
            s1, s2 = ob.get(n1) or [], ob.get(n2) or []
            ok = {nid.get(n1, -9), nid.get(n2, -9), 0}
            pe = pins if len(bd["ends_a"]) != len(nets) else [tuple(bd["ends_a"][k]), tuple(bd["ends_b"][k])]
            divpts = []
            for s in s1:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                far = max(3 * pp, 3 * (s[4] + 0.15))
                n = max(1, int(L / 0.25)); w = L / n
                for q in range(n):
                    px, py = s[0] + ux * (q + .5) * w, s[1] + uy * (q + .5) * w
                    best = None
                    for o in s2:
                        if o[5] != s[5]:
                            continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                            continue
                        dv = ap._pt_seg(px, py, o)
                        best = dv if best is None or dv < best else best
                    if best is None or best > far:
                        divpts.append((px, py, s[5], w))
            if not divpts:
                continue
            mm = sum(p[3] for p in divpts)
            dpad = lambda p: min(math.hypot(p[0] - e[0], p[1] - e[1]) for e in pe)
            part = min(divpts, key=dpad)
            # band fill on designer wires of the pair
            tot = fill = 0.0
            fl = defaultdict(float)
            for nn in (n1, n2):
                for s in db.get(nn) or []:
                    L = math.hypot(s[2] - s[0], s[3] - s[1])
                    if L < 1e-6:
                        continue
                    m = max(1, int(L / 0.5))
                    for q in range(m):
                        x = s[0] + (s[2] - s[0]) * (q + .5) / m
                        y = s[1] + (s[3] - s[1]) * (q + .5) / m
                        tot += L / m
                        hit = near(g, x, y, s[5], pp / 2, ok)
                        if hit:
                            fill += L / m
                            for kind, nt in set(hit):
                                fl[nt] += L / m
            share = fill / tot if tot else 0
            gap = near(g, part[0], part[1], part[2], 1.0, ok)
            obst = [b["nets"][nt] for kind, nt in gap if kind == "p"]
            trk = sorted({b["nets"][nt] for kind, nt in gap if kind == "s"})
            dp = dpad(part)
            c = "TAKEN" if share >= .5 else "OBSTACLE" if obst else "FANOUT" if dp < 3 else "WANDER"
            cls[c] += mm
            if c == "TAKEN":
                for nt, v in fl.items():
                    fillers[b["nets"][nt]] += v
            pairs.append(dict(board=name, pair=[n1, n2], cls=c, mm=round(mm), part_xy=[round(part[0], 2), round(part[1], 2)],
                              layer=part[2], pad_mm=round(dp, 1), band=round(share, 2), obst=obst[:3], tracks=trk[:3]))
    netlen = {n: sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in ss) for n, ss in ob.items()}
    top = sorted(fillers.items(), key=lambda kv: -kv[1])[:10]
    return dict(board=name, cls=dict(cls), div=sum(cls.values()), top=[(n, round(v), round(netlen.get(n, 0))) for n, v in top],
                pairs=pairs, vias_ours=len(vo), vias_des=len(vd))


if __name__ == "__main__":
    full = [p.name for p in RUN.iterdir() if (p / "s0").is_dir()]
    names = [next(f for f in full if f.startswith(n)) for n in sys.argv[1:]]
    with Pool(4) as p:
        res = p.map(run, names)
    out = ROOT / "runs/builder/e268"
    out.mkdir(parents=True, exist_ok=True)
    (out / "raw.json").write_text(json.dumps(res, indent=1))
    L = ["# E268 s1 (informational)", "Diverged mm by class (class mm / board diverged mm); fan-out vias within 3 mm of pin rows (ours/designer)"]
    T = defaultdict(float)
    for r in res:
        for k, v in r["cls"].items():
            T[k] += v
        L.append(f"- {r['board']}: " + ", ".join(f"{k} {v:.0f}" for k, v in sorted(r["cls"].items())) + f" / {r['div']:.0f}; vias {r['vias_ours']}/{r['vias_des']}")
    tot = sum(T.values())
    L.append("TOTAL " + ", ".join(f"{k} {v:.0f}" for k, v in sorted(T.items())) + f" / {tot:.0f} mm; vias " +
             f"{sum(r['vias_ours'] for r in res)}/{sum(r['vias_des'] for r in res)}")
    L += ["", "## Nets filling bus bands most (net, mm in TAKEN bands, its total wire mm on our board)"]
    for r in res:
        L.append(f"- {r['board']}: " + "; ".join(f"{n} {a}/{c}" for n, a, c in r["top"]))
    L += ["", "## Worked examples (largest pair per class)"]
    allp = [p for r in res for p in r["pairs"]]
    for c in ("TAKEN", "OBSTACLE", "FANOUT", "WANDER"):
        for p in sorted([p for p in allp if p["cls"] == c], key=lambda p: -p["mm"])[:2]:
            L.append(f"- {c} {p['board']} {p['pair']} {p['mm']} mm, parts at {p['part_xy']} layer {p['layer']}, {p['pad_mm']} mm from pad, band filled {p['band']}, via/pad {p['obst']}, tracks {p['tracks']}")
    (out / "s1.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:2] + [l for l in L if l.startswith(("- ", "TOTAL"))][:len(res) + 1]))
