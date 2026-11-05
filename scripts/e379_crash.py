import json
import sys

for line in open(sys.argv[1]):
    d = json.loads(line)
    if "Aleste" not in d["board"]:
        continue
    ci = d.pop("candidate_info")
    print(dict(d))
    for k, v in ci.items():
        if k in ("minima", "board_rules"):
            continue
        print(k, json.dumps(v)[:260])
