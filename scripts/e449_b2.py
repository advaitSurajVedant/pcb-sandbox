import json, re, collections
R = "/home/advait/pcb-sandbox/runs/builder/e449/"
log = open("/home/advait/pcb-sandbox/runs/builder/e439/c1/work/bf-kitspace_120-channel-test-board/fr-work/freerouting-stage1.log").read()
nets = set(re.findall(r"Net '([^']+)' \(1 unrouted", log))
print("stage1 unrouted nets", len(nets))
for k in ("bf", "plain"):
    d = json.load(open(R + k + "-kitspace_120-channel-test-board.json"))
    ops = d["list"]
    print(k, len(ops), dict(collections.Counter(o["class"] for o in ops)), "in stage1-unrouted nets:", sum(o["net"] in nets for o in ops))
    print([(o["net"], o["class"], o.get("blockers")) for o in ops[:3]])
