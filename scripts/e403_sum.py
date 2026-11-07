import re
FULL = {"srambo": "pcbench__srambo_1_srambo_1", "tiny": "pcbench__tiny-8088_Computer", "control": "pcbench__kitspace_Control_20Board"}
for b, full in FULL.items():
    out = []
    for p in ("runs/builder/e403/base/" + full + ".txt", "runs/builder/e403/run/" + b + "/bundles.txt"):
        mm = v = r = 0
        for l in open(p):
            m = re.search(r"ours ([\d.]+) mm, (\d+) vias \((\d+) in rows", l)
            if m:
                mm += float(m[1]); v += int(m[2]); r += int(m[3])
        out.append((round(mm), v, r))
    print(b, "v63(mm,vias,inrows):", out[0], "plan:", out[1])
