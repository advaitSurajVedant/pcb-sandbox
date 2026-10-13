import json
import sys

r = json.loads(open(sys.argv[1]).readline())
t = r["tiers"]
print(list(t)[:20])
d = t.get("detail", {})
print({k: v for k, v in d.items() if not isinstance(v, (list, dict))})
print({k: t[k] for k in t if k.startswith("T")})
print(r.get("board"), (r.get("router") or {}).get("routed"), r.get("routed"))
