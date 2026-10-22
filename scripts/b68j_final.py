"""pcb-b68j: add the one-line reasons to part1.json."""
import json
from pathlib import Path

p = Path("runs/builder/pcb-b68j/part1.json")
rows = json.loads(p.read_text())
why = {
    "hm-mod-rpi-rtc": "net GND: grid A* and fine pass found no legal path (routed_fail 1, fine_tried 1); 0 paths, board unchanged",
    "nunchuk": "nets BOOT0 and NRF_MOSI: no legal path on the grid or fine pass (routed_fail 4, fine_tried 4); 0 paths",
    "ponchoeduciaaiot": "nets GND and Net-(R14-Pad2): no legal path (routed_fail 4, fine_tried 4); 0 paths",
    "wavegen": "net Net-(J4-Pad6): no legal path (routed_fail 1, fine_tried 1); 0 paths",
}
for r in rows:
    for k, v in why.items():
        if k in r["board"]:
            r["why"] = v
    r["opens_before_after"] = [r["before"][1], r["after"][1]]
    r["errors_before_after_finisher_metric"] = [r["before"][2], r["after"][2]]
out = {"verdict": "NO GAIN: finisher closes 0 of 4; part 2 not run, no v38", "informational": True, "rows": rows}
p.write_text(json.dumps(out, indent=1))
print(out["verdict"])
