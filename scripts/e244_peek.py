import json, sys
p = json.load(open(sys.argv[1]))
b = p["bundles"]
print(list(p.keys()), len(b))
w = b[0]
print({k: (v if k not in ("plan", "dpts") else "...") for k, v in w.items()})
print(w["dpts"][:6] if w.get("dpts") else None)
