import json
from collections import Counter
v = [x for x in json.load(open("/home/advait/pcb-sandbox/runs/e607/bobc_v75.json"))["violations"] if x["severity"] == "error"]
print(v[0])
print(Counter(x["description"] for x in v))
print(Counter(i["description"].split(" on ")[0][:40] for x in v for i in x["items"]).most_common(5))
