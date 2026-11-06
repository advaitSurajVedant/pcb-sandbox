"""E392: list pad-to-pad trunk chains: pads at both ends (ref, pad, layer, rotation, thru), segment layers. usage: e392_chains.py <dsn> <input.kicad_pcb> <out.json>"""
import re, sys, json, math, collections
import pcbnew
dsn, inp, outf = sys.argv[1:4]
text = open(dsn).read(); wiring = text[text.index("(wiring"):]
WIRE = re.compile(r'\(wire\s*\(path\s+(\S+)\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\)\s*\(net ("[^"]*"|[^\s)]+)\)')
W = [m for m in WIRE.finditer(wiring)]
b = pcbnew.LoadBoard(inp)
pads = collections.defaultdict(list)
for p in b.GetPads():
    pads[p.GetNetname()].append(p)
def at(n, x, y):
    X, Y = x / 1000, -y / 1000
    for p in pads.get(n, []):
        c = p.GetPosition(); s = p.GetSize()
        d = math.hypot(c.x / 1e6 - X, c.y / 1e6 - Y)
        if d <= max(min(s.x, s.y) / 2e6, 0.005):
            return p, d
    return None, None
par = list(range(len(W)))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
first = {}; deg = collections.Counter()
for i, m in enumerate(W):
    n = m.group(7).strip('"')
    for k in (3, 5):
        key = (n, round(float(m.group(k))), round(float(m.group(k + 1))))
        deg[key] += 1
        if key in first: par[f(i)] = f(first[key])
        else: first[key] = i
ch = collections.defaultdict(list)
for key, v in deg.items():
    if v == 1: ch[f(first[key])].append(key)
rows = []
for c, ks in ch.items():
    ends = []
    for (n, x, y) in ks:
        p, d = at(n, x, y)
        if p is None: ends.append(None); continue
        sz = p.GetSize()
        ends.append({"pad": p.GetParentFootprint().GetReference() + "." + p.GetPadName(), "off_um": round(d * 1000), "rot": p.GetOrientationDegrees(),
                     "side": "B" if p.GetParentFootprint().IsFlipped() else "F", "thru": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH,
                     "layers": ("F" if p.IsOnLayer(pcbnew.F_Cu) else "") + ("B" if p.IsOnLayer(pcbnew.B_Cu) else ""),
                     "size": [round(sz.x / 1e6, 2), round(sz.y / 1e6, 2)], "shape": p.GetShape()})
    segl = sorted({W[i].group(1) for i in range(len(W)) if f(i) == c})
    rows.append({"net": ks[0][0], "n_seg": sum(1 for i in range(len(W)) if f(i) == c), "seg_layers": segl, "ends": ends})
print("free ends", sum(1 for k, v in deg.items() if v == 1), "on pad", sum(1 for k, v in deg.items() if v == 1 and at(*k)[0]), "wires", len(W))
for k, v in list(deg.items())[:6]:
    n, x, y = k
    print(k, v, [(p.GetParentFootprint().GetReference(), p.GetPadName(), round(math.hypot(p.GetPosition().x / 1e6 - x / 1000, p.GetPosition().y / 1e6 + y / 1000), 3)) for p in pads.get(n, [])][:3])
print("ends per chain / pad ends:", collections.Counter((len(r["ends"]), sum(1 for e in r["ends"] if e)) for r in rows))
pp = [r for r in rows if len(r["ends"]) == 2 and all(r["ends"])]
json.dump(pp, open(outf, "w"), indent=0)
print(len(rows), len(pp))
for r in pp[:4]:
    print(json.dumps(r)[:330])
print(collections.Counter((e["side"], e["thru"], e["rot"], e["layers"]) for r in pp for e in r["ends"]).most_common(8))
