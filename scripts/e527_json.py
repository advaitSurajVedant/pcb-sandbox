import json, glob
R = glob.glob("runs/eval/fr-keepout@v69-e14-c1/dev-v2-rs2/pcbench__OpenHardwareExG*/s0/candidate.log")[0]
B = glob.glob("runs/builder/e524/s3/work/s2-base-OpenHardwareExG*/log.txt")[0]
def last(p):
    return json.loads([l for l in open(p) if l.startswith("{") and "total_s" in l][-1])
r, b = last(R), last(B)
for k in sorted(set(r) | set(b)):
    if r.get(k) != b.get(k):
        print(k, "| ref:", str(r.get(k))[:160], "| bld:", str(b.get(k))[:160])
