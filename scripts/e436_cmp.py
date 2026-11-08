import glob, os, re, json
R = "/home/advait/pcb-sandbox/runs/"
pat = re.compile(r"completed in ([\d.]+) seconds, final score: [\d.]+ \((\d+) unrouted and (\d+) violations\), using ([\d.]+) total CPU")
def fr1(d):
    f = d + "/fr-work/freerouting.log"
    if not os.path.exists(f):
        return None
    m = None
    for l in open(f, errors="replace"):
        x = pat.search(l)
        if x and "Optimization" not in l:
            m = x
    return (m and "wall %s unr %s viol %s cpu/wall %.2f" % (m[1], m[2], m[3], float(m[4]) / max(float(m[1]), 1))) or "none"
def trial_dirs():
    for p in ["builder/e429/r1", "builder/e429/r2", "builder/e429/r3", "builder/e413/s3", "builder/e433/f1", "builder/e433/f2", "builder/e433/f3"]:
        for w in sorted(glob.glob(R + p + "/work/*")):
            yield p, w
out = []
for p, w in trial_dirs():
    b = os.path.basename(w)
    v = [fr1(g) for g in sorted(glob.glob(R + "eval/fr-keepout@v63-e14-c*/dev-v2-rs2/pcbench__%s/s0" % b))]
    print(p, b[:22], "| trial:", fr1(w), "| v63:", v)
