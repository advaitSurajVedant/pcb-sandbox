"""E295 s3 split: per present lane, is the pad joined to the lane copper (near / far half) by same-net copper at the FR final
pcb and stages 02-import, 03-legalize, 08-fr-ripup? Needs runs/builder/e295/pads.json (scripts/e295_pads.py).
Writes runs/builder/e296/split.md."""
import json, math, re, sys
from pathlib import Path
from collections import Counter

R = Path("runs/builder/e295/full/srambo/all")
F = R / "fr-work"
lanes = json.load(open(F / "lanes.json"))
pads = json.load(open("runs/builder/e295/pads.json"))
dsn = (F / "board.dsn").read_text()
present = sorted({int(x) for x in re.findall(r"\(net RIBD_(\d+)\)\(type fix\)", dsn)})
unc = set()
for it in json.load(open("runs/builder/e296/drc08.json"))["unconnected_items"]:
    for i in it["items"]:
        m = re.search(r"\[([^\]]+)\]", i["description"])
        if m:
            unc.add(m.group(1))

SEG = re.compile(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width [\d.]+\)\s+\(layer "([^"]+)"\)\s+\(net (\d+)\)')
VIA = re.compile(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)[^()]*(?:\([^()]*\)[^()]*)*?\(net (\d+)\)')
NETN = re.compile(r'\(net (\d+) "([^"]*)"\)')


def load(p):
    t = p.read_text()
    names = dict(NETN.findall(t))
    by = {}
    for m in SEG.finditer(t):
        a, b, c, d, l, n = m.groups()
        by.setdefault(names.get(n), []).append(("s", (float(a), float(b)), (float(c), float(d)), l))
    for m in VIA.finditer(t):
        a, b, n = m.groups()
        by.setdefault(names.get(n), []).append(("v", (float(a), float(b)), None, None))
    return by


def _sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _segd(a, b, c, d):
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(_sd(a, c, d), _sd(b, c, d), _sd(c, a, b), _sd(d, a, b))


def build(items, tol=0.02, snap=0.4):
    segs = [(a, b, l) for k, a, b, l in items if k == "s"]
    vias = [a for k, a, b, l in items if k == "v"]
    n = len(segs)
    par = list(range(n))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i in range(n):
        for j in range(i + 1, n):
            if segs[i][2] == segs[j][2] and _segd(segs[i][0], segs[i][1], segs[j][0], segs[j][1]) < tol:
                par[f(i)] = f(j)
    for v in vias:
        on = [i for i in range(n) if _sd(v, segs[i][0], segs[i][1]) < snap]
        for i in on[1:]:
            par[f(i)] = f(on[0])

    def comp(pt, tight=False):
        s = 0.02 if tight else snap
        return {f(i) for i in range(n) if _sd(pt, segs[i][0], segs[i][1]) < s}
    return comp


def pt_at(pts, d):
    left = d
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L >= left:
            f = left / L if L else 0
            return (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)
        left -= L
    return tuple(pts[-1])


stages = ["02-import", "03-legalize", "08-fr-ripup"]
S = {s: load(R / "stages" / (s + ".kicad_pcb")) for s in stages}
FIN = load(F / "p2-out-2.kicad_pcb")
rows = []
cnt = {True: Counter(), False: Counter()}
for k in present:
    ln = lanes[k]
    pts = ln["pts"]
    L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    M = pt_at(pts, L / 2)
    pn, pf = pads[str(k)]["near"][:2], pads[str(k)]["far"][:2]
    op = ln["net"] in unc
    res = []
    for name, by in [("fr", FIN)] + [(s, S[s]) for s in stages]:
        comp = build(by.get(ln["net"], []))
        mid = comp(M, True)  # lane copper present at its middle?
        res.append((name, bool(comp(pn)), bool(mid), bool(comp(pf)), comp(pn) & mid, comp(pf) & mid, comp(pn) & comp(pf)))
    fr, s2, s3, s8 = res
    # near/far = pad joined to the lane middle component; whole = pad to pad
    def nf(r):
        return int(bool(r[4])), int(bool(r[5])), int(bool(r[6])), int(bool(r[2]))
    if nf(s8)[2]:
        cls = "pad-to-pad joined at 08"
    elif not s2[2]:
        cls = "lane copper missing at import"
    elif not nf(s2)[0] and not nf(fr)[0] and not nf(s2)[1]:
        cls = "both halves unjoined at import"
    elif not nf(s2)[1]:
        cls = "far half unjoined at import (FR/rewrite)"
    elif not nf(s2)[0]:
        cls = "near half unjoined at import (FR/rewrite)"
    elif nf(s2)[:2] != nf(s3)[:2]:
        cls = "legalize deleted a half"
    elif nf(s3)[:2] != nf(s8)[:2]:
        cls = "later stage deleted a half"
    else:
        cls = "other"
    cnt[op][cls] += 1
    rows.append("%d %s %s %s open=%s %s" % (k, ln["net"], ln["layer"], " ".join("%s:%d%d%d(m%d)" % ((r[0][:2],) + nf(r)) for r in res), op, cls))
out = ["# E296 split (per stage: near-half/far-half/pad-to-pad joined 1/0; fr=FR final pcb)",
       "open (n=%d): %s" % (sum(cnt[True].values()), dict(cnt[True])),
       "control (n=%d): %s" % (sum(cnt[False].values()), dict(cnt[False])), ""] + rows
Path("runs/builder/e296/split.md").write_text("\n".join(out) + "\n")
print("\n".join(out[:3]))
