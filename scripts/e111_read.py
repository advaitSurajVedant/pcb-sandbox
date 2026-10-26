import json, re, collections
for b in ("PSLab", "karabas-nano", "P8000"):
    f = f"runs/builder/e101_e111_{b}.log"
    txt = open(f).read()
    m = re.findall(r'"shift_vias": (\{[^}]*\})', txt)
    rej = 0; kept_worse = 0; cnt = collections.Counter()
    for line in txt.splitlines():
        if '"worse"' in line and '"kept"' in line:
            try: d = json.loads(line[line.index("{"):])
            except Exception: continue
            cnt["moves"] += 1
            cnt["kept" if d.get("kept") else "rej"] += 1
            if d.get("worse"): cnt["worse"] += 1
            for k in (d.get("worse") or {}):
                cnt[k] += 1
    print(b, m[-1] if m else None, dict(cnt))
