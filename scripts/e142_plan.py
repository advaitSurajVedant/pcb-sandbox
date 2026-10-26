"""E142 step 1: the bundle and layer plan for a board. usage: e142_plan.py <input.kicad_pcb> [out.json]
For each net-level bundle (scripts/e144_bundles.find_bundles): the in-order set goes on one layer together, its crossers
on the other. A net is only planned on a layer every one of its pads reaches (SMD on that side, or through-hole);
a net already planned by a bigger bundle keeps that layer. Prints one JSON summary; the plan {net: layer} goes to out.json.
plan_nets(inp) is the function the router side calls."""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B

A = B.A


def plan_nets(inp):
    rows, seg, bi = B.find_bundles(inp)
    cu = bi["layers"]
    fi, bi_ = cu.index("F.Cu"), cu.index("B.Cu")
    reach = collections.defaultdict(lambda: 3)   # net index -> bit0: F ok, bit1: B ok
    for p in bi["pads"]:
        if not p[7]:
            continue
        m = p[6]
        ok = (1 if m >> fi & 1 else 0) | (2 if m >> bi_ & 1 else 0)
        reach[p[7]] &= ok
    nets = bi["nets"]
    idx = {n: i for i, n in enumerate(nets)}
    plan, info = {}, []
    for r in rows:
        inset = [idx[n] for n in r["nets"]]
        cross = [i for i in r["all_items"] if i not in set(r["items"])]
        # layer for the in-order set: the one most of its nets reach (F first)
        f = sum(1 for i in inset if reach[i] & 1)
        b = sum(1 for i in inset if reach[i] & 2)
        lay = "F.Cu" if f >= b else "B.Cu"
        bit = 1 if lay == "F.Cu" else 2
        other, obit = ("B.Cu", 2) if lay == "F.Cu" else ("F.Cu", 1)
        got = 0
        for i in inset:
            if nets[i] not in plan and reach[i] & bit:
                plan[nets[i]] = lay; got += 1
        gotc = 0
        for i in cross:
            if i < len(nets) and nets[i] not in plan and reach[i] & obit:
                plan[nets[i]] = other; gotc += 1
        info.append({"a": r["a"], "b": r["b"], "n": r["n"], "inorder": len(inset), "layer": lay, "planned": got,
                     "crossers": len(cross), "crossers_planned": gotc})
    return plan, info


if __name__ == "__main__":
    plan, info = plan_nets(sys.argv[1])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(plan, indent=0))
    print(json.dumps({"bundles": len(info), "nets_planned": len(plan), "F": sum(v == "F.Cu" for v in plan.values()),
                      "B": sum(v == "B.Cu" for v in plan.values()), "top": info[:6]}))
