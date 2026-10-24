import sys; sys.path.insert(0, ".")
import json
from router.plan import layer_split
for b in ("120-channel-test-board", "PSLab", "BalthazarKeyboard3-keycaps"):
    for mode in ("conn", "net"):
        r = layer_split.classify(f"data/boards/pcbench__kitspace_{b}/input.kicad_pcb", 30, mode)
        print(b, mode, json.dumps({k: v for k, v in r.items() if k != "nets"}))
