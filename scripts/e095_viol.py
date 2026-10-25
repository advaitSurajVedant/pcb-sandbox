import json
d = json.load(open("runs/builder/e095/merged-drc.json"))
for v in d["violations"]:
    if v["type"] in ("shorting_items", "clearance"):
        print(v["type"], v["description"][:90], [(i["description"][:60]) for i in v["items"]], [(round(i["pos"]["x"],1), round(i["pos"]["y"],1)) for i in v["items"]][:1])
