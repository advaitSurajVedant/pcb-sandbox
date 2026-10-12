"""pcb-2cs8: connection count (sum of pads-1 over nets, as tools/board_summary.py states it) of the 6 boards' inputs
-> runs/builder/grid-x/connections.json."""
import json
import re
import subprocess

E = "runs/eval/fr-keepout@v22-e7-c1/dev-v2/"
P = "runs/eval/placement-v4-place-v2-e7-r1/place-v2/"
B = {
    "pcbench__mearm-base-pcb_ServoPCB": E + "pcbench__mearm-base-pcb_ServoPCB/s0/input.kicad_pcb",
    "pcbench__NRC2016_usb_sio": E + "pcbench__NRC2016_usb_sio/s0/input.kicad_pcb",
    "pcbench__ThinkerShield_ThinkerShield": E + "pcbench__ThinkerShield_ThinkerShield/s0/input.kicad_pcb",
    "rgb-strip-controller__autosave-rgb-strip": P + "rgb-strip-controller__autosave-rgb-strip/placed.kicad_pcb",
    "LiPoSensor_lipo_sensor": P + "LiPoSensor_lipo_sensor/placed.kicad_pcb",
    "LED_port-status_LED_port-status": "runs/builder/led-open/run-r1/in.kicad_pcb",
}
out = {}
for k, f in B.items():
    t = subprocess.run(["python3", "tools/board_summary.py", f], capture_output=True, text=True).stdout
    m = re.search(r"to route: (\d+) connections", t)
    out[k] = int(m.group(1)) if m else None
json.dump(out, open("runs/builder/grid-x/connections.json", "w"))
print(json.dumps(out))
