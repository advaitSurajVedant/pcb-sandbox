import sys
sys.path.insert(0, ".")
from eval import metrics
d = "runs/builder/e292/dry/LiPoSensor_lipo_sensor/0/"
t = metrics.tiers(d + "placed.kicad_pcb", d + "routed.kicad_pcb")
print(t["flags"], [k for k in t["detail"]], t["detail"].get("error"), t["T1_shorts"], t["T2_legal_completion"], t["T3_all"])
