"""E330: are blocking nets detours? Offline, reads autopsy json + routed/designer boards."""
import json, re, math, sys, os
from collections import defaultdict

ROOT = "/home/advait/pcb-sandbox"
AUT = ROOT + "/runs/autopsy/fr-keepout@v57-e14-c1/dev-v2-rs2/"
BOARDS = ["pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pcbench__karabas-nano_karabas-nano-revB"]
CORR = 3.0  # mm: corridor half-width around the open's straight line
LAY = {"Front": "F.Cu", "Back": "B.Cu", "F.Cu": "F.Cu", "B.Cu": "B.Cu"}


def parse(path):
    t = open(path).read()
    names = {}
    for m in re.finditer(r'\(net\s+(\d+)\s+(?:"([^"]*)"|([^\s()]+))\s*\)', t):
        names[m.group(1)] = m.group(2) if m.group(2) is not None else m.group(3)
    segs = defaultdict(list)
    for m in re.finditer(r'\(segment\s+\(start ([\d.\-]+) ([\d.\-]+)\)\s*\(end ([\d.\-]+) ([\d.\-]+)\)(.*?)\(net (\d+)\)', t, re.S):
        lm = re.search(r'\(layer "?([^")\s]+)"?\)', m.group(5))
        if not lm:
            continue
        x1, y1, x2, y2 = map(float, m.group(1, 2, 3, 4))
        segs[names.get(m.group(6), m.group(6))].append((x1, y1, x2, y2, LAY.get(lm.group(1), lm.group(1))))
    return segs


def plen(s):
    return sum(math.hypot(a[2] - a[0], a[3] - a[1]) for a in s)


def dseg(px, py, a, b):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - u * dx, py - ay - u * dy)


def corridor(segs, a, b):
    """length per layer of segs whose midpoint lies within CORR of line a-b"""
    out = defaultdict(float)
    for x1, y1, x2, y2, l in segs:
        if dseg((x1 + x2) / 2, (y1 + y2) / 2, a, b) <= CORR:
            out[l] += math.hypot(x2 - x1, y2 - y1)
    return out


def main():
    res = {}
    for b in BOARDS:
        d = json.load(open(AUT + b + ".json"))
        ours = parse(ROOT + "/" + d["routed"])
        des = parse(d["designer"])
        rows = []
        for o in d["list"]:
            if o["class"] != "wires":
                continue
            A, B = tuple(o["a"]), tuple(o["b"])
            dbl = corridor(des.get(o["net"], []), A, B)
            for bn in o["blockers"]:
                ol, dl = plen(ours.get(bn, [])), plen(des.get(bn, []))
                ratio = ol / dl if dl > 0 else None
                oc = corridor(ours.get(bn, []), A, B)
                olay = max(oc, key=oc.get) if oc else None
                dlay = max(dbl, key=dbl.get) if dbl else None
                rows.append({"open": o["net"], "blocker": bn, "ours_mm": round(ol, 1), "designer_mm": round(dl, 1),
                             "ratio": None if ratio is None else round(ratio, 2), "our_blocker_layer": olay,
                             "designer_blocked_layer": dlay, "designer_other_layer": bool(olay and dlay and olay != dlay),
                             "gnd_or_power": bn in ("GND",) or dl == 0})
        # unique blocking nets
        uniq = {}
        for r in rows:
            uniq.setdefault(r["blocker"], r)
        u = [r for r in uniq.values() if r["ratio"] is not None]
        n = len(u)
        res[b] = {"opens": sum(1 for o in d["list"] if o["class"] == "wires"), "pairs": len(rows), "blocking_nets": len(uniq),
                  "with_ratio": n,
                  "share_ge_1.3": round(sum(r["ratio"] >= 1.3 for r in u) / n, 2) if n else None,
                  "share_le_1.1": round(sum(r["ratio"] <= 1.1 for r in u) / n, 2) if n else None,
                  "pairs_designer_other_layer": sum(r["designer_other_layer"] for r in rows),
                  "pairs_ratio_ge_1.3": sum(1 for r in rows if r["ratio"] and r["ratio"] >= 1.3),
                  "pairs_ratio_le_1.1": sum(1 for r in rows if r["ratio"] and r["ratio"] <= 1.1)}
        res[b]["_rows"] = rows
    os.makedirs(ROOT + "/runs/builder/e330", exist_ok=True)
    json.dump(res, open(ROOT + "/runs/builder/e330/blockers.json", "w"), indent=1)
    print(json.dumps({k: {a: v for a, v in x.items() if a != "_rows"} for k, x in res.items()}, indent=1))


main()
