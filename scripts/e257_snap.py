"""E257 part B (arm S): leader-plus-offset copies after v40 on clean boards. Informational.
Per bundle with A loss: leader = longest v40 copper; each follower's lane = leader chain offset by k*pitch toward its side.
Free runs of the lane (clear of other nets' copper/pads/vias/edge, own copper ignored) are spliced into the follower's own
v40 path (2-pin simple chains only) via straight/dogleg joins of <=3 mm on the run's layer. Accept per wire if all new
copper clears everything and the bundle's once-counted kept mm rises.
usage: uv run python scripts/e257_snap.py [board ...] -> runs/builder/e257/s1_<board>.json + routed_e257.kicad_pcb"""
import json, math, re, sys, uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import e255_split as e5  # noqa: E402
import e257_ceiling as ce  # noqa: E402

ap = e5.ap
OUT = ROOT / "runs/builder/e257"
STEP, JOIN_MAX, MINRUN, EDGE = 0.2, 3.0, 1.5, 0.3
NEED = ["pcbench__srambo_1_srambo_1", "pcbench__kitspace_Control_20Board", "pcbench__tiny-8088_Computer",
        "pcbench__wavegen_waveform-generator", "pcbench__Thremal-Printer_thermal_printer"]


class Index:
    def __init__(self, tracks, vias, pads, nets, nl, edges):
        self.g, self.nets, self.edges = {}, nets, edges
        C = ce.CELL
        def add(layer, net, x0, y0, x1, y1, item):
            for gx in range(int(x0 // C), int(x1 // C) + 1):
                for gy in range(int(y0 // C), int(y1 // C) + 1):
                    self.g.setdefault((layer, gx, gy), []).append((net, item))
        for t in tracks:
            add(t[5], nets[t[6]], min(t[0], t[2]) - t[4], min(t[1], t[3]) - t[4], max(t[0], t[2]) + t[4],
                max(t[1], t[3]) + t[4], ("s", t))
        for v in vias:
            for li in range(nl):
                if v[5] >> li & 1:
                    add(li, nets[v[4]], v[0] - v[2], v[1] - v[2], v[0] + v[2], v[1] + v[2], ("c", (v[0], v[1], v[2] / 2)))
        for p in pads:
            r = max(p[2], p[3]) / 2
            for li in range(nl):
                if p[6] >> li & 1:
                    add(li, nets[p[7]], p[0] - r, p[1] - r, p[0] + r, p[1] + r, ("c", (p[0], p[1], r)))

    def ok(self, layer, x, y, hw, clr, net):
        C = ce.CELL
        cx, cy = int(x // C), int(y // C)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for o_net, (k, d) in self.g.get((layer, cx + dx, cy + dy), ()):
                    if o_net == net:
                        continue
                    dist = (ap._pt_seg(x, y, d) - d[4] / 2) if k == "s" else math.hypot(x - d[0], y - d[1]) - d[2]
                    if dist < hw + clr:
                        return False
        for e in self.edges:
            for i in range(0, len(e) - 2, 2):
                if ap._pt_seg(x, y, (e[i], e[i + 1], e[i + 2], e[i + 3])) < hw + EDGE:
                    return False
        return True

    def seg_ok(self, layer, a, b, hw, clr, net):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / STEP))
        return all(self.ok(layer, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, hw, clr, net)
                   for i in range(n + 1))


def follower_path(b, net_i, ends):
    """ordered list of ('s', seg) / ('v', via) from end a to end b; None if not a simple 2-pin chain."""
    segs = [t for t in b["tracks"] if t[6] == net_i]
    vias = [v for v in b["vias"] if v[4] == net_i]
    if not segs:
        return None
    key = lambda x, y: (round(x, 3), round(y, 3))
    adj = {}
    for i, s in enumerate(segs):
        for p in ((s[0], s[1]), (s[2], s[3])):
            adj.setdefault((key(*p), s[5]), []).append(("s", i))
    for j, v in enumerate(vias):
        for li in range(len(b["layers"])):
            if v[5] >> li & 1:
                adj.setdefault((key(v[0], v[1]), li), []).append(("v", j))
    # a chain: every (point,layer) node touches <=2 items
    if any(len(x) > 2 for x in adj.values()):
        return None
    # start: item whose endpoint is nearest end a
    best = min(((math.hypot(p[0] - ends[0][0], p[1] - ends[0][1]), i, e) for i, s in enumerate(segs)
                for e, p in ((0, (s[0], s[1])), (1, (s[2], s[3])))), default=None)
    if best is None or best[0] > 1.0:
        return None
    path, used = [], set()
    i, e = best[1], best[2]
    s = segs[i]
    if e == 1:
        s = (s[2], s[3], s[0], s[1]) + tuple(s[4:])
    cur = ("s", i, s)
    while cur:
        path.append(cur)
        used.add((cur[0], cur[1]))
        if cur[0] == "s":
            s = cur[2]
            node = (key(s[2], s[3]), s[5])
            nxt = [x for x in adj.get(node, []) if x not in used]
            # a via at this point on this layer continues to the other layers
            if nxt:
                k, j = nxt[0]
                if k == "s":
                    t = segs[j]
                    if key(t[0], t[1]) != node[0]:
                        t = (t[2], t[3], t[0], t[1]) + tuple(t[4:])
                    cur = ("s", j, t)
                else:
                    cur = ("v", j, vias[j], s[5])
            else:
                cur = None
        else:
            v, frm = cur[2], cur[3]
            p = key(v[0], v[1])
            nxt = None
            for li in range(len(b["layers"])):
                if li != frm and v[5] >> li & 1:
                    for x in adj.get((p, li), []):
                        if x not in used and x[0] == "s":
                            nxt = (x[1], li)
            if nxt:
                t = segs[nxt[0]]
                if key(t[0], t[1]) != p:
                    t = (t[2], t[3], t[0], t[1]) + tuple(t[4:])
                cur = ("s", nxt[0], t)
            else:
                cur = None
    if len(used) != len(segs) + len(vias):
        return None
    last = path[-1]
    if last[0] != "s" or math.hypot(last[2][2] - ends[1][0], last[2][3] - ends[1][1]) > 1.0:
        return None
    return path


def lane_runs(chain, off, side, idx, fol, hw, clr, layer):
    """polyline of the offset chain, split into free runs (lists of points)."""
    pts = []
    for s in chain:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        nx, ny = -uy * side, ux * side
        pts += [(s[0] + nx * off, s[1] + ny * off), (s[2] + nx * off, s[3] + ny * off)]
    runs, cur = [], []
    for a, c in zip(pts, pts[1:]):
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        n = max(1, int(L / STEP))
        for i in range(n + 1):
            p = (a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n)
            if idx.ok(layer, p[0], p[1], hw, clr, fol):
                if i == 0 or not cur:
                    cur.append(p)
                else:
                    cur.append(p)
            else:
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
    if len(cur) > 1:
        runs.append(cur)
    out = []
    for r in runs:  # thin the polyline: keep points where direction changes
        q = [r[0]]
        for i in range(1, len(r) - 1):
            d1 = (r[i][0] - q[-1][0], r[i][1] - q[-1][1])
            d2 = (r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1])
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) > 1e-3 * max(1e-9, math.hypot(*d1) * math.hypot(*d2)) * 1e1:
                q.append(r[i])
        q.append(r[-1])
        L = sum(math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]) for i in range(len(q) - 1))
        if L >= MINRUN:
            out.append(q)
    return out


def near_points(path, layer, p):
    """candidate join points on the follower's path segments of this layer: (dist, path index, point)."""
    c = []
    for k, it in enumerate(path):
        if it[0] != "s" or it[2][5] != layer:
            continue
        s = it[2]
        dx, dy = s[2] - s[0], s[3] - s[1]
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - s[0]) * dx + (p[1] - s[1]) * dy) / L2))
        q = (s[0] + t * dx, s[1] + t * dy)
        d = math.hypot(p[0] - q[0], p[1] - q[1])
        if d <= JOIN_MAX:
            c.append((d, k, t, q))
    return sorted(c, key=lambda z: z[0])[:4]


def join_shapes(idx, layer, a, b, hw, clr, net):
    """straight or dogleg polyline from a to b that clears everything; None if none does."""
    if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4:
        return [a]
    opts = [[a, b], [a, (a[0], b[1]), b], [a, (b[0], a[1]), b]]
    for o in opts:
        if all(idx.seg_ok(layer, o[i], o[i + 1], hw, clr, net) for i in range(len(o) - 1)):
            return o
    return None


def kept_bundle(sb_by_net, nets, owner, bi, pp):
    tot = 0.0
    for n1, n2 in zip(nets, nets[1:]):
        if owner[n1] != bi or owner[n2] != bi:
            continue
        tot += ap._side_by_side(sb_by_net.get(n1), sb_by_net.get(n2), pitch=pp)
    return tot


def run(name):
    d = e5.RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi_ = ap.parse_board(inp)
    bundles = ap.find_bundles(bi_, str(inp), ap.ratsnest(bi_, max_pads=5000))
    b = ap.parse_board(rt)
    rules = ap.board_rules(str(inp), routed=b)
    clr = rules["clearance"] + 0.01
    nl = len(b["layers"])
    res = e5.run(name)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    name2i = {n: i for i, n in enumerate(b["nets"]) if n}
    removed, added_segs, added_vias_keep = [], [], []
    st = Counter()
    rej = Counter()
    order = sorted(range(len(bundles)), key=lambda i: -res["rows"][i]["A"])
    for bi in order:
        bd = bundles[bi]
        A = res["rows"][bi]["A"]
        if A <= 0:
            continue
        nets = [n for n in bd["nets"] if owner[n] == bi]
        sb = ap._segs_by_net(b)
        lens = {n: sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in sb.get(n, [])) for n in nets}
        if not nets or max(lens.values()) < 1:
            continue
        lead = max(nets, key=lambda n: lens[n])
        li_ = nets.index(lead)
        ia = bd["nets"].index(lead)
        ea = bd["ends_a"][min(ia, len(bd["ends_a"]) - 1)]
        eb = bd["ends_b"][min(ia, len(bd["ends_b"]) - 1)]
        ax, ay = eb[0] - ea[0], eb[1] - ea[1]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        # followers outward from the leader, one at a time
        fols = sorted((n for n in nets if n != lead), key=lambda n: abs(nets.index(n) - li_))
        for fol in fols:
            k = abs(nets.index(fol) - li_)
            fi_b = bd["nets"].index(fol)
            if fi_b >= len(bd["ends_a"]) or fi_b >= len(bd["ends_b"]):
                continue
            fa, fb = bd["ends_a"][fi_b], bd["ends_b"][fi_b]
            side = 1.0 if (ax * (fa[1] - ea[1]) - ay * (fa[0] - ea[0])) > 0 else -1.0
            fn = name2i.get(fol)
            if fn is None:
                continue
            w = rules["widths"].get(fol, rules["default_width"])
            off = k * (w + clr - 0.01)
            sb = ap._segs_by_net(b)
            before = kept_bundle(sb, nets, owner, bi, pp)
            for layer in sorted(set(s[5] for s in sb[lead])):
                chain = ce.walk([s for s in sb[lead] if s[5] == layer], ea)
                idx = Index(b["tracks"], b["vias"], b["pads"], b["nets"], nl, b["edges"])
                runs = lane_runs(chain, off, side, idx, fol, w / 2, clr, layer)
                runs.sort(key=lambda r: -sum(math.hypot(r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]) for i in range(len(r) - 1)))
                for run_ in runs:
                    st["tried"] += 1
                    path = follower_path(b, fn, (fa, fb))
                    if path is None:
                        rej["join:not a simple 2-pin chain"] += 1
                        break
                    P, Q = run_[0], run_[-1]
                    cp, cq = near_points(path, layer, P), near_points(path, layer, Q)
                    if not cp or not cq:
                        rej["join:no own copper within 3mm"] += 1
                        continue
                    done = False
                    why = Counter()
                    for dp, kp, tp, qp in cp:
                        for dq, kq, tq, qq in cq:
                            ka, kb = (kp, kq)
                            pa, pb, rr = qp, qq, run_
                            posp, posq = kp + tp, kq + tq
                            if posp > posq:
                                pa, pb, rr = qq, qp, run_[::-1]
                                ka, kb = kq, kp
                                tpa, tpb = tq, tp
                            elif posp == posq:
                                why["join:same point"] += 1
                                continue
                            else:
                                tpa, tpb = tp, tq
                            j1 = join_shapes(idx, layer, pa, rr[0], w / 2, clr, fol)
                            j2 = join_shapes(idx, layer, rr[-1], pb, w / 2, clr, fol)
                            if j1 is None or j2 is None:
                                why["join:join blocked"] += 1
                                continue
                            # new chain for follower
                            sa, sb_ = path[ka][2], path[kb][2]
                            newp = []
                            poly = j1 + list(rr) + j2
                            for i in range(len(poly) - 1):
                                if math.hypot(poly[i + 1][0] - poly[i][0], poly[i + 1][1] - poly[i][1]) > 1e-4:
                                    newp.append((poly[i][0], poly[i][1], poly[i + 1][0], poly[i + 1][1], w, layer, fn))
                            # keep head of path[ka] up to pa, tail of path[kb] from pb
                            keep, drop = [], []
                            for q_, it in enumerate(path):
                                if q_ < ka or q_ > kb:
                                    keep.append(it)
                                    continue
                                drop.append(it)
                            pre = []
                            if math.hypot(pa[0] - sa[0], pa[1] - sa[1]) > 1e-4:
                                pre = [(sa[0], sa[1], pa[0], pa[1]) + tuple(sa[4:])]
                            post = []
                            if math.hypot(pb[0] - sb_[2], pb[1] - sb_[3]) > 1e-4:
                                post = [(pb[0], pb[1], sb_[2], sb_[3]) + tuple(sb_[4:])]
                            # trial board state
                            drop_segs = [it[2] for it in drop if it[0] == "s"]
                            drop_vias = [it[2] for it in drop if it[0] == "v"]
                            new_all = pre + newp + post
                            # new copper must clear others (join/run already did; pre/post are sub-pieces of own copper)
                            tr_keys = {tuple(s[:4]) + (s[5],) for s in drop_segs}
                            trial_tracks = [t for t in b["tracks"] if not (t[6] == fn and (tuple(t[:4]) + (t[5],) in tr_keys
                                            or (t[2], t[3], t[0], t[1], t[5]) in tr_keys))] + [list(s) for s in new_all]
                            sb2 = ap._segs_by_net({"tracks": trial_tracks, "nets": b["nets"]})
                            after = kept_bundle(sb2, nets, owner, bi, pp)
                            if after <= before + 0.05:
                                why["kept-not-up"] += 1
                                continue
                            trial_vias = [v for v in b["vias"] if not (v[4] == fn and any(
                                abs(v[0] - dv[0]) < 1e-3 and abs(v[1] - dv[1]) < 1e-3 for dv in drop_vias))]
                            removed.append((fn, [tuple(s[:4]) + (s[5],) for s in drop_segs], [tuple(v[:2]) for v in drop_vias]))
                            added_segs.append((fn, [list(s) for s in new_all]))
                            b["tracks"], b["vias"] = trial_tracks, trial_vias
                            st["accepted"] += 1
                            st["gain_mm"] += after - before
                            before = after
                            done = True
                            break
                        if done:
                            break
                    if done:
                        st["joined"] += 1
                        idx = Index(b["tracks"], b["vias"], b["pads"], b["nets"], nl, b["edges"])
                    else:
                        for kk, vv in why.items():
                            rej[kk] += 1
                        if not why:
                            rej["join:none"] += 1
                        st["joined"] += 1 if any(not x.startswith("join") for x in why) else 0
    return b, removed, added_segs, st, rej


def write_board(src, dst, b, removed, added_segs):
    text = Path(src).read_text()
    rm_s, rm_v = {}, {}
    for fn, segs, vias in removed:
        for s in segs:
            rm_s.setdefault(fn, set()).add(s)
        for v in vias:
            rm_v.setdefault(fn, set()).add(v)
    # a segment removed by a later splice may be one added by an earlier one: those never reach the file (handled below)
    out, i, n = [], 0, len(text)
    pat = re.compile(r"\n\t\((segment|via)\n")
    pos = 0
    kept_text = []
    for m in pat.finditer(text):
        if m.start() < pos:
            continue
        # block ends at "\n\t)\n"
        e = text.index("\n\t)", m.end()) + 3
        blk = text[m.start():e]
        net = int(re.search(r"\(net (\d+)\)", blk).group(1))
        drop = False
        if net in rm_s and m.group(1) == "segment":
            st = re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", blk)
            en = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", blk)
            ly = re.search(r'\(layer "([^"]+)"\)', blk).group(1)
            li = b["layers"].index(ly)
            k1 = (round(float(st.group(1)), 4), round(float(st.group(2)), 4), round(float(en.group(1)), 4), round(float(en.group(2)), 4), li)
            k2 = (k1[2], k1[3], k1[0], k1[1], li)
            drop = k1 in rm_s[net] or k2 in rm_s[net]
        elif net in rm_v and m.group(1) == "via":
            at = re.search(r"\(at ([-\d.]+) ([-\d.]+)\)", blk)
            drop = any(abs(float(at.group(1)) - v[0]) < 1e-3 and abs(float(at.group(2)) - v[1]) < 1e-3 for v in rm_v[net])
        if drop:
            kept_text.append((m.start(), e))
        pos = e
    res, last = [], 0
    for s, e in kept_text:
        res.append(text[last:s])
        last = e
    res.append(text[last:])
    t = "".join(res)
    # add new copper = final state of the changed nets' tracks that are not in the original file
    orig = {(round(x[0], 4), round(x[1], 4), round(x[2], 4), round(x[3], 4), x[5], x[6]) for x in ap.parse_board(src)["tracks"]}
    add = []
    for t_ in b["tracks"]:
        key = (t_[0], t_[1], t_[2], t_[3], t_[5], t_[6])
        rkey = (t_[2], t_[3], t_[0], t_[1], t_[5], t_[6])
        if t_[6] in rm_s and key not in orig and rkey not in orig:
            add.append(f'\t(segment\n\t\t(start {t_[0]:.4f} {t_[1]:.4f})\n\t\t(end {t_[2]:.4f} {t_[3]:.4f})\n\t\t(width {t_[4]})\n'
                       f'\t\t(layer "{b["layers"][t_[5]]}")\n\t\t(net {t_[6]})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    j = t.rstrip().rfind(")")
    t = t[:j].rstrip("\n") + "\n" + "".join(add) + ")\n"
    Path(dst).write_text(t)


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    from eval import drc, metrics
    for name in names:
        d = e5.RUN / name / "s0"
        b, removed, added, st, rej = run(name)
        dst = OUT / f"{name}_e257.kicad_pcb"
        write_board(d / "routed.kicad_pcb", dst, b, removed, added)
        k0 = e5.run(name)
        k1 = e5.run(name, rt_override=dst)
        sum0 = lambda r: sum(x["K"] for x in r["rows"])
        nb = ap.parse_board(dst)
        opens0 = len(ap.ratsnest(ap.parse_board(d / "routed.kicad_pcb"), max_pads=5000))
        opens1 = len(ap.ratsnest(nb, max_pads=5000))
        r0 = drc.run(d / "routed.kicad_pcb", rules_from=d / "routed.kicad_pcb", severity_overrides=metrics.POLICY)
        r1 = drc.run(dst, rules_from=d / "routed.kicad_pcb", severity_overrides=metrics.POLICY)
        row = {"board": name, "stats": dict(st), "rejected": dict(rej), "kept0": round(sum0(k0)), "kept1": round(sum0(k1)),
               "opens0": opens0, "opens1": opens1, "drc0": r0, "drc1": r1}
        (OUT / f"s1_{name}.json").write_text(json.dumps(row, default=str))
        print(json.dumps({k: row[k] for k in ("board", "stats", "rejected", "kept0", "kept1", "opens0", "opens1")}, default=str)[:600])


if __name__ == "__main__":
    main(sys.argv[1:] or NEED)
