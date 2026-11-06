import json
d = json.load(open("/home/advait/pcb-sandbox/runs/builder/e399/classes.json"))
for k, v in d.items():
    print(k, v["win"])
    for l in v["links"]:
        print(" ", l["class"][:12], l["net"][:14], l["a"], l["b"], "z", l["zone_on_net"], l["pad_in_zone"], "v", l["via_dist"], "w", l["wire_end_dist"], "nv/nw", l["vias_in_win"], l["wires_in_win"], l["pad_in_win"])
