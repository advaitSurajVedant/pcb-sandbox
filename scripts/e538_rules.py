import sys, json, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.learn.viaspot import stage as S
A = S._autopsy()
W = R / "runs/builder/e537"
b = A.parse_board(str(W / "routed.kicad_pcb"))
print(A.board_rules(str(W / "input.kicad_pcb"), None, routed=b))
d = json.load(open(W / "final.drc.json"))
for v in d["violations"]:
    if v["type"] == "copper_edge_clearance":
        print(v["description"], [(i["description"][:40], i["pos"]) for i in v["items"]])
