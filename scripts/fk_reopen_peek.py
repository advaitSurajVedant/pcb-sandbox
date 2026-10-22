import glob, hashlib, json, re, sys
for d in ["fr-keepout@v37-e10-r1", "fr-keepout@v37-e10-r2", "fr-keepout@v37-e10-r3", "fr-keepout@v38-e11-r1"]:
    g = glob.glob(f"runs/eval/{d}/dev-v2-rs2/pcbench__Horticulture*/s0")
    if not g:
        print(d, "missing"); continue
    p = g[0]
    ses = glob.glob(p + "/fr-work/board.ses")
    h = hashlib.md5(open(ses[0], "rb").read()).hexdigest() if ses else None
    print(d, h, sorted(x.split("/")[-1] for x in glob.glob(p + "/*"))[:12])
    log = open(p + "/candidate.log", errors="replace").read()
    for m in re.finditer(r'"(reroute|fallback|stub|stitch)": (\{.{0,400})', log):
        print("  ", m.group(1), m.group(2)[:300])
        break
