import json
from pathlib import Path
E = Path("/home/advait/pcb-sandbox/runs/builder/e487")
ds = {}
for a in ("A", "A2", "C"):
    t = (E/a/"log.json").read_text(); i = t.find('{"router"'); d = json.JSONDecoder().raw_decode(t[i:])[0]
    ds[a] = {k: v for k, v in d.items() if not isinstance(v, (dict, list))}
    print(a, json.dumps(ds[a])[:400])
print("A==A2 scalars:", ds["A"] == ds["A2"], "diff C vs A:", {k: (ds["A"].get(k), ds["C"].get(k)) for k in set(ds["A"]) | set(ds["C"]) if ds["A"].get(k) != ds["C"].get(k)})
