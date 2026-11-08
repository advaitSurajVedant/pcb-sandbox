import sys,json
sys.path.insert(0,"tools")
from router.learn.viaspot import stage as S
A=S._autopsy()
for n in ("kitspace_PSLab","ponchoeduciaaiot_ponchoeduciaaiot"):
    a=json.load(open("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json"%n))
    b=A.parse_board(a["routed"]); r=A.board_rules(a["input"],None,routed=b)
    from router.finish import grouped_vias as G
    print(n,r,G.effective_clearance(a["routed"],a["input"],r["clearance"]))
