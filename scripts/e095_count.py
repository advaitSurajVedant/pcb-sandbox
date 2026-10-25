import json, sys
d = json.load(open(sys.argv[1]))
pw = {"GND", "VCC", "/Periphery/+12V", "/Periphery/-12V", "/AVCC", "/AGND"}
ops = next(v for v in d.values() if isinstance(v, list) and v and isinstance(v[0], dict))
nm = [(x.get("net") or x.get("net_name") or "").strip('"') for x in ops]
p = sum(1 for n in nm if n in pw)
print("opens", len(nm), "power", p, "signal", len(nm) - p)
print({k: v for k, v in d.items() if not isinstance(v, (list, dict))})
print({k: (v if not isinstance(v, (list, dict)) or len(str(v)) < 200 else "...") for k, v in d.items() if k in ("shorts", "short", "drc", "violations", "crossings")})
