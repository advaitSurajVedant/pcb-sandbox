import glob, json, os, re
b = "runs/e143/e161/pcbench__kitspace_120-channel-test-board/e161-plan"
for l in open(b + "/stages/trace.jsonl"):
    print(l.strip())
for f in sorted(glob.glob(b + "/fr-work/freerouting*.log") + glob.glob(b + "/*/freerouting*.log")):
    print("==", f)
    L = [x.rstrip()[:170] for x in open(f, errors="ignore") if re.search(r"pass|unrouted|complet|stop|finish|timeout|time limit", x, re.I)]
    print("\n".join(L[:3] + ["..."] + L[-5:]))
print(os.listdir(b))
