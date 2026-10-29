"""E212: one board -> per-wire rows of its finder bundles. usage: e212_one.py <name>  (writes runs/builder/e212/rows/<name>.json)"""
import importlib.util, json, math, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
n = sys.argv[1]
inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
des = Path("runs/fixtures/%s/raw.kicad_pcb" % n)
bi = A.parse_board(inp)
seg_in = A.ratsnest(bi, max_pads=5000)
found = A.find_bundles(bi, inp, seg_in)
d = A.parse_board(des)
by = A._segs_by_net(d)
dv = {}
for v in d["vias"]:
    dv.setdefault(d["nets"][v[4]], []).append(v)
nlay = max([bin(v[5]).count("1") for v in d["vias"]] + [2])
nlay = max([nlay] + [t[5] + 1 for t in d["tracks"]])
padl = {}
for p in d["pads"]:
    padl.setdefault((round(p[0], 1), round(p[1], 1)), []).append(p)

def mask_at(pt):
    best = None
    for ox in (-0.1, 0, 0.1):
        for oy in (-0.1, 0, 0.1):
            for p in padl.get((round(round(pt[0], 1) + ox, 1), round(round(pt[1], 1) + oy, 1)), ()):
                if abs(p[0] - pt[0]) + abs(p[1] - pt[1]) < 0.06:
                    best = p
    return best

def cen(p):
    return (sum(x for x, y in p) / len(p), sum(y for x, y in p) / len(p))

def length(segs):
    return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs)

rows = []
for bk, bd in enumerate(found[:500]):
    nets = bd["nets"]
    if len(nets) != bd["wires"] or len(nets) < 3:
        continue
    pp = min(bd["pitch_a"], bd["pitch_b"])
    ca, cb = cen(bd["ends_a"]), cen(bd["ends_b"])
    dist = math.dist(ca, cb)
    def rows2(e):
        return len({round(x, 1) for x, y in e}) > 1 and len({round(y, 1) for x, y in e}) > 1
    tworow = rows2(bd["ends_a"]) or rows2(bd["ends_b"])
    # dominant layer of the bundle on the designer board
    lay = {}
    for nm in nets:
        for s in by.get(nm, []):
            lay[s[5]] = lay.get(s[5], 0) + math.hypot(s[2] - s[0], s[3] - s[1])
    dom = max(lay, key=lay.get) if lay else None
    allv = [v for nm in nets for v in dv.get(nm, [])]
    # obstacles between the ends: pads within 2 mm of the straight line, not on the bundle's nets
    nm_set = set(nets)
    nobs = 0
    L2 = max(dist * dist, 1e-9)
    for p in d["pads"]:
        t = ((p[0] - ca[0]) * (cb[0] - ca[0]) + (p[1] - ca[1]) * (cb[1] - ca[1])) / L2
        if 0.05 < t < 0.95:
            px, py = ca[0] + t * (cb[0] - ca[0]), ca[1] + t * (cb[1] - ca[1])
            if math.hypot(p[0] - px, p[1] - py) < 2.0 and d["nets"][p[7]] not in nm_set:
                nobs += 1
    # bundle-level via spread (whole bundle = every wire has a via within a short stretch)
    wires_with_v = sum(1 for nm in nets if dv.get(nm))
    for i, nm in enumerate(nets):
        segs = by.get(nm, [])
        L = length(segs)
        nb = [nets[j] for j in (i - 1, i + 1) if 0 <= j < len(nets)]
        sbs = max([A._side_by_side(segs, by.get(o), pitch=pp) for o in nb] or [0])
        share = min(1.0, sbs / L) if L > 0 else None
        vs = dv.get(nm, [])
        grouped = A._via_groups(vs + [v for o in nb for v in dv.get(o, [])], 2.0) > 0 if vs else False
        # grouped here: some via of this wire has a neighbour's via within 2 mm
        grp = any(math.hypot(v[0] - w[0], v[1] - w[1]) <= 2.0 for v in vs for o in nb for w in dv.get(o, []))
        pa, pb = mask_at(bd["ends_a"][i]), mask_at(bd["ends_b"][i])
        def other(p):
            return bool(p is not None and dom is not None and not (p[6] >> dom) & 1)
        pin_other = other(pa) or other(pb)
        if not vs:
            why = "none"
        elif pin_other:
            why = "pin"
        elif len(allv) >= 2 and wires_with_v >= 0.7 * len(nets):
            why = "bundle"
        else:
            why = "single"
        rows.append({"board": n, "bundle": bk, "wire": nm, "idx": i, "nwires": len(nets), "order": bd["order"],
                     "pitch_a": bd["pitch_a"], "pitch_b": bd["pitch_b"], "two_row": bool(tworow),
                     "rows_apart": round(max(abs(a[1] - b[1]) + abs(a[0] - b[0]) for a in bd["ends_a"] for b in bd["ends_a"]), 2),
                     "pins_other_layer": int(pin_other), "dist": round(dist, 2), "obstacles": nobs, "layers": nlay,
                     "len": round(L, 2), "share": None if share is None else round(share, 3),
                     "changes_layer": int(bool(vs)), "via_in_row": int(bool(vs) and grp), "why": why})
out = Path("runs/builder/e212/rows"); out.mkdir(parents=True, exist_ok=True)
(out / (n + ".json")).write_text(json.dumps(rows))
print(n, len(found), len(rows))
