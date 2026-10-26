"""E145 use test: layer plan from the learned one-layer model. usage: e145_plan.py <input.kicad_pcb> <pred.json> <out.json>
Nets the model calls one-layer (pred one_layer true) get the plain pick: the outer layer every pad of the net reaches;
if both are reachable, the one with more SMD pads (tie: F.Cu). A net that no single outer layer reaches is left free.
Out: {net: "F.Cu"|"B.Cu"}. Prints one JSON line."""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B


def plan_from_pred(inp, pred):
    rows, seg, bi = B.find_bundles(inp)
    cu = bi["layers"]
    fi, bk = cu.index("F.Cu"), cu.index("B.Cu")
    nets = bi["nets"]
    idx = {n: i for i, n in enumerate(nets)}
    reach = collections.defaultdict(lambda: 3)
    cnt = collections.defaultdict(lambda: [0, 0])
    for p in bi["pads"]:
        if not p[7]:
            continue
        m = p[6]
        f, b = bool(m >> fi & 1), bool(m >> bk & 1)
        reach[p[7]] &= (1 if f else 0) | (2 if b else 0)
        if f and not b:
            cnt[p[7]][0] += 1
        if b and not f:
            cnt[p[7]][1] += 1
    plan = {}
    for n, v in pred.items():
        if not v.get("one_layer") or n not in idx:
            continue
        i = idx[n]
        r = reach[i]
        if r == 3:
            plan[n] = "B.Cu" if cnt[i][1] > cnt[i][0] else "F.Cu"
        elif r == 1:
            plan[n] = "F.Cu"
        elif r == 2:
            plan[n] = "B.Cu"
    return plan


if __name__ == "__main__":
    pred = json.loads(Path(sys.argv[2]).read_text())
    plan = plan_from_pred(sys.argv[1], pred)
    Path(sys.argv[3]).write_text(json.dumps(plan))
    print(json.dumps({"pred_one_layer": sum(1 for v in pred.values() if v.get("one_layer")), "planned": len(plan),
                      "F": sum(v == "F.Cu" for v in plan.values()), "B": sum(v == "B.Cu" for v in plan.values())}))
