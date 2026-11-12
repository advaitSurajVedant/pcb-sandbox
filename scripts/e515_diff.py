"""E515: per-connection diff of Aleste alone runs A0 (plain) v S1 (bus seed). No job; re-runs the autopsy on the two routed boards."""
import importlib.util, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
sys.modules["autopsy"] = A
spec.loader.exec_module(A)  # type: ignore[union-attr]
sys.path.insert(0, str(ROOT / "router"))
import e511_launch as L  # noqa: E402

KK = L.KK
base = ROOT / "runs/builder/e511alone"


def segdist(o, s):
    """min distance between open's straight line o=(ax,ay,bx,by) and segment s, sampled."""
    best = 1e9
    n = 40
    for i in range(n + 1):
        px = o[0] + (o[2] - o[0]) * i / n
        py = o[1] + (o[3] - o[1]) * i / n
        best = min(best, A._pt_seg(px, py, s))
    return best


res = {}
for arm in ("A0", "S1"):
    d = base / arm
    r = A.autopsy(d / "routed.kicad_pcb", d / "input.kicad_pcb", kicad=True)
    bb = A.parse_board(d / "routed.kicad_pcb")
    nets = bb["nets"]
    kk = [(t[0], t[1], t[2], t[3]) for t in bb["tracks"] if nets[t[6]] in KK]
    items = []
    for o in r["list"]:
        line = o["a"] + o["b"]
        near = min((segdist(line, s) for s in kk), default=1e9)
        items.append(dict(o, key=f'{o["net"]}|{o["a"]}|{o["b"]}', kk_blocker=any(b in KK for b in o["blockers"]), kk_dist=round(near, 2)))
    res[arm] = dict(opens=r["opens"], classes=r["classes"], vias=r["vias"], stats=L.board_stats(d / "routed.kicad_pcb"), items=items)
    print(arm, r["opens"], r["classes"], res[arm]["stats"])

ka = {i["key"]: i for i in res["A0"]["items"]}
ks = {i["key"]: i for i in res["S1"]["items"]}
new = [ks[k] for k in ks if k not in ka]
gone = [ka[k] for k in ka if k not in ks]
both = [k for k in ks if k in ka]
na = {}
ns = {}
for i in res["A0"]["items"]:
    na[i["net"]] = na.get(i["net"], 0) + 1
for i in res["S1"]["items"]:
    ns[i["net"]] = ns.get(i["net"], 0) + 1
out = dict(NEW=new, GONE=gone, both=len(both), A0=res["A0"]["stats"], S1=res["S1"]["stats"],
           A0_classes=res["A0"]["classes"], S1_classes=res["S1"]["classes"],
           new_kk_blocker=sum(1 for i in new if i["kk_blocker"]), new_kk_within1mm=sum(1 for i in new if i["kk_dist"] <= 1.0),
           gone_via=sum(1 for i in gone if i["class"] == "via"), net_counts=dict(A0=na, S1=ns))
(ROOT / "runs/builder/e515").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "runs/builder/e515/diff.json", "w"), indent=1)
print("NEW", len(new), "GONE", len(gone), "both", len(both), "newKKblocker", out["new_kk_blocker"], "new<=1mm", out["new_kk_within1mm"], "goneVia", out["gone_via"])
for tag, lst in (("NEW", new), ("GONE", gone)):
    for i in lst:
        print(tag, i["net"][:26], i["class"], i["length"], i["blockers"][:3], "KK" if i["kk_blocker"] else "-", i["kk_dist"])
