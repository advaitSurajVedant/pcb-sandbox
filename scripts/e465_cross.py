"""E465 s3: per ribbon, other nets' designer tracks that cross it (2D), split by designer layer vs ribbon layer."""
import sys, re, json, math, importlib.util, collections
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
r = ap.bundles_only(R + "input.kicad_pcb", "runs/builder/e465/lay.kicad_pcb", DES)
bl = {}
for b in r["list"]:
    k = (b["a"], b["b"])
    if k in SETS and k not in bl:
        bl[k] = b
txt = open(DES).read()
nm = dict((int(a), b) for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt))
des = []
for m in re.finditer(r'\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\) \(width [\d.]+\) \(layer ([\w.]+)\) \(net (\d+)\)', txt):
    x1, y1, x2, y2, ly, n = m.groups()
    des.append(((float(x1), float(y1)), (float(x2), float(y2)), ly, nm.get(int(n), "?")))
store = json.load(open("data/trunks-e465/c82febb9497cd46e.json"))["segments"]


def pd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def cr(a, b, c, d):
    def o(p, q, r_):
        return (q[0] - p[0]) * (r_[1] - p[1]) - (q[1] - p[1]) * (r_[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def near(a, b, c, d):
    return cr(a, b, c, d) or min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b)) < 0.45


out = []
for k in SETS:
    b = bl[k]
    nets = set(b["nets"])
    segs = [s for s in store if s["net"] in nets]
    lay = collections.Counter(s["layer"] for s in segs).most_common(1)[0][0]
    mm = sum(math.dist(s["a"], s["b"]) for s in segs if s["layer"] == lay) / max(1, len(nets))
    hop, stuck = set(), set()
    for (p, q, ly, n) in des:
        if n in nets or n in ("", "?"):
            continue
        for s in segs:
            if near(tuple(s["a"]), tuple(s["b"]), p, q):
                (stuck if ly == s["layer"] else hop).add(n)
    hop -= stuck
    out.append(dict(ribbon="%s-%s" % k, nets=len(nets), layer=lay, mm_per_wire=round(mm, 1), crossers=len(hop | stuck), hopped=len(hop), stuck=len(stuck), stuck_nets=sorted(stuck)[:8]))
json.dump(out, open("runs/builder/e465/cross.json", "w"), indent=1)
for o in out:
    print({k: v for k, v in o.items() if k != "stuck_nets"})
