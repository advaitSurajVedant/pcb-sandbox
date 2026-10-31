"""E274 part A: why legalize removes ribbon segments. usage: e274_reasons.py <board dir name>"""
import sys, json, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import e266_split as S
from router.fr_keepout import legalize as L
ap = S.ap
d = ROOT / "runs/builder/e274" / sys.argv[1] / "on"
imp = next((d / "stages").glob("*import*.kicad_pcb"))
inp = d / "fr-work/input.kicad_pcb"
if not inp.exists(): inp = d / "input.kicad_pcb"
rib = [t for t in ap.parse_board(d / "stages/01-ribbons.kicad_pcb")["tracks"] if (t[2]-t[0])**2+(t[3]-t[1])**2 > 4]
r = L.drc.run(imp, rules_from=inp, severity_overrides=L.metrics.POLICY, return_report=True)
tree = L.sexpr.parse_file(imp); base = L._uuids(L.sexpr.parse_file(inp)); routed = L._uuids(tree) - base
bad = L.offenders(r["report"], routed)
cnt = collections.Counter(); 
for v in r["report"]["violations"]:
    if v.get("type") not in L.CONFLICT_TYPES: continue
    its = v.get("items") or []
    descs = [(i.get("description") or "").split(" ")[0] for i in its]
    if any(i["uuid"] in bad for i in its):
        cnt[(v["type"], tuple(sorted(descs)))] += 1
print(len(bad), "offenders total")
for k, n in cnt.most_common(12): print(n, k)
