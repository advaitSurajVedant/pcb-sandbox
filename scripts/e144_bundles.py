"""E144: a corrected bundle finder (E142 imports find_bundles). Same output shape as via_plan's rows
({"a","b","n","one_layer","crossers","nets"}), plus "items" (connection indices), "via" (the parts the wire passes through).

Differences from the order test in tools/autopsy.py (_pad_owners + 3-connection rule):
  1. a connection that ends on a 2-pad passive (R, C, L, ferrite: the signal passes through it) is followed through to the
     far ends of the passive's other net, so chip -> series resistor -> connector counts as chip -> connector;
  2. a part with several pad rows is split into its rows (cluster pads by the axis of the row) so a two-row connector
     gives two bundle ends, each with its own order;
  3. the same 3-connection minimum, but counted after (1) and (2).
"""
import importlib.util, math, sys, collections
from pathlib import Path

_spec = importlib.util.spec_from_file_location("autopsy", str(Path(__file__).resolve().parents[1] / "tools/autopsy.py"))
A = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("autopsy", A)
_spec.loader.exec_module(A)  # type: ignore


def part_pads(path):
    """ref -> list of (x, y, net_name) for every pad of the board file (net from the pad's own record via parse_board)."""
    own = A._pad_owners(str(path))
    return own


def find_bundles(inp_path, min_n=3, through=True, split_rows=True, level="net", max_parts=6):
    bi = A.parse_board(Path(inp_path))
    seg = A.ratsnest(bi, max_pads=5000)
    own = A._pad_owners(str(inp_path))
    pidx = {}
    for p in bi["pads"]:
        pidx.setdefault((round(p[0], 1), round(p[1], 1)), []).append((p[0], p[1], p))
    nets = bi["nets"]
    # parts: ref -> number of pads
    npads = collections.Counter()
    for lst in own.values():
        for it in lst:
            npads[it[2]] += 1

    def ref_of(x, y):
        o = A._near(own, x, y)
        return o[2] if o else None

    # per pad (rounded xy) -> segment indices touching it
    touch = collections.defaultdict(list)
    for i, s in enumerate(seg):
        touch[(round(s[0], 1), round(s[1], 1))].append((i, 0))
        touch[(round(s[2], 1), round(s[3], 1))].append((i, 1))
    # 2-pad passives: ref -> its two pad xy
    pass_pads = collections.defaultdict(list)
    for lst in own.values():
        for it in lst:
            if npads[it[2]] == 2:
                pass_pads[it[2]].append((it[0], it[1]))

    def far_ends(i, end):
        """Ends of connection i, followed through a 2-pad part at its `end` (0/1) into the part's other net."""
        s = seg[i]
        x, y = (s[0], s[1]) if end == 0 else (s[2], s[3])
        r = ref_of(x, y)
        if not through or r is None or r not in pass_pads or len(pass_pads[r]) != 2:
            return [(x, y, r, None)]
        a, b = pass_pads[r]
        ox, oy = b if math.hypot(a[0] - x, a[1] - y) < math.hypot(b[0] - x, b[1] - y) else a
        outs = []
        for j, e in touch.get((round(ox, 1), round(oy, 1)), []):
            t = seg[j]
            fx, fy = (t[2], t[3]) if e == 0 else (t[0], t[1])
            fr = ref_of(fx, fy)
            if fr is not None and fr != r:
                outs.append((fx, fy, fr, r))
        return outs or [(x, y, r, None)]

    bundles = collections.defaultdict(list)
    for i, s in enumerate(seg):
        for ea in far_ends(i, 0):
            for eb in far_ends(i, 1):
                if ea[2] is None or eb[2] is None or ea[2] == eb[2]:
                    continue
                if (ea[3] is None) == (eb[3] is None) and ea[3] is not None:
                    continue  # passive on both ends: skip
                key = tuple(sorted((ea[2], eb[2])))
                if ea[2] == key[0]:
                    bundles[key].append((i, (ea[0], ea[1]), (eb[0], eb[1]), ea[3] or eb[3]))
                else:
                    bundles[key].append((i, (eb[0], eb[1]), (ea[0], ea[1]), ea[3] or eb[3]))
    if level == "net":
        bundles = _net_bundles(bi, own, npads, through, max_parts)
    netof = (lambda i: i) if level == "net" else (lambda i: seg[i][4])
    rows = []
    for key, items in bundles.items():
        # one connection can appear twice via different paths: dedupe on (i, ends)
        items = list(dict.fromkeys(items))
        groups = [items]
        if split_rows and len(items) >= 2:
            groups = _split(items)
            # a split that leaves a row with fewer than min_n connections drops them (ExG P20/P21: 3 and 4 signals on a
            # two-row header, split 2+1 / 2+2); keep the split only if it loses no bundle the whole set would give
            if len(items) >= min_n and sum(len(g) for g in groups if len(g) >= min_n) < len(items):
                groups = [items]
        for g in groups:
            if len(g) < min_n:
                continue
            ax = sum(e[1][0] for e in g) / len(g); ay = sum(e[1][1] for e in g) / len(g)
            bx = sum(e[2][0] for e in g) / len(g); by = sum(e[2][1] for e in g) / len(g)
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy)
            if L < 1e-6:
                continue
            px, py = -dy / L, dx / L
            oa = sorted(range(len(g)), key=lambda k: g[k][1][0] * px + g[k][1][1] * py)
            ob = sorted(range(len(g)), key=lambda k: g[k][2][0] * px + g[k][2][1] * py)
            rb = {k: r for r, k in enumerate(ob)}
            keep = A._lis([rb[k] for k in oa])
            rows.append({"a": key[0], "b": key[1], "n": len(g), "one_layer": len(keep), "crossers": len(g) - len(keep),
                         "items": sorted({g[oa[p]][0] for p in keep}), "all_items": sorted({e[0] for e in g}),
                         "through": sorted({e[3] for e in g if e[3]})[:6],
                         "nets": sorted({nets[netof(g[oa[p]][0])] for p in keep})[:40]})
    rows.sort(key=lambda r: -r["n"])
    return rows, seg, bi


def _split(items):
    """Split a bundle by pad rows at each end: cluster ends whose coordinate across the bundle axis differs by > 1.2 mm
    from the cluster before it (rows of a two-row connector sit ~2.54 mm apart; pins of one row 0.5-2.54 mm along it)."""
    def rows_of(pts):
        xs = sorted(set(round(p[0], 1) for p in pts)); ys = sorted(set(round(p[1], 1) for p in pts))
        # rows run along the axis with more distinct values; rows are the distinct values on the other axis
        key = 1 if len(xs) >= len(ys) else 0
        vals = sorted(set(round(p[key], 1) for p in pts))
        cl, cur = [], [vals[0]]
        for v in vals[1:]:
            if v - cur[-1] > 1.2:
                cl.append(cur); cur = [v]
            else:
                cur.append(v)
        cl.append(cur)
        return key, [(c[0], c[-1]) for c in cl]
    ka, ra = rows_of([e[1] for e in items])
    kb, rb = rows_of([e[2] for e in items])
    if len(ra) == 1 and len(rb) == 1:
        return [items]
    out = collections.defaultdict(list)
    for e in items:
        ia = next((n for n, r in enumerate(ra) if r[0] - 0.05 <= e[1][ka] <= r[1] + 0.05), 0)
        ib = next((n for n, r in enumerate(rb) if r[0] - 0.05 <= e[2][kb] <= r[1] + 0.05), 0)
        out[(ia, ib)].append(e)
    return list(out.values())


def _net_bundles(bi, own, npads, through, max_parts):
    """Net-level connections: for every net with at most max_parts parts, every pair of multi-pad parts on it (or one
    2-pad passive away) is one connection, its ends the closest pad of each on that net. The ratsnest (a minimum spanning
    tree per net) hides the pair when a third part sits between them; this doesn't."""
    pads = collections.defaultdict(lambda: collections.defaultdict(list))   # net -> ref -> [(x,y)]
    for p in bi["pads"]:
        o = A._near(own, p[0], p[1])
        if o and p[7]:
            pads[p[7]][o[2]].append((p[0], p[1]))
    out = collections.defaultdict(list)
    for n, parts in pads.items():
        if len(parts) > max_parts:
            continue
        ends = {}   # ref -> (pads, via)
        for r, pl in parts.items():
            if npads[r] > 2:
                ends[r] = (pl, None)
            elif through:
                for n2, parts2 in pads.items():
                    pass
        if through:
            for r in [r for r in parts if npads[r] == 2]:
                for n2, parts2 in _other_nets(pads, r, n):
                    if len(parts2) > max_parts:
                        continue
                    for r2, pl2 in parts2.items():
                        if npads[r2] > 2 and r2 not in ends:
                            ends[r2] = (pl2, r)
        refs = sorted(ends)
        for ia in range(len(refs)):
            for ib in range(ia + 1, len(refs)):
                a, b = refs[ia], refs[ib]
                if ends[a][1] and ends[b][1]:
                    continue
                best = min(((math.hypot(x[0] - y[0], x[1] - y[1]), x, y) for x in ends[a][0] for y in ends[b][0]))
                out[(a, b)].append((n, best[1], best[2], ends[a][1] or ends[b][1]))
    return out


_cache = {}


def _other_nets(pads, r, n):
    key = id(pads)
    if key not in _cache:
        idx = collections.defaultdict(list)
        for nn, parts in pads.items():
            for rr in parts:
                idx[rr].append(nn)
        _cache.clear()
        _cache[key] = idx
    return [(n2, pads[n2]) for n2 in _cache[key][r] if n2 != n]
