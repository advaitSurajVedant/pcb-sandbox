"""E291: do locked_keys match the segments on the stage boards? informational."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import sexpr
from router.fr_keepout import legalize, lane_ribbon

W = ROOT / "runs/builder/e289/full/srambo/all"
K = lane_ribbon.locked_keys(W / "fr-work")
print("locked keys", len(K))
for st in ("02-import", "03-legalize"):
    t = sexpr.parse_file(W / f"stages/{st}.kicad_pcb")
    have = {legalize.seg_key(c) for c in t}
    print(st, "matched", len(K & have))
t = sexpr.parse_file(W / "stages/02-import.kicad_pcb")
have = {legalize.seg_key(c) for c in t} - {None}
miss = sorted(K - have)[:3]
print("sample missing", miss)
if miss:
    k = miss[0]
    near = [h for h in have if h[0] == k[0] and abs(h[1][0] - k[1][0]) < 0.01 and abs(h[1][1] - k[1][1]) < 0.01]
    print("near", near[:4])
