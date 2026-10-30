"""E224: crossings of a single wire with a bundle: label (who yields) and features.
Features use only facts a routed board also has (tracks, vias, pads), so the re-lay pass can reuse them.
crossings(b, found, is_power) -> list of dict rows; b = tools/autopsy.parse_board, found = autopsy.find_bundles.
Label: whichever of the two runs off its own net's main layer (most track length) at the crossing yielded."""
import math
from collections import defaultdict

R = 3.0
C = 3.0
CLASSES = ("single", "bundle", "both", "neither")
FEATS = ["bw", "b_top", "b_bot", "s_top", "s_bot", "n_s_pads", "s_near_kind_top", "s_near_kind_bot", "s_near_kind_thru",
         "s_far_kind_top", "s_far_kind_bot", "s_far_kind_thru", "d_s_near", "d_s_far", "s_pin_main_frac", "b_pin_main_frac",
         "d_b_near", "d_b_far", "crowd_top", "crowd_bot", "crowd_in", "n_cross_same", "sin_ang", "nl", "blen"]


def _inter(s, t):
    d = (s[2] - s[0]) * (t[3] - t[1]) - (s[3] - s[1]) * (t[2] - t[0])
    if abs(d) < 1e-9:
        return None
    u = ((t[0] - s[0]) * (t[3] - t[1]) - (t[1] - s[1]) * (t[2] - t[0])) / d
    v = ((t[0] - s[0]) * (s[3] - s[1]) - (t[1] - s[1]) * (s[2] - s[0])) / d
    if 0 <= u <= 1 and 0 <= v <= 1:
        return (s[0] + u * (s[2] - s[0]), s[1] + u * (s[3] - s[1]))
    return None


def _cells(t, c):
    for gx in range(int(min(t[0], t[2]) // c), int(max(t[0], t[2]) // c) + 1):
        for gy in range(int(min(t[1], t[3]) // c), int(max(t[1], t[3]) // c) + 1):
            yield gx, gy


def _kind(p, nl):
    top, bot = p[6] & 1, (p[6] >> (nl - 1)) & 1
    return "thru" if top and bot else "top" if top else "bot"


def _main(tracks):
    ln = defaultdict(float)
    for t in tracks:
        ln[t[5]] += math.hypot(t[2] - t[0], t[3] - t[1])
    return max(ln, key=ln.get) if ln else None


def crossings(b, found, is_power):
    nl = len(b["layers"])
    names = b["nets"]
    tr_by, pad_by = defaultdict(list), defaultdict(list)
    via_by = defaultdict(list)
    for t in b["tracks"]:
        if names[t[6]]:
            tr_by[names[t[6]]].append(t)
    for p in b["pads"]:
        if p[7] and names[p[7]]:
            pad_by[names[p[7]]].append(p)
    for v in b["vias"]:
        if v[4] and names[v[4]]:
            via_by[names[v[4]]].append((v[0], v[1]))
    bnets = set(x for fb in found for x in fb["nets"])
    others = [nm for nm in tr_by if nm not in bnets and not is_power(nm)]
    grid = defaultdict(list)
    for nm in others:
        for t in tr_by[nm]:
            for c in _cells(t, C):
                grid[c].append((nm, t))
    allg = defaultdict(list)
    for t in b["tracks"]:
        if names[t[6]]:
            for c in _cells(t, 2.0):
                allg[c].append(t)
    rows = []
    for bi, fb in enumerate(found):
        bt = [t for nm in fb["nets"] for t in tr_by.get(nm, [])]
        if not bt:
            continue
        mb = _main(bt)
        L = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in bt) / max(1, len(fb["nets"]))
        bp = [p for nm in fb["nets"] for p in pad_by.get(nm, [])]
        hits = defaultdict(list)
        for t in bt:
            seen = set()
            for c in _cells(t, C):
                for on, o in grid.get(c, ()):
                    if id(o) in seen:
                        continue
                    seen.add(id(o))
                    p = _inter(t, o)
                    if p:
                        hits[on].append((p, t, o))
        for on, lst in hits.items():
            ms = _main(tr_by[on])
            sp = pad_by.get(on, [])
            cl = []
            for h in lst:
                for c in cl:
                    if math.dist(c[0][0], h[0]) <= R:
                        c.append(h)
                        break
                else:
                    cl.append([h])
            for c in cl:
                P, tb, ts = c[0]
                lb, ls = tb[5], ts[5]
                sy, by = ls != ms, lb != mb
                who = "both" if sy and by else "single" if sy else "bundle" if by else "neither"
                ds = sorted(sp, key=lambda p: math.dist((p[0], p[1]), P))
                db = sorted(bp, key=lambda p: math.dist((p[0], p[1]), P))
                crowd = [0, 0, 0]
                for gx in range(int((P[0] - 2) // 2), int((P[0] + 2) // 2) + 1):
                    for gy in range(int((P[1] - 2) // 2), int((P[1] + 2) // 2) + 1):
                        for t in allg.get((gx, gy), ()):
                            if t is tb or t is ts:
                                continue
                            mx, my = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2
                            if math.hypot(mx - P[0], my - P[1]) <= 2.0:
                                crowd[0 if t[5] == 0 else 1 if t[5] == nl - 1 else 2] += 1
                a1 = math.atan2(tb[3] - tb[1], tb[2] - tb[0])
                a2 = math.atan2(ts[3] - ts[1], ts[2] - ts[0])
                f = {"bw": fb["wires"], "b_top": float(mb == 0), "b_bot": float(mb == nl - 1),
                     "s_top": float(ms == 0), "s_bot": float(ms == nl - 1), "n_s_pads": len(sp)}
                for tag, p in (("near", ds[0] if ds else None), ("far", ds[-1] if ds else None)):
                    k = _kind(p, nl) if p else "thru"
                    for kk in ("top", "bot", "thru"):
                        f["s_%s_kind_%s" % (tag, kk)] = float(k == kk)
                    f["d_s_" + tag] = math.dist((p[0], p[1]), P) if p else 50.0
                f["s_pin_main_frac"] = sum(1 for p in sp if (p[6] >> ms) & 1) / len(sp) if sp else 1.0
                f["b_pin_main_frac"] = sum(1 for p in bp if (p[6] >> mb) & 1) / len(bp) if bp else 1.0
                f["d_b_near"] = math.dist((db[0][0], db[0][1]), P) if db else 50.0
                f["d_b_far"] = math.dist((db[-1][0], db[-1][1]), P) if db else 50.0
                f["crowd_top"], f["crowd_bot"], f["crowd_in"] = crowd
                f["sin_ang"] = abs(math.sin(a1 - a2))
                f["nl"] = nl
                f["blen"] = L
                rows.append({"bundle": bi, "net": on, "who": who, "p": [round(P[0], 1), round(P[1], 1)], "f": f})
    cnt = defaultdict(int)
    for r in rows:
        cnt[r["net"]] += 1
    for r in rows:
        r["f"]["n_cross_same"] = cnt[r["net"]]
    return rows
