import json
src = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
for w in [w for w in src if w["bundle"] == 0]:
    print(w["nets"][0], [(round(p[0], 1), round(p[1], 1)) for p in w["dpts"][:5]])
