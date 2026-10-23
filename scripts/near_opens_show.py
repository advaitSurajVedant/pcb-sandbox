import json, glob
D = "/home/advait/pcb-sandbox/runs/builder/fr-keepout-near/"
r = json.load(open(D + "opens.json"))
for k, v in r.items():
    print(k[:14], k[-2:])
    for x in v["unconnected"]:
        print("   ", " | ".join(x)[:230])
for f in sorted(glob.glob(D + "log_*")):
    print("==", f.split("/")[-1])
    for l in open(f).read().split("\n")[:8]:
        print("  ", l[:220])
