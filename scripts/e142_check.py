"""usage: e142_check.py <input.kicad_pcb> <board.kicad_pcb>...: tracks off the planned layer and vias on planned nets, per board."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e142_plan
A = e142_plan.A
plan, _ = e142_plan.plan_nets(sys.argv[1])
for f in sys.argv[2:]:
    b = A.parse_board(f); nets = b["nets"]; lay = b["layers"]
    pl = {nets.index(n): l for n, l in plan.items() if n in nets}
    off = sum(1 for t in b["tracks"] if t[6] in pl and lay[t[5]] != pl[t[6]])
    on = sum(1 for t in b["tracks"] if t[6] in pl and lay[t[5]] == pl[t[6]])
    v = sum(1 for x in b["vias"] if x[4] in pl)
    print(Path(f).name, "on", on, "off", off, "vias", v)
