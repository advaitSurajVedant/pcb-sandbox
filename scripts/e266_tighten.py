"""E266 part B: tighten prototype. For each loose run of a bus wire's segment, replace the run by a 45-degree jog to a
parallel line at the neighbour's pitch and a jog back. Pin ends and segment ends stay. Informational.
usage: e266_tighten.py <board name prefix> [min_run_gain_mm]"""
import json, math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as m  # noqa: E402

ap, ROOT, RUN = m.ap, m.ROOT, m.RUN


def plan(name):
    d = RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(rt)
    open_nets = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    nid = {n: i for i, n in enumerate(b["nets"])}
    idx = {}
    for ti, tr in enumerate(b["tracks"]):
        nm = b["nets"][tr[6]]
        if nm:
            idx.setdefault(nm, []).append((ti, (tr[0], tr[1], tr[2], tr[3], tr[4], tr[5])))
    g = m.build_grid(b)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    moves = []  # (track index, [new points], width, layer, net id)
    done_idx = set()
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        nets = bd["nets"]
        for n1, n2 in zip(nets, nets[1:]):
            if owner[n1] != i or owner[n2] != i or n1 in open_nets or n2 in open_nets:
                continue
            s2 = [s for _, s in idx.get(n2, [])]
            for ti, s in idx.get(n1, []):
                if ti in done_idx:
                    continue
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1.0:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                dmax = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
                far = max(3 * pp, 3 * (s[4] + 0.15))
                tgt = s[4] + 0.25
                n = max(1, int(L / 0.25))
                w = L / n
                ok = {nid.get(n1, -9), 0}
                samples = []  # (k, shift, ex, ey) for loose points else None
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
                    if best is None or best[0] > far or best[0] <= dmax:
                        samples.append(None)
                        continue
                    o = best[1]
                    dx, dy = o[2] - o[0], o[3] - o[1]
                    t = max(0, min(1, ((px - o[0]) * dx + (py - o[1]) * dy) / (dx * dx + dy * dy)))
                    qx, qy = o[0] + t * dx, o[1] + t * dy
                    dist = best[0]
                    ex, ey = (qx - px) / dist, (qy - py) / dist  # toward n2
                    sh = dist - tgt
                    if sh < 0.05:
                        samples.append(None)
                        continue
                    samples.append((sh, ex, ey))
                # longest run with the same side
                runs, cur = [], []
                for k, sm in enumerate(samples + [None]):
                    if sm is not None and cur and (sm[1], sm[2]) == cur[-1][1:3]:
                        cur.append((k,) + sm[1:3] + (sm[0],))
                    elif sm is not None and not cur:
                        cur = [(k, sm[1], sm[2], sm[0])]
                    else:
                        if cur:
                            runs.append(cur)
                        cur = [(k, sm[1], sm[2], sm[0])] if sm is not None else []
                best_run = max(runs, key=len, default=None)
                if not best_run:
                    continue
                sh = min(r[3] for r in best_run)
                ex, ey = best_run[0][1], best_run[0][2]
                t0 = best_run[0][0] * w
                t1 = (best_run[-1][0] + 1) * w
                if t1 - t0 - 2 * sh < 0.5:
                    continue
                P = lambda t, off: (s[0] + ux * t + ex * off, s[1] + uy * t + ey * off)  # noqa: E731
                pts = [(s[0], s[1]), P(t0, 0), P(t0 + sh, sh), P(t1 - sh, sh), P(t1, 0), (s[2], s[3])]
                pts = [p for j, p in enumerate(pts) if j == 0 or math.hypot(p[0] - pts[j - 1][0], p[1] - pts[j - 1][1]) > 1e-3]
                bad = False
                for a, c in zip(pts, pts[1:]):
                    Lc = math.hypot(c[0] - a[0], c[1] - a[1])
                    for j in range(int(Lc / 0.1) + 1):
                        f = j * 0.1 / Lc if Lc else 0
                        x, y = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
                        if not m.clear_at(g, x, y, s[5], ok, s[4] / 2 + 0.2 + 0.005):
                            bad = True
                            break
                    if bad:
                        break
                if not bad:
                    gain = t1 - t0 - 2 * sh
                    moves.append((ti, pts, s[4], b["layers"][s[5]], b["tracks"][ti][6], gain))
                    done_idx.add(ti)
    return moves


def apply(name, moves, out):
    src = (RUN / name / "s0" / "routed.kicad_pcb").read_text()
    blocks = list(re.finditer(r"\n\t\(segment\n.*?\n\t\)", src, re.S))
    rep = {mv[0]: mv for mv in moves}
    res, last = [], 0
    for bi_, mt in enumerate(blocks):
        if bi_ in rep:
            ti, pts, wd, layer, net, _ = rep[bi_]
            new = ""
            for a, c in zip(pts, pts[1:]):
                new += (f'\n\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {c[0]:.4f} {c[1]:.4f})\n\t\t(width {wd})\n'
                        f'\t\t(layer "{layer}")\n\t\t(net {net})\n\t\t(uuid "e2660000-0000-4000-8000-{bi_:06d}{pts.index(c):06d}")\n\t)')
            res += [src[last:mt.start()], new]
            last = mt.end()
    res.append(src[last:])
    Path(out).write_text("".join(res))


if __name__ == "__main__":
    full = [p.name for p in RUN.iterdir() if (p / "s0").is_dir()]
    name = next(f for f in full if f.startswith(sys.argv[1]))
    mv = plan(name)
    out = ROOT / "runs/builder/e266" / name
    out.mkdir(parents=True, exist_ok=True)
    apply(name, mv, out / "tight.kicad_pcb")
    print(json.dumps({"board": name, "moved_segments": len(mv), "gain_mm": round(sum(x[5] for x in mv))}))
