import json
for b in ("PSLab","karabas-nano","P8000"):
    r=json.load(open("runs/builder/e101/e110/%s.json"%b))["by_class"].get("wires",{})
    print(b,r)
