import json, re, sys, glob, os
b = sys.argv[1]
base = "/home/advait/pcb-sandbox/runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/" + b + "/s0/"
lines = open(base + "candidate.log").read().splitlines()
for l in lines:
    if l.startswith("{"):
        d = json.loads(l)
        for k, v in d.items():
            s = json.dumps(v)
            print(k, s[:400])
for f in sorted(glob.glob(base + "fr-work/freerouting*.log")):
    t = open(f, errors="replace").read().splitlines()
    print("==", os.path.basename(f), len(t))
    pat = re.compile(r"unrouted|incomplete|pass #|completed|finished|stopp|timeout|time limit", re.I)
    sel = [x[:170] for x in t if pat.search(x)]
    for x in sel[:6] + ["..."] + sel[-8:]:
        print(x)
