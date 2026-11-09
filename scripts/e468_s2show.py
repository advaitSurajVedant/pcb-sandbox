import json
o = json.load(open("runs/builder/e468/s2_nopin.json"))
for c in o["clusters"]: print(c["k"], c["span"], c["need_1row"], c["nets"], c["at"])
for c, a in o["A"].items():
    print(c, a["des_via_edge_dist"][:8])
    print(" D", a["per_net_des"])
    print(" O", a["per_net_ours"])
