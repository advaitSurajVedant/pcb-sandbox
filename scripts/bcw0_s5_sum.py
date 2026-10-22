import glob
import json
rows = []
for f in sorted(glob.glob("runs/builder/pcb-bcw0/step5/pcbench__*.json")):
    d = json.load(open(f))
    nets = [(n["net"], n["n_open"], n["power_test"] if n["power"] else "not power", n.get("kept_layer"),
             [(t["layer"], t["after"]["opens"], t["after"]["errors"]) for t in n["tries"]]) for n in d["nets"]]
    would = d["final"]["opens"] == 0 and d["final"]["errors"] <= d["base"]["errors"]
    rows.append({"board": d["board"][9:30], "band": d["band"], "zones0": d["starter_zones"], "opens": [d["base"]["opens"], d["final"]["opens"]],
                 "err": [d["base"]["errors"], d["final"]["errors"]], "would_be_clean_if_zones_ok": would, "nets": nets})
for r in rows:
    print(json.dumps(r)[:330])
json.dump(rows, open("runs/builder/pcb-bcw0/step5_sum.json", "w"), indent=1)
