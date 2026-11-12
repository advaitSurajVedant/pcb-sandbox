import json, math
for a in ("S0", "S1"):
    p = json.load(open(f"runs/builder/e511/plans/{a}/1efb10c525127ea8.json"))
    kk = [s for s in p["segments"] if s["net"][-3:] in ("KK0", "KK1", "KK2")]
    ty = {}
    mm = 0
    for s in kk:
        ty[s.get("type")] = ty.get(s.get("type"), 0) + 1
        mm += math.hypot(s["a"][0] - s["b"][0], s["a"][1] - s["b"][1])
    nv = sum(1 for v in p.get("vias", []) if v["net"][-3:] in ("KK0", "KK1", "KK2"))
    print(a, len(kk), round(mm, 1), ty, nv)
