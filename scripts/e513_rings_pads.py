import json
import sys
sys.path.insert(0, ".")
from router.fr_keepout import rules
from eval import sexpr
inp = "runs/builder/e513/work/s0-rings-mppt-2420-hc_mppt-2420-hc/input.kicad_pcb"
dsn = open("runs/builder/e513/dry/mppt-rings/fr-work/board.dsn").read()
tree = sexpr.parse_file(inp)
items, info = rules.pad_clearance_items(tree, rules.default_clearance_um(dsn), {"F.Cu": "F.Cu", "B.Cu": "B.Cu"}, 300)
print(json.dumps(info, default=str)[:700])
print(str(items)[:900])
