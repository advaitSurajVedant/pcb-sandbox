"""E345: where the designer's replayed bus paths (arm R, E343_PADFIX=1, runs/builder/e343/work/<board>/R) lose side-by-side length.
python3 scripts/e345_split.py [board ...]   -> runs/builder/e345/table.txt, rows.jsonl
Per designer adjacent-pair side-by-side mm, first step that loses it:
 a not in the lay's planned wires | f multi-pin tree net | b both planned but in other groups / not adjacent in our ribbon
 d planned, not laid (dropped by pad / wire checks) | m planned, not laid (no 1-via designer path) | c outside the laid span
 e cut at extract (lane longer than the track copper) | g other (laid, covered, still not beside)
Bundle loss = designer mm - min(ours, designer) as in the bundle score; pair deficits are scaled to it, so kept + buckets = designer mm."""
import sys, json, math, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e338_lay_search as m

OUT = ROOT / "runs/builder/e345"
BK = ["a", "f", "b", "d", "m", "c", "e", "g"]
a = m.e5.ap()


def samples(segs1, segs2, pitch, clearance=0.15, step=0.25):
    """the designer's side-by-side samples of net 1 beside net 2: list of (x, y, layer, mm)"""
    out = []
    if not segs1 or not segs2:
        return out
    cell = 2.0
    grid = {}
    for s in segs2:
        for gx in range(int(min(s[0], s[2]) // cell) - 1, int(max(s[0], s[2]) // cell) + 2):
            for gy in range(int(min(s[1], s[3]) // cell) - 1, int(max(s[1], s[3]) // cell) + 2):
                grid.setdefault((gx, gy, s[5]), []).append(s)
    for s in segs1:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        dmax = max(0.6, 2.5 * (s[4] + clearance), 1.2 * pitch)
        n = max(1, int(L / step))
        for k in range(n):
            px, py = s[0] + ux * (k + 0.5) * L / n, s[1] + uy * (k + 0.5) * L / n
            for o in grid.get((int(px // cell), int(py // cell), s[5]), ()):
                Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                    continue
                if a._pt_seg(px, py, o) <= dmax:
                    out.append((px, py, s[5], L / n))
                    break
    return out


def poly_dist(px, py, pts):
    return min(a._pt_seg(px, py, (pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])) for i in range(len(pts) - 1))


def lane_len(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def a_len(ss):
    return sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in ss)


def board(n):
    wd = ROOT / "runs/builder/e343/work" / n / "R"
    src, inp = m.e5.board_paths(n)
    des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
    lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
    bi = a.parse_board(Path(wd / "input.kicad_pcb"))
    seg_in = a.ratsnest(bi, max_pads=5000)
    bundles = a.find_bundles(bi, str(wd / "input.kicad_pcb"), seg_in)
    ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
    db = a._segs_by_net(a.parse_board(des))
    npads = collections.Counter(bi["nets"][p[7]] for p in bi["pads"] if p[7] and p[7] < len(bi["nets"]))
    planned = set(lj["nets"])
    lanes = collections.defaultdict(list)
    for l in lj["lanes"]:
        lanes[l["net"]].append(l)
    grp = {k: set(l["group"] for l in v) for k, v in lanes.items()}
    short = {k: sum(lane_len(l["pts"]) for l in v) - sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in ob.get(k, [])) for k, v in lanes.items()}
    tot = dict.fromkeys(BK, 0.0)
    kept = des_all = 0.0
    for bd in bundles:
        nets = bd["nets"]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        pairs = []
        for i in range(len(nets) - 1):
            n1, n2 = nets[i], nets[i + 1]
            d_s = samples(db.get(n1), db.get(n2), pp)
            d_p = sum(s[3] for s in d_s)
            o_p = a._side_by_side(ob.get(n1), ob.get(n2), pitch=pp)
            pairs.append((n1, n2, d_s, d_p, o_p))
        sd, so = sum(p[3] for p in pairs), sum(p[4] for p in pairs)
        loss = sd - min(sd, so)
        kept += sd - loss
        des_all += sd
        defs = [max(p[3] - p[4], 0.0) for p in pairs]
        sdef = sum(defs)
        if loss <= 0 or sdef <= 0:
            continue
        for (n1, n2, d_s, d_p, o_p), df in zip(pairs, defs):
            if df <= 0:
                continue
            df *= loss / sdef
            cat = None
            if n1 not in planned or n2 not in planned:
                cat = "a"
            elif npads[n1] > 2 or npads[n2] > 2:
                cat = "f"
            elif n1 not in lanes or n2 not in lanes:
                cat = "d" if any(x in lanes or x in planned for x in (n1, n2)) else "m"
            elif not (grp[n1] & grp[n2]):
                cat = "b"
            if cat:
                tot[cat] += df
                continue
            # both laid in one group: samples beyond the laid span, then cut at extract, then the rest
            far = 0.0
            for (x, y, L, mm) in d_s:
                dd = min(poly_dist(x, y, l["pts"]) for k in (n1, n2) for l in lanes[k])
                if dd > 1.0:
                    far += mm
            c = min(df, far)
            tot["c"] += c
            rest = df - c
            e = min(rest, max(short.get(n1, 0), 0) + max(short.get(n2, 0), 0))
            tot["e"] += e
            tot["g"] += rest - e
    # net-length accounting (the coverage column of E343): designer length D vs ours O on each bundle net
    bn = []
    for bd in bundles:
        for x in bd["nets"]:
            if x not in bn:
                bn.append(x)
    nt = dict.fromkeys(BK + ["over"], 0.0)
    D = O = 0.0
    for x in bn:
        d_n = a_len(db.get(x, []))
        o_n = a_len(ob.get(x, []))
        D += d_n
        O += o_n
        ls, ov = max(d_n - o_n, 0), max(o_n - d_n, 0)
        nt["over"] += ov
        if x not in planned:
            nt["a"] += ls
        elif npads[x] > 2:
            nt["f"] += ls
        elif x not in lanes:
            nt["d"] += ls
        else:
            e = min(ls, max(short.get(x, 0), 0))
            nt["e"] += e
            nt["c"] += ls - e
    return des_all, kept, tot, (D, O, nt)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or [json.loads(l)["board"] for l in open(ROOT / "runs/builder/e343/rows_step1.jsonl") if json.loads(l)["arm"] == "R"]
    rows, lines = [], []
    T = dict.fromkeys(BK, 0.0)
    TD = TK = 0.0
    NT, ND, NO, covs = {}, 0.0, 0.0, []
    for n in names:
        try:
            d, k, t, (D, O, nt) = board(n)
        except Exception as ex:
            lines.append("%-40s ERR %s" % (n[:40], str(ex)[:60]))
            continue
        err = abs(k + sum(t.values()) - d) / d if d else 0
        rows.append(dict(board=n, designer_mm=round(d, 1), kept_mm=round(k, 1), **{b: round(v, 1) for b, v in t.items()}, sum_err=round(err, 4), net_des=round(D, 1), net_ours=round(O, 1), cov=round(O / D, 3) if D else None, net={b: round(v, 1) for b, v in nt.items()}))
        lines.append("%-40s des %7.1f kept %7.1f (%.2f) | " % (n[:40], d, k, k / d if d else 0) + " ".join("%s %.0f" % (b, t[b]) for b in BK))
        lines.append('   net-length D %.0f O %.0f cov %.2f | ' % (D, O, O / D if D else 0) + ' '.join('%s %.0f' % (b, v) for b, v in nt.items()))
        for b in BK:
            T[b] += t[b]
        for b in nt:
            NT[b] = NT.get(b, 0) + nt[b]
        ND += D; NO += O; covs.append(O / D if D else 0)
        TD += d
        TK += k
    lines.append("%-40s des %7.1f kept %7.1f (%.3f) | " % ("TOTAL", TD, TK, TK / TD if TD else 0) + " ".join("%s %.0f (%.1f%%)" % (b, T[b], 100 * T[b] / TD if TD else 0) for b in BK))
    lines.append('NET-LENGTH TOTAL D %.0f O %.0f pooled cov %.3f mean cov %.3f | ' % (ND, NO, NO / ND if ND else 0, sum(covs) / max(len(covs), 1)) + ' '.join('%s %.0f (%.1f%%)' % (b, v, 100 * v / ND if ND else 0) for b, v in NT.items()))
    (OUT / "table.txt").write_text("\n".join(lines) + "\n")
    (OUT / "rows.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(lines[-2]); print(lines[-1])


if __name__ == "__main__":
    main()
