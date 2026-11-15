"""E559: compare DSN pad centre/size (Freerouting frame) with KiCad for Aleste break pads + controls.
usage: e559_pads.py <work dir> <out json>"""
import sys, re, json, math, random
import pcbnew

W, OUT = sys.argv[1], sys.argv[2]
dsn = open(W + "/board.dsn").read()
ses = open(W + "/board.ses").read()

# --- DSN parse (unit um => mm = v/1000) ---
placements = {}  # ref -> (image, x, y, side, rot)
for m in re.finditer(r'\(component\s+("[^"]+"|\S+)\s*((?:\(place[^\n]*\n\s*)+)\)', dsn):
    img = m.group(1).strip('"')
    for p in re.finditer(r'\(place\s+(\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(front|back)\s+(-?[\d.]+)', m.group(2)):
        placements[p.group(1)] = (img, float(p.group(2)) / 1000, float(p.group(3)) / 1000, p.group(4), float(p.group(5)))
images = {}
for m in re.finditer(r'\n    \(image\s+("[^"]+"|\S+)\n(.*?)\n    \)(?=\n)', dsn, re.S):
    pins = {}
    for p in re.finditer(r'\(pin\s+(\S+)\s+(?:\(rotate\s+[-\d.]+\)\s+)?("[^"]+"|\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)', m.group(2)):
        pins[p.group(2).strip('"')] = (p.group(1), float(p.group(3)) / 1000, float(p.group(4)) / 1000)
    # pin line: (pin <padstack> <num> dx dy)
    pins = {}
    for p in re.finditer(r'\(pin\s+(\S+)\s+(\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)', m.group(2)):
        pins[p.group(2)] = (p.group(1), float(p.group(3)) / 1000, float(p.group(4)) / 1000)
    images[m.group(1).strip('"')] = pins
pads_sz = {}
for m in re.finditer(r'\(padstack\s+(\S+)\s*\n((?:\s+\(shape[^\n]*\n)+)', dsn):
    ext = []
    for s in re.finditer(r'\(shape \((circle|rect|path|polygon) (\S+)([^)]*)\)', m.group(2)):
        n = [float(v) / 1000 for v in s.group(3).split()]
        if s.group(1) == "circle":
            ext.append((n[0], n[0]))
        elif s.group(1) == "rect":
            ext.append((n[2] - n[0], n[3] - n[1]))
    pads_sz[m.group(1)] = max(ext) if ext else None


def dsn_pad(ref, num):
    pl = placements.get(ref)
    if not pl:
        return "NOPLACE"
    img, x, y, side, rot = pl
    pin = images.get(img, {}).get(num)
    if not pin:
        return "NOPIN"
    ps, dx, dy = pin
    if side == "back":
        dx = -dx
    a = math.radians(rot)
    rx = dx * math.cos(a) - dy * math.sin(a)
    ry = dx * math.sin(a) + dy * math.cos(a)
    return (x + rx, -(y + ry), ps, side, rot)  # KiCad y = -DSN y


# --- KiCad pads ---
b = pcbnew.LoadBoard(W + "/board.kicad_pcb")
kpads = {}
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            c = pd.GetPosition()
            s = pd.GetSize()
            kpads[(fp.GetReference(), pd.GetNumber())] = dict(
                xy=(c.x / 1e6, c.y / 1e6), size=(s.x / 1e6, s.y / 1e6), net=pd.GetNetname(), fp=fp.GetFPIDAsString(),
                kside="B" if fp.IsFlipped() else "F", krot=fp.GetOrientationDegrees())

# --- SES copper by net: wires (segments) and vias, mm ---
cop = {}
for nm in re.finditer(r'\(net\s+("[^"]+"|\S+)\s*\n(.*?)\n      \)\n', ses, re.S):
    net = nm.group(1).strip('"')
    body = nm.group(2)
    for w in re.finditer(r'\(path\s+(\S+)\s+(\d+)\s+([-\d.\s]+?)\)', body):
        v = [float(t) / 1e4 for t in w.group(3).split()]
        pts = [(v[i], -v[i + 1]) for i in range(0, len(v) - 1, 2)]
        cop.setdefault(net, []).append(("w", float(w.group(2)) / 1e4, pts))
    for vv in re.finditer(r'\(via\s+"[^"]*_(\d+):\d+_um"\s+(-?\d+)\s+(-?\d+)', body):
        cop.setdefault(net, []).append(("v", float(vv.group(1)) / 1000, [(float(vv.group(2)) / 1e4, -float(vv.group(3)) / 1e4)]))


def segd(p, a, c):
    ax, ay = a; cx, cy = c; px, py = p
    dx, dy = cx - ax, cy - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def nearest(net, p):
    best = (1e9, None)
    for kind, wd, pts in cop.get(net, []):
        d = min(segd(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1)) if len(pts) > 1 else math.hypot(p[0] - pts[0][0], p[1] - pts[0][1])
        d -= wd / 2
        if d < best[0]:
            best = (d, (kind, round(wd, 3), pts[0]))
    return best


# --- breaks from DRC ---
drc = json.load(open(W + "/drc_cli.json"))
brk = []
for v in drc["violations"]:
    if v["type"] not in ("clearance", "shorting_items"):
        continue
    pad = None; off = None
    for it in v["items"]:
        d = it["description"]
        m = re.match(r'PTH pad (\S+) \[(.*)\] of (\S+)', d)
        if m:
            pad = (m.group(3), m.group(1), m.group(2))
        else:
            mo = re.match(r'(Track|Via) \[(.*?)\]', d)
            if mo:
                off = (mo.group(1), mo.group(2), (it["pos"]["x"], it["pos"]["y"]))
    if pad and off:
        brk.append((pad, off, v["type"]))
rows = []
seen = set()
for pad, off, typ in brk:
    ref, num, net = pad
    k = kpads.get((ref, num))
    d = dsn_pad(ref, num)
    row = dict(ref=ref, pin=num, net=net, kind="break", drc=typ, offender=off[:2])
    if k:
        row.update(kicad_xy=k["xy"], size_kicad=k["size"], fp=k["fp"], kside=k["kside"], krot=k["krot"])
    if isinstance(d, str):
        row["dsn"] = d
    else:
        row.update(dsn_xy=(round(d[0], 4), round(d[1], 4)), padstack=d[2], side=d[3], rot=d[4], size_dsn=pads_sz.get(d[2]))
        if k:
            row["delta_mm"] = round(math.hypot(d[0] - k["xy"][0], d[1] - k["xy"][1]), 4)
    # offender distance to the pad's DSN centre / KiCad centre, and in its SES position
    dist, info = nearest(off[1], row.get("dsn_xy") or k["xy"]) if k else (None, None)
    row["offender_ses"] = info
    row["offender_gap_to_dsn_centre"] = None if dist is None else round(dist, 3)
    if k and row.get("size_dsn"):
        r = min(row["size_dsn"]) / 2
        row["offender_inside"] = bool(dist is not None and dist < r)
    rows.append(row)
    seen.add((ref, num))
random.seed(1)
cands = [x for x in kpads if x not in seen and kpads[x]["net"] and kpads[x]["fp"]]
for ref, num in random.sample(cands, 20):
    k = kpads[(ref, num)]; d = dsn_pad(ref, num)
    row = dict(ref=ref, pin=num, net=k["net"], kind="control", kicad_xy=k["xy"], size_kicad=k["size"], fp=k["fp"], kside=k["kside"], krot=k["krot"])
    if isinstance(d, str):
        row["dsn"] = d
    else:
        row.update(dsn_xy=(round(d[0], 4), round(d[1], 4)), padstack=d[2], side=d[3], rot=d[4], size_dsn=pads_sz.get(d[2]),
                   delta_mm=round(math.hypot(d[0] - k["xy"][0], d[1] - k["xy"][1]), 4))
    rows.append(row)
json.dump(rows, open(OUT, "w"), indent=1, default=str)


def summ(kind):
    r = [x for x in rows if x["kind"] == kind]
    miss = sum(1 for x in r if "dsn" in x)
    ok = [x for x in r if "delta_mm" in x]
    off = sum(1 for x in ok if x["delta_mm"] > 0.1)
    sz = sum(1 for x in ok if x.get("size_dsn") and x.get("size_kicad") and abs(max(x["size_dsn"]) - max(x["size_kicad"])) > 0.1 and abs(min(x["size_dsn"]) - min(x["size_kicad"])) > 0.1)
    ins = sum(1 for x in r if x.get("offender_inside"))
    return dict(n=len(r), missing=miss, off01=off, wrong_size=sz, offender_inside=ins,
                max_delta=max([x["delta_mm"] for x in ok], default=None))


print("breaks", summ("break"))
print("controls", summ("control"))
for x in rows[:40]:
    if x["kind"] == "break" and (x.get("delta_mm", 9) > 0.1 or "dsn" in x or not x.get("offender_inside")):
        print(x["ref"], x["pin"], x.get("delta_mm"), x.get("dsn"), x["size_dsn"] if "size_dsn" in x else None, x["size_kicad"], x["offender_gap_to_dsn_centre"])
