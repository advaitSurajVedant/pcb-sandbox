"""E404 class table. usage: e404_cls.py <short>; reads runs/builder/e404/<short>/<v>/list/fr.log (3 s run).
Class order: via end > multi-part sub-pad > zone net (net has a zone, both ends could be joined by fill) > pad-to-pad."""
import json, re, sys
from pathlib import Path
import pcbnew

short = sys.argv[1]
root = Path("runs/builder/e404") / short


def parse(log):
    t = log.read_text()
    m = re.search(r"could not be routed.*?(?=\n20\d\d-|\Z)", t, re.S)
    out, net = [], None
    for ln in (m.group(0).splitlines() if m else []):
        a = re.match(r"\s+Net '(.*)' \(", ln)
        if a:
            net = a.group(1)
        a = re.match(r"\s+- (\S+)\s+->\s+(\S+)", ln)
        if a:
            out.append((net, a.group(1), a.group(2)))
    return out


res = {}
for v in ("des", "raw", "snap"):
    items = parse(root / v / "long" / "fr.log")
    b = pcbnew.LoadBoard(str(root / ("des" if v == "des" else "raw") / "board.kicad_pcb"))
    zn = {z.GetNetname() for z in b.Zones()}
    cnt = {"wire end at a via": 0, "multi-part sub-pad": 0, "zone-fill net": 0, "pad-to-pad": 0, "other": 0}
    ex = {}
    for net, a, c in items:
        if "via" in (a, c):
            k = "wire end at a via"
        elif "@" in a or "@" in c:
            k = "multi-part sub-pad"
        elif net in zn:
            k = "zone-fill net"
        else:
            k = "pad-to-pad"
        cnt[k] += 1
        ex.setdefault(k, []).append(f"{net}:{a}>{c}")
    res[v] = {"n": len(items), "classes": cnt, "ex": {k: x[:4] for k, x in ex.items()}}
print(json.dumps({k: {"n": r["n"], "c": r["classes"]} for k, r in res.items()}))
(root / "cls.json").write_text(json.dumps(res))
