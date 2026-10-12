"""pcb-6nsn: one line per near-clean board and run: router.log stage counters (stored files)."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
BOARDS = ["DasBlinkinput_Das_Blinkinput", "NavigationThing_NavigationThing", "ThinkerShield_ThinkerShield",
          "bee-light-measurement-matrix_bee-light-measurement-matrix", "clock_cb2",
          "fan_controller_fan_controller", "shutter_Shutter_V4"]
for b in BOARDS:
    for r in ("r1", "r2"):
        d = R / ("runs/eval/placement-v4-place-v2-e7-%s/place-v2/%s" % (r, b))
        j = json.loads((d / "router.log").read_text().strip().split("\n")[0])
        fb = j.get("fallback", {})
        print(b[:14], r, "fr", j.get("fr_final"), "leg", j.get("legalize", {}).get("deleted"),
              "starv", j.get("starved", {}).get("deleted"), "rr", j.get("reroute", {}).get("after"),
              "fb", fb.get("tried"), fb.get("added"), fb.get("after"), "min", j.get("minima", {}).get("min_track_width"),
              j.get("minima", {}).get("min_clearance"), "out", j.get("output"))
