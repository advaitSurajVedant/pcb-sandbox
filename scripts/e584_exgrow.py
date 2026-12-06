import json, os
V = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
for l in open(V + "/rows.jsonl"):
    r = json.loads(l)
    if "ExG" in r["board"]:
        for k, v in r.items():
            if k != "tiers":
                print(k, str(v)[:300])
d = V + "/OpenHardwareExG_Shield_OpenHardwareExG_Shield"
for root, ds, fs in os.walk(d):
    if root.count("/") - d.count("/") < 3:
        print(root, fs[:15])
