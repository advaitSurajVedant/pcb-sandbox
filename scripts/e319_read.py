import json
res = {}
for b in ["PSLab", "120ch"]:
    for a in "COM":
        s = open(f"runs/builder/e319/{a}/{b}/autopsy.json").read()
        j, _ = json.JSONDecoder().raw_decode(s)
        lg = json.load(open(f"runs/builder/e319/{a}/{b}/log.json")) if False else {}
        res[f"{b}_{a}"] = {"opens": j["opens"], **j["classes"], "vias": j["vias"]["ours"], "dead": j["live"]["dead"], "done": j["live"]["done"], "of": j["live"]["connections"]}
        print(b, a, res[f"{b}_{a}"])
json.dump(res, open("runs/builder/e319/read.json", "w"), indent=1)
