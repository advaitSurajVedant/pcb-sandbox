"""E194 dry check: which input connections get no label row (neither joined nor in the autopsy open list)."""
import importlib.util, json, sys
from collections import Counter
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
s = importlib.util.spec_from_file_location("e194", root / "scripts/e194_data.py")
M = importlib.util.module_from_spec(s)
s.loader.exec_module(M)
E = M.E
name = sys.argv[1]
w = root / "runs/builder/e194dry/r2/work" / name
bi = E.A.parse_board(w / "input.kicad_pcb")
br = E.A.parse_board(w / "routed.kicad_pcb")
seg = E.A.ratsnest(bi, max_pads=5000)
have = {M.key(json.loads(l)) for l in open(root / "runs/builder/e194dry/r2/rows" / (name + ".jsonl"))}
mk = lambda x: json.dumps([bi["nets"][x[4]], [round(v, 2) for v in x[:2]], [round(v, 2) for v in x[2:4]]])
miss = [x for x in seg if mk(x) not in have]
print(len(seg), len(miss))
print(Counter(bi["nets"][x[4]] for x in miss).most_common(5))
rid = {n: i for i, n in enumerate(br["nets"])}
pidx = {(p[7], round(p[0], 2), round(p[1], 2)) for p in br["pads"] if p[7]}
x = miss[0]
rn = rid.get(bi["nets"][x[4]])
print(rn, (rn, round(x[0], 2), round(x[1], 2)) in pidx, (rn, round(x[2], 2), round(x[3], 2)) in pidx, x[:4])
