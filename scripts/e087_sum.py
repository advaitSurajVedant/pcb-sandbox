import json
from pathlib import Path
out = {}
for b in ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]:
    r = json.load(open(f"runs/builder/e087/{b}.json"))
    out[b] = r
    print(b, "nets", r["bus_nets"], "segs", r["segments"], "rej", r["rejected_segments"], r["core"])
    print("  seg_first", r["seg_first"]); print("  seg_any  ", r["seg_any"]); print("  net_any  ", r["net_any"])
    print("  ribbons", r["ribbons"], "placed", r["placed"], "bus in ribbon/placed", r["bus_nets_in_ribbon"], r["bus_nets_in_placed_ribbon"], "overcap sides", r["over_cap_sides"], "/", r["crossed_sides"], "vias", r["designer_vias"], r["designer_vias_bigger_than_core"])
json.dump(out, open("runs/builder/e087/s1.json", "w"), indent=1)
