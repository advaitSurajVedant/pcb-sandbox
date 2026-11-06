"""E400 step 2 (1): layer sets of misread via and XP ends vs layers of wires meeting them. -> runs/builder/e400/layers.json"""
import json, math, re, collections
from pathlib import Path
R = Path("/home/advait/pcb-sandbox"); W = R / "runs/builder/e391s2/ident/work"
links = json.load(open(R / "runs/builder/e400/links.json"))
WK = {"Nunchuk_w1": "Nunchuk/w1", "Aleste_w2": "Aleste/w2", "PSLab_w0": "PSLab/w0", "PSLab_w1": "PSLab/w1", "PSLab_w2": "PSLab/w2"}
out, tab = [], collections.Counter()
q = lambda s: s.strip('"')
for w, rows in links.items():
    t = (W / WK[w] / "c.dsn").read_text()
    ps = {}
    for m in re.finditer(r'\(padstack ("[^"]+"|\S+)\n(.*?)\(attach', t, re.S):
        ps[q(m.group(1))] = set(q(x) for x in re.findall(r'\(shape \((?:circle|rect|path|polygon) ("[^"]+"|\S+)', m.group(2)))
    img = {}
    for m in re.finditer(r'\(image "?clip:(XP\d+)"?\n(.*?)\n    \)', t, re.S):
        pm = re.search(r'\(pin ("[^"]+"|\S+)', m.group(2))
        img[m.group(1)] = q(pm.group(1)) if pm else None
    comp = {}
    for m in re.finditer(r'\(component "?clip:(XP\d+)"?\n(.*?)\n    \)', t, re.S):
        for pm in re.finditer(r'\(place (XP\d+)', m.group(2)):
            comp[pm.group(1)] = m.group(1)
    xp = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'\(place (XP\d+) ([-\d.]+) ([-\d.]+)', t)}
    wires = []
    for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]+"|[^)]+?)\)\s*\(type (\w+)\)', t):
        wires.append((q(m.group(1)), [float(a) for a in m.group(3).split()], q(m.group(4)), m.group(5)))
    vias = [(q(m.group(1)), float(m.group(2)), float(m.group(3)), q(m.group(4))) for m in re.finditer(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ("[^"]+"|[^)]+?)\)', t)]

    def meeting(net, x, y):
        r = []
        for lay, v, n, ty in wires:
            if n != net:
                continue
            for p in ((v[0], v[1]), (v[-2], v[-1])):
                if math.hypot(p[0] - x, p[1] - y) < 2:
                    r.append((lay, ty))
        return r
    for r in rows:
        if r["cls"] == "edge_pin":
            ref = r["end"].rpartition("-")[0]
            x, y = xp[ref]
            pl = ps.get(img.get(comp.get(ref, ref)), set())
        elif r["cls"] == "via":
            cand = [v for v in vias if v[3] == r["net"]]
            if not cand:
                continue
            v = min(cand, key=lambda v: math.hypot(v[1] - r["pos"][0] * 1000, v[2] + r["pos"][1] * 1000))
            x, y = v[1], v[2]
            pl = ps.get(v[0], set())
        else:
            continue
        mt = meeting(r["net"], x, y)
        wl = set(l for l, _ in mt)
        ty = set(t2 for _, t2 in mt)
        miss = sorted(wl - pl)
        tab[(r["cls"], "missing" if miss else "ok")] += 1
        tab[(r["cls"], "types:" + "/".join(sorted(ty)))] += 1
        out.append({"win": w, "run": r["run"], "end": r["end"], "cls": r["cls"], "pad_layers": sorted(pl), "wire_layers": sorted(wl), "missing": miss, "types": sorted(ty), "n_wires": len(mt)})
json.dump(out, open(R / "runs/builder/e400/layers.json", "w"), indent=1)
for k, v in sorted(tab.items()):
    print(k, v)
