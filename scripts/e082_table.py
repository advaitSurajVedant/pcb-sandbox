import json

d = json.load(open("runs/builder/e082/static.json"))
for b, v in d.items():
    m = v["minima"]
    print(b[-24:], "minvia", m["min_via_diameter"], "minDrill", m["min_through_hole_diameter"], "minAnn",
          m["min_via_annular_width"], "clr_um", v["dsn_clr_um"], "edge", m["min_copper_edge_clearance"],
          "inset_um", round(v["boundary_inset_um"], 1), "pads", v["pads"]["pads_with_local_clearance"], "ko",
          v["pads"]["keepouts"])
    for o, n, a in v["vias"]:
        print("    ", o, "->", n, "ann", a)
