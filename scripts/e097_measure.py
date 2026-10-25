import re, json, math, collections, sys
R = "runs/builder/e077/e096run/"
D = "runs/builder/e077/run/"
OUT = "runs/builder/e097/"


def parse(path):
    t = open(path).read()
    nets = {int(m.group(1)): m.group(2) for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', t)}
    segs = []
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', t):
        x1, y1, x2, y2, w, l, n = m.groups()
        segs.append((float(x1), float(y1), float(x2), float(y2), float(w), l, nets.get(int(n), "?")))
    return segs


def key(s):
    return tuple(round(v, 3) if isinstance(v, float) else v for v in s)


def L(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def sd(a, b):  # segment distance
    def pd(px, py, s):
        x1, y1, x2, y2 = s[:4]
        dx, dy = x2 - x1, y2 - y1
        d2 = dx * dx + dy * dy
        t = 0 if d2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / d2))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)

    def inter(a, b):
        def o(ax, ay, bx, by, cx, cy):
            return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        d1 = o(*a[:4], *b[:2]); d2 = o(*a[:4], *b[2:4]); d3 = o(*b[:4], *a[:2]); d4 = o(*b[:4], *a[2:4])
        return d1 * d2 < 0 and d3 * d4 < 0
    if inter(a, b):
        return 0
    return min(pd(a[0], a[1], b), pd(a[2], a[3], b), pd(b[0], b[1], a), pd(b[2], b[3], a))


def autnets(path):
    c = collections.Counter()
    for ln in open(path):
        m = re.match(r"\s+(free|via|wires|walled)\s+(\S.*?)\s{2,}[\d.]+ mm", ln)
        if m:
            c[m.group(2)] += 1
    return c


res = {}
for b in ["kitspace_120-channel-test-board", "bobc_matrix_clock"]:
    r = {}
    a3 = R + b + "/arm3/"
    inp = parse(R + b + "/arm0/input.kicad_pcb")
    core = parse(a3 + "core.kicad_pcb")
    inpk = collections.Counter(key(s) for s in inp)
    corenew = []
    for s in core:
        if inpk[key(s)] > 0:
            inpk[key(s)] -= 1
        else:
            corenew.append(s)
    corenets = sorted({s[6] for s in corenew})
    r["core_new_segments"] = len(corenew)
    r["core_nets"] = len(corenets)
    # (1) DSN
    dsn = open(a3 + "fr-work/board.dsn").read()
    wires = [(m[0] or m[1], m[2]) for m in re.findall(r'\(wire \(path[^\n]*?\(net (?:"([^"]+)"|([^")\s]+))\)\s*\(type (\w+)\)', dsn)]
    r["dsn_wire_types"] = dict(collections.Counter(t for _, t in wires))
    r["dsn_wire_nets"] = len({n for n, _ in wires})
    r["dsn_wire_nets_in_core"] = len({n for n, _ in wires} & set(corenets))
    # retained in out
    out3 = parse(a3 + "out.kicad_pcb")
    outk = collections.Counter(key(s) for s in out3)
    kept = sum(1 for s in corenew if outk[key(s)] > 0)
    r["core_segments_kept_in_out"] = kept
    # (2) newly open nets
    o0 = autnets(OUT + "aut_%s_0.json" % b)
    o3 = autnets(OUT + "aut_%s_3.json" % b)
    r["opens_arm0"] = sum(o0.values()); r["opens_arm3"] = sum(o3.values())
    new = {n: o3[n] - o0.get(n, 0) for n in o3 if o3[n] > o0.get(n, 0)}
    r["nets_more_open_in_arm3"] = len(new)
    r["new_open_conns"] = sum(new.values())
    r["new_open_nets_are_core_nets"] = len(set(new) & set(corenets))
    out0 = parse(R + b + "/arm0/out.kicad_pcb")
    clr = 0.15
    cross_nets = 0; cross_mm = 0.0; per = {}
    for n in new:
        mine = [s for s in out0 if s[6] == n]
        mm = 0.0; hit = False
        for s in mine:
            for c in corenew:
                if c[6] == n or c[5] != s[5]:
                    continue
                if sd(s, c) < (s[4] + c[4]) / 2 + clr:
                    mm += min(L(s), L(c)); hit = True
        per[n] = round(mm, 2)
        cross_nets += hit; cross_mm += mm
    r["new_open_nets_crossed_by_core_copper"] = cross_nets
    r["crossing_overlap_mm"] = round(cross_mm, 1)
    # (3) bus nets vs designer
    des = parse(D + b + "/arm1/input.kicad_pcb")
    dl = collections.defaultdict(lambda: collections.defaultdict(float))
    for s in des:
        dl[s[6]][s[5]] += L(s)
    ol = collections.defaultdict(lambda: collections.defaultdict(float))
    for s in corenew:
        ol[s[6]][s[5]] += L(s)
    tot_o = tot_d = same = 0.0; n_d = 0
    for n in corenets:
        o = sum(ol[n].values()); d = sum(dl[n].values())
        tot_o += o
        if d > 0:
            n_d += 1; tot_d += d
            same += sum(min(ol[n][l], dl[n].get(l, 0)) for l in ol[n])
    r["bus_nets_with_designer_copper"] = n_d
    r["our_len_mm"] = round(tot_o, 1); r["designer_len_same_nets_mm"] = round(tot_d, 1)
    r["layer_match_share"] = round(same / max(tot_o, 1e-9), 3)
    res[b] = r
json.dump(res, open(OUT + "summary.json", "w"), indent=1)
print(json.dumps(res, indent=1))
