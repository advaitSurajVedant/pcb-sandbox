import json,sys
R="runs/eval/placement-v4-place-v1-p1/place-v1/"
for b in ("kitspace_aquarius","a123-battery-integration_BCM"):
    d=json.load(open(R+b+"/p0_drc.json"))
    for k in ("violations",):
        for v in d.get(k,[]):
            if v["type"]=="copper_edge_clearance":
                print(b, v["description"], [ (i["description"],i["pos"]) for i in v["items"]])
    pro=json.load(open(R+b+"/placed.kicad_pro"))
    print(" rules", pro.get("board",{}).get("design_settings",{}).get("rules",{}).get("min_copper_edge_clearance"))
