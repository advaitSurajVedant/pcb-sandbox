"""E385 s5: per net, islands of pads/tracks/vias under strict joints (end meets end/centre within tol, end inside pad)
vs loose joints (any touch, KiCad-like), vs KiCad opens. Classes of nets Freerouting would call unrouted but KiCad not.
usage: e385_islands.py <short>  -> runs/builder/e385/s5_<short>_islands.json"""
import sys, json, collections
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
sys.path.insert(0, "/home/advait/pcb-sandbox")
import pcbnew
import section_route3 as M

short = sys.argv[1]
TOL = 1000  # 1 um in nm: DSN resolution
routed = M.SUITE / M.BOARDS[short] / "s0" / "routed.kicad_pcb"
b = pcbnew.LoadBoard(str(routed))
kop = collections.Counter(n for n, *_ in M.F.opens(M.F.drc(routed)))
zone_nets = {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}
bynet = collections.defaultdict(lambda: {"pads": [], "trk": [], "via": []})
for p in b.GetPads():
    if p.GetNetname():
        bynet[p.GetNetname()]["pads"].append(p)
for t in b.GetTracks():
    if not t.GetNetname():
        continue
    k = "via" if t.GetClass() == "PCB_VIA" else "trk"
    bynet[t.GetNetname()][k].append(t)


def close(a, c):
    return abs(a.x - c.x) <= TOL and abs(a.y - c.y) <= TOL


def islands(items, strict):
    pads, trk, via = items["pads"], items["trk"], items["via"]
    nodes = [("p", x) for x in pads] + [("t", x) for x in trk] + [("v", x) for x in via]
    par = list(range(len(nodes)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def u(i, j):
        par[f(i)] = f(j)

    def hit(item, pt, layer):
        return item.HitTest(pt, 0) if layer is None or item.IsOnLayer(layer) else False

    for i, (ki, a) in enumerate(nodes):
        for j in range(i + 1, len(nodes)):
            kj, c = nodes[j]
            if ki == "p" and kj == "p":
                continue
            if ki == "t" and kj == "t":
                if a.GetLayer() != c.GetLayer():
                    continue
                ea, ec = [a.GetStart(), a.GetEnd()], [c.GetStart(), c.GetEnd()]
                if any(close(x, y) for x in ea for y in ec):
                    u(i, j)
                elif not strict and (any(c.HitTest(x, 0) for x in ea) or any(a.HitTest(y, 0) for y in ec)):
                    u(i, j)
                continue
            if "t" in (ki, kj):
                t, o = (a, c) if ki == "t" else (c, a)
                ok = kj if ki == "t" else ki
                if not o.IsOnLayer(t.GetLayer()):
                    continue
                for e in (t.GetStart(), t.GetEnd()):
                    if ok == "v":
                        if close(e, o.GetPosition()) or (not strict and o.HitTest(e, 0)):
                            u(i, j)
                    else:  # pad: end must be inside the pad
                        if o.HitTest(e, 0):
                            u(i, j)
                continue
            if "v" in (ki, kj) and "p" in (ki, kj):
                v, p = (a, c) if ki == "v" else (c, a)
                if p.HitTest(v.GetPosition(), 0):
                    u(i, j)
                continue
            if ki == "v" and kj == "v":
                if close(a.GetPosition(), c.GetPosition()):
                    u(i, j)
    return len({f(i) for i in range(len(nodes))}), len(nodes)


rows = []
for n, items in bynet.items():
    if len(items["pads"]) < 2:
        continue
    st, _ = islands(items, True)
    lo, _ = islands(items, False)
    rows.append({"net": n, "strict": st, "loose": lo, "kicad_open": kop.get(n, 0), "zone": n in zone_nets,
                 "pads": len(items["pads"]), "trk": len(items["trk"])})
cls = collections.Counter()
for r in rows:
    spur = r["strict"] - 1 - r["kicad_open"]
    r["spur"] = spur
    if spur <= 0:
        continue
    if r["zone"]:
        cls["zone"] += spur
    elif r["strict"] > r["loose"]:
        cls["strict_joint_(T/mid-contact)"] += spur
    else:
        cls["other"] += spur
json.dump(rows, open("/home/advait/pcb-sandbox/runs/builder/e385/s5_%s_islands.json" % short, "w"))
print(json.dumps({"board": short, "nets": len(rows), "kicad_opens": sum(kop.values()), "strict_total": sum(r["strict"] - 1 for r in rows),
                  "loose_total": sum(r["loose"] - 1 for r in rows), "spurious_by_class": dict(cls)}))
