"""E400 step 1: for each misread link of E399's 15 runs, where its ends sit vs the designer's wire ends.
Run: /usr/bin/python3 scripts/e400_measure.py   -> runs/builder/e400/links.json + prints class table."""
import json, math, re, statistics
from pathlib import Path
import pcbnew

ROOT = Path("/home/advait/pcb-sandbox")
W = ROOT / "runs/builder/e391s2/ident/work"
R = ROOT / "runs/builder/e399/s2runs"
OUT = ROOT / "runs/builder/e400"
OUT.mkdir(parents=True, exist_ok=True)
WINS = {"Nunchuk_w1": "Nunchuk/w1", "Aleste_w2": "Aleste/w2", "PSLab_w0": "PSLab/w0", "PSLab_w1": "PSLab/w1", "PSLab_w2": "PSLab/w2"}
mm = pcbnew.ToMM


def parse(t):
    m = re.search(r"could not be routed.*?(?=\n20\d\d-)", t, re.S)
    out, net = [], None
    for ln in (m.group(0).splitlines() if m else []):
        a = re.match(r"\s+Net '(.*)' \(", ln)
        if a: net = a.group(1)
        a = re.match(r"\s+- (\S+)\s+->\s+(\S+)", ln)
        if a: out.append((net, a.group(1), a.group(2)))
    return out


def d(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])


def nearest(p, pts):
    return min(((d(p, q), q) for q in pts), default=(None, None))


data = {}
for w, key in WINS.items():
    wd = W / key
    dsn = (wd / "c.dsn").read_text()
    # DSN is in um with y negated -> mm
    wires, vias, xp = {}, {}, {}
    for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]+"|[^)]+)\)', dsn):
        v = [float(a) / 1000 for a in m.group(3).split()]
        n = m.group(4).strip('"')
        for i in (0, len(v) - 2):
            wires.setdefault(n, []).append((v[i], -v[i + 1]))
    for m in re.finditer(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ("[^"]+"|[^)]+)\)', dsn):
        vias.setdefault(m.group(4).strip('"'), []).append((float(m.group(2)) / 1000, -float(m.group(3)) / 1000))
    for m in re.finditer(r'\(place (XP\d+) ([-\d.]+) ([-\d.]+)', dsn):
        xp[m.group(1)] = (float(m.group(2)) / 1000, -float(m.group(3)) / 1000)
    b = pcbnew.LoadBoard(str(wd / "ident.kicad_pcb"))
    pads = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            pads[f.GetReference() + "-" + p.GetNumber()] = (mm(p.GetPosition().x), mm(p.GetPosition().y), min(mm(p.GetSizeX()), mm(p.GetSizeY())) / 2)
    dw, dv = {}, {}
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.Type() == pcbnew.PCB_VIA_T:
            dv.setdefault(n, []).append((mm(t.GetPosition().x), mm(t.GetPosition().y)))
        else:
            for q in (t.GetStart(), t.GetEnd()):
                dw.setdefault(n, []).append((mm(q.x), mm(q.y)))
    # xp net from dsn network section
    xnet = {}
    for nm in re.finditer(r'\n    \(net ("[^"]+"|\S+)\n\s+\(pins ([^)]*)\)', dsn):
        for pin in nm.group(2).split():
            r = pin.rpartition("-")[0]
            if re.fullmatch(r"XP\d+", r): xnet[r] = nm.group(1).strip('"')
    rows = []
    for k in (1, 2, 3):
        f = R / f"{w}_r{k}.fr.log"
        if not f.exists(): continue
        for net, a, c in parse(f.read_text()):
            for end, other in ((a, c), (c, a)):
                if end == "conductionarea": continue
                rec = {"win": w, "run": k, "net": net, "end": end, "other": other}
                if end.startswith("XP"):
                    if end[:-2] not in xp and end.rpartition("-")[0] not in xp: continue
                    ref = end.rpartition("-")[0]
                    p = xp[ref]
                    rec["cls"] = "edge_pin"
                    rec["pos"] = p
                    rec["d_dsn_wire_end"], _ = nearest(p, wires.get(net, []))
                    dd, q = nearest(p, dw.get(net, []))
                    rec["d_designer_wire_end"] = dd
                    # designer wire ends that lie ON the clip crossing do not exist (the wire runs through); nearest end of any kind
                    rec["n_dsn_wire_ends_at_pin"] = sum(1 for q in wires.get(net, []) if d(p, q) < 0.002)
                elif end == "via":
                    cand = vias.get(net, [])
                    # suspect via: the one farthest from any DSN wire end (a via sitting off its wire)
                    sc = [(nearest(v, wires.get(net, []))[0] or 0, v) for v in cand]
                    sus = max(sc, default=(None, None))
                    rec["cls"] = "via"
                    rec["pos"] = sus[1]
                    rec["n_vias_on_net"] = len(cand)
                    rec["d_dsn_wire_end"] = sus[0]
                    # nearest designer via, designer wire end
                    if sus[1]:
                        rec["d_designer_via"], _ = nearest(sus[1], dv.get(net, []))
                        rec["d_designer_wire_end"], _ = nearest(sus[1], dw.get(net, []))
                elif end in pads:
                    x, y, rad = pads[end]
                    rec["cls"] = "pad"
                    rec["pos"] = (x, y)
                    dd, _ = nearest((x, y), wires.get(net, []))
                    rec["d_dsn_wire_end"] = dd
                    rec["pad_radius"] = rad
                    rec["d_designer_wire_end"], _ = nearest((x, y), dw.get(net, []))
                else:
                    continue
                rows.append(rec)
    data[w] = rows
json.dump(data, open(OUT / "links.json", "w"), indent=1, default=str)
for w, rows in data.items():
    print(w, len(rows))
