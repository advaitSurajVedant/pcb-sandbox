import sys, json
sys.path.insert(0, "router"); sys.path.insert(0, ".")
import e491_launch as L
for a in ("P", "C2"):
    print(a, json.dumps(L.board_stats(f"runs/builder/e491/{a}/routed.kicad_pcb")))
