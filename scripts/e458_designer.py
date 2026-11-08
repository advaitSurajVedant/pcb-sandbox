import json, re, math, glob, collections


def sdist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def ccw(a, b, c): return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def segd(s, t):
    a, b, c, d = s[:2], s[2:], t[:2], t[2:]
    if ccw(c, d, a) * ccw(c, d, b) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(sdist(a, c, d), sdist(b, c, d), sdist(c, a, b), sdist(d, a, b))


def parse(p):
    t = open(p).read()
    nets = {int(i): n.strip('"') for i, n in re.findall(r'^\s*\(net (\d+) (.*?)\)?\s*$', t, re.M) if n.count('(') == n.count(')')}
    nets = {i: (n[:-1] if n.endswith(')') and n.count('(') < n.count(')') else n) for i, n in nets.items()}
    segs = collections.defaultdict(list)
    vias = collections.defaultdict(list)
    for m in re.finditer(r'\(segment \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\) \(width ([\d.]+)\) \(layer "?([^")\s]+)"?\)[^\n]*?\(net (\d+)\)', t):
        segs[nets[int(m.group(7))]].append((m.group(6), float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))))
    for m in re.finditer(r'\(via \(at ([-\d.]+) ([-\d.]+)\)[^\n]*?\(net (\d+)\)', t):
        vias[nets[int(m.group(3))]].append((float(m.group(1)), float(m.group(2))))
    return segs, vias


cfg = {
    "karabas": ("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb", "runs/builder/e458/karabas_in.kicad_pcb", "table_karabas.json", ["J5->U6", "U6->U7"]),
    "aleste": (glob.glob("runs/fixtures/*leste*/raw.kicad_pcb")[0], "runs/builder/e458/aleste_in.kicad_pcb", "table_aleste.json", ["D65->D79"]),
}
out = []
for b, (des, pin, tab, names) in cfg.items():
    ds, dv = parse(des)
    ps, _ = parse(pin)
    rows = json.load(open("runs/builder/e458/" + tab))["rows"]
    for r in rows:
        if r["bundle"] not in names:
            continue
        lanes = [l["net"] for l in r["lanes"]]
        lay = collections.Counter()
        for n in lanes:
            for s in ds.get(n, []):
                lay[s[0]] += math.dist(s[1:3], s[3:5])
        planned = [s for n in lanes for s in ps.get(n, [])]
        busl = max(lay, key=lay.get) if lay else None
        res = collections.Counter()
        detail = []
        for n in r["crossers_p1_nets"]:
            same = other = vin = 0
            for t in ds.get(n, []):
                for s in planned:
                    if segd(s[1:5], t[1:5]) < (s[5] + t[5]) / 2 + 0.2:
                        if t[0] == busl:
                            same += 1
                        else:
                            other += 1
                        break
            for v in dv.get(n, []):
                if any(sdist(v, s[1:3], s[3:5]) < 1.0 for s in planned):
                    vin += 1
            res["same_layer" if same else ("other_layer" if other else "not_near")] += 1
            if vin:
                res["via_in_span"] += 1
            detail.append((n, same, other, vin))
        out.append(dict(board=b, bundle=r["bundle"], lanes=lanes, designer_layer_mm={k: round(v, 1) for k, v in lay.items()},
                        designer_vias_on_lanes=sum(len(dv.get(n, [])) for n in lanes), p1_crossers=len(r["crossers_p1_nets"]), summary=dict(res), detail=detail))
json.dump(out, open("runs/builder/e458/designer.json", "w"), indent=1)
for o in out:
    print(o["board"], o["bundle"], o["designer_layer_mm"], "vias", o["designer_vias_on_lanes"], "p1", o["p1_crossers"], o["summary"])
