"""E449 (a): karabas bf opens not open in plain, by cause; blockers in stage-1 (intra) nets?"""
import json, sys, collections
sys.path.insert(0, "/home/advait/pcb-sandbox")
from router.fr_keepout import blockfirst

R = "/home/advait/pcb-sandbox/runs/builder/e449/"
B = "karabas-nano_karabas-nano-revB"
W = "/home/advait/pcb-sandbox/runs/builder/e439/c1/work/"
bf = json.load(open(R + f"bf-{B}.json"))
pl = json.load(open(R + f"plain-{B}.json"))
info = blockfirst.load(W + f"bf-{B}/input.kicad_pcb")
intra = set(info["intra"])


def key(o):
    return (o["net"], tuple(round(v, 1) for v in sorted([tuple(o["a"]), tuple(o["b"])])[0]),
            tuple(round(v, 1) for v in sorted([tuple(o["a"]), tuple(o["b"])])[1]))


pk = {key(o) for o in pl["list"]}
pnets = collections.Counter(o["net"] for o in pl["list"])
extra = [o for o in bf["list"] if key(o) not in pk]
out = {"bf_opens": len(bf["list"]), "plain_opens": len(pl["list"]), "extra_by_pos": len(extra),
       "extra_cause": dict(collections.Counter(o["class"] for o in extra)),
       "extra_net_in_intra": sum(o["net"] in intra for o in extra),
       "extra_power": sum(bool(o.get("power")) for o in extra)}
w = [o for o in extra if o["class"] == "wires"]
tot = inn = 0
allin = anyin = 0
bl_c = collections.Counter()
for o in w:
    bl = o.get("blockers", [])
    tot += len(bl)
    ins = [b for b in bl if b in intra]
    inn += len(ins)
    allin += bool(bl) and len(ins) == len(bl)
    anyin += bool(ins)
    bl_c.update(bl)
out["wires_open"] = len(w)
out["wires_blockers_total"] = tot
out["wires_blockers_intra"] = inn
out["wires_all_blockers_intra"] = allin
out["wires_any_blocker_intra"] = anyin
out["wires_no_blocker"] = sum(not o.get("blockers") for o in w)
out["top_blockers"] = bl_c.most_common(6)
out["via_examples"] = [(o["net"], o["a"], o["b"]) for o in extra if o["class"] == "via"][:3]
out["wires_examples"] = [(o["net"], o["a"], o["b"], o.get("blockers")) for o in w[:3]]
out["free_examples"] = [(o["net"], o["a"], o["b"]) for o in extra if o["class"] == "free"][:3]
out["extra_nets_top"] = collections.Counter(o["net"] for o in extra).most_common(5)
out["intra_nets_n"] = len(intra)
json.dump(out, open(R + "a.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if "examples" not in k and k != "top_blockers"}))
