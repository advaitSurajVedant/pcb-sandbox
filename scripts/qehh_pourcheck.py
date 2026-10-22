import json, sys
sys.path.insert(0, ".")
from eval import integrity, metrics
d = "runs/builder/pcb-s3wl/part2/pcbench__mppt-2420-hc_mppt-2420-hc"
c = integrity.compare(d + "/input.kicad_pcb", d + "/routed.kicad_pcb")
print("added_zones", json.dumps(c.get("added_zones"), default=str)[:600])
t = metrics.tiers(d + "/input.kicad_pcb", d + "/routed.kicad_pcb")
det = t.get("detail", {})
print("tiers", json.dumps({k: v for k, v in t.items() if k != "detail"}, default=str)[:500])
for k in ("added_zones", "zone_refill", "unconnected_legal"):
    print(k, json.dumps(det.get(k), default=str)[:400])
