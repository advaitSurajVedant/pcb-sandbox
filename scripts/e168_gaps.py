"""E168: for each track-to-track clearance error on arm A: gap in Freerouting's raw session vs gap on imported board.
Writes runs/builder/e168/table.json."""
import json, math, re, statistics, sys
from pathlib import Path
OUT = Path("runs/builder/e168")


def segdist(a, b):
    (p, q), (r, s) = a, b

    def pd(pt, u, v):
        dx, dy = v[0]-u[0], v[1]-u[1]
        L = dx*dx + dy*dy
        t = 0 if L == 0 else max(0, min(1, ((pt[0]-u[0])*dx + (pt[1]-u[1])*dy)/L))
        return math.hypot(pt[0]-u[0]-t*dx, pt[1]-u[1]-t*dy)

    def cross(u, v, w):
        return (v[0]-u[0])*(w[1]-u[1]) - (v[1]-u[1])*(w[0]-u[0])
    if cross(p, q, r)*cross(p, q, s) < 0 and cross(r, s, p)*cross(r, s, q) < 0:
        return 0.0
    return min(pd(p, r, s), pd(q, r, s), pd(r, p, q), pd(s, p, q))


def parse_ses(path):
    t = Path(path).read_text()
    unit = int(re.search(r"\(resolution\s+um\s+(\d+)\)", t).group(1)) * 1000.0
    nets = {}
    for part in re.split(r"(?=\(net\s)", t[t.find("(network_out"):]):
        h = re.match(r"\(net\s+(\"[^\"]*\"|[^\s()]+)", part)
        if not h:
            continue
        name = h.group(1).strip('"')
        for m in re.finditer(r"\(path\s+(\"[^\"]*\"|\S+)\s+([\d.]+)((?:\s+-?[\d.]+)+)\s*\)", part):
            nums = [float(x) for x in m.group(3).split()]
            pts = [(nums[i]/unit, -nums[i+1]/unit) for i in range(0, len(nums)-1, 2)]
            nets.setdefault(name, []).append((m.group(1).strip('"'), float(m.group(2))/unit, pts))
    return nets


def parse_pcb(path):
    t = Path(path).read_text()
    netname = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    segs = {}
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)\s+'
                         r'\(layer "([^"]+)"\)\s+\(net (\d+)\)\s+\(uuid "([^"]+)"\)', t):
        x1, y1, x2, y2, w, ly, n, u = m.groups()
        segs[u] = (((float(x1), float(y1)), (float(x2), float(y2))), float(w), ly, netname.get(int(n), "?"))
    return segs


def find_session(ses, net, layer, seg):
    for ly, w, pts in ses.get(net, []):
        if ly != layer:
            continue
        for i in range(len(pts)-1):
            a, b = pts[i], pts[i+1]
            for x, y in ((a, b), (b, a)):
                if all(abs(x[k]-seg[0][k]) < 2e-3 and abs(y[k]-seg[1][k]) < 2e-3 for k in (0, 1)):
                    return (x, y), w
    return None


def analyse(board):
    d = OUT/f"{board}-A"
    ses = parse_ses(d/"work/raw.ses")
    segs = parse_pcb(d/"routed.kicad_pcb")
    cl = json.loads((d/"drc_clear.json").read_text())
    rows = []
    for v in cl:
        its = v["items"]
        if [i["description"].split()[0] for i in its] != ["Track", "Track"]:
            continue
        a, b = (segs.get(i["uuid"]) for i in its)
        if not a or not b:
            rows.append({"missing": True}); continue
        ia = segdist(a[0], b[0]) - (a[1]+b[1])/2
        sa, sb = find_session(ses, a[3], a[2], a[0]), find_session(ses, b[3], b[2], b[0])
        if not sa or not sb:
            rows.append({"nomatch": True, "imp": round(ia, 4), "nets": [a[3], b[3]]}); continue
        sg = segdist(sa[0], sb[0]) - (sa[1]+sb[1])/2
        rows.append({"imp": round(ia, 4), "ses": round(sg, 4), "nets": [a[3], b[3]],
                     "w_imp": [a[1], b[1]], "w_ses": [round(sa[1], 4), round(sb[1], 4)]})
    ok = [r for r in rows if "ses" in r]
    same = [r for r in ok if abs(r["ses"]-r["imp"]) <= 0.01]
    return {"track_track_errors": len(rows), "matched": len(ok), "unmatched": len(rows)-len(ok),
            "share_session_eq_imported": round(len(same)/len(ok), 3) if ok else None,
            "median_session_gap": round(statistics.median(r["ses"] for r in ok), 4) if ok else None,
            "median_imported_gap": round(statistics.median(r["imp"] for r in ok), 4) if ok else None,
            "session_gap_ge_0.2032": sum(r["ses"] >= 0.2032-0.005 for r in ok),
            "session_gap_lt_0.2": sum(r["ses"] < 0.2 for r in ok),
            "rows": rows[:12]}


tab = {}
for b in ("ExG", "P8000"):
    tab[b] = {"gaps": analyse(b)}
    for arm in "ABC":
        tab[b][arm] = json.loads((OUT/f"{b}-{arm}/res.json").read_text())
(OUT/"table.json").write_text(json.dumps(tab, indent=1))
for b in tab:
    g = tab[b]["gaps"]
    print(b, {k: v for k, v in g.items() if k != "rows"})
    for arm in "ABC":
        r = tab[b][arm]
        print(" ", arm, r["errors"], r["shorts"], r["opens"], r["kinds"], r["fr_s"])
