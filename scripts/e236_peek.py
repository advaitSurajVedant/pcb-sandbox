import json
p = json.load(open("runs/builder/e235/plan/plan.json"))
for b in p["bundles"]:
    pl = b["plan"]
    if pl and pl["via_rows"]:
        print(b["wires"], len(pl["stretches"]), str(pl["via_rows"])[:300], [(s["layer"], len(s["cells"])) for s in pl["stretches"]]); break
