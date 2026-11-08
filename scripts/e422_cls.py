"""E422: net classes (clearance, track width) and which class GND/the stuck nets are in, for poncho. usage: python3 scripts/e422_cls.py <board.kicad_pro> [net ...]"""
import json, sys
d = json.load(open(sys.argv[1]))
ns = d.get("net_settings", {})
for c in ns.get("classes", []):
    print("class", c.get("name"), "clearance", c.get("clearance"), "track", c.get("track_width"), "via", c.get("via_diameter"))
pats = ns.get("netclass_patterns", [])
print("patterns", [(p.get("netclass"), p.get("pattern")) for p in pats][:12])
asg = ns.get("netclass_assignments") or {}
print("assign", {k: v for k, v in asg.items() if k in sys.argv[2:]})
