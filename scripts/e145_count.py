"""E145 dry count. usage: e145_count.py <plan.json> <routed.kicad_pcb> [more routed...]
Per board file: planned nets that end with copper on one layer and no via ("held"), planned nets with a via, and total vias."""
import json, sys, collections, re
from pathlib import Path


def count(plan, pcb):
    t = Path(pcb).read_text()
    names = {int(m.group(1)): m.group(2) for m in re.finditer(r"\(net (\d+) \"([^\"]*)\"\)", t)}
    layers = collections.defaultdict(set)
    vias = collections.Counter()
    for blk in re.split(r"\n\t\(", t):
        m = re.search(r'\(net (\d+)\)', blk)
        if not m or not (blk.startswith("segment") or blk.startswith("via")):
            continue
        n = names.get(int(m.group(1)))
        if blk.startswith("via"):
            vias[n] += 1
        else:
            lm = re.search(r'\(layer "([^"]+)"\)', blk)
            layers[n].add(lm.group(1))
    held = sum(1 for n in plan if layers.get(n) and len(layers[n]) == 1 and not vias[n])
    withvia = sum(1 for n in plan if vias[n])
    return {"planned": len(plan), "held_one_layer_no_via": held, "planned_with_via": withvia,
            "total_vias": sum(vias.values())}


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text())
    for f in sys.argv[2:]:
        print(f.split("/")[-3] if "/" in f else f, json.dumps(count(plan, f)))
