"""E305: classify the round-0 shorts of karabas 02-import by pair. -> runs/builder/e305/table.json, <=20 lines"""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr
D = ROOT / "runs/builder/e299b/karabas"
O = ROOT / "runs/builder/e305"; O.mkdir(parents=True, exist_ok=True)
inp = D / "input.kicad_pcb"
def uu(p): return {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(p)) if geom.uuid_of(c)}
base = uu(inp)
from router.fr_keepout.legalize import seg_key
def keys(p, skip):
    return {seg_key(c) for c in sexpr.parse_file(p) if seg_key(c) and geom.uuid_of(c) not in skip}
rkeys = keys(D / "stages/01-ribbons.kicad_pcb", base)
ikeys = keys(inp, set())
rib = set()
imp = D / "stages/02-import.kicad_pcb"
t = sexpr.parse_file(imp); nm = geom.netmap(t)
info = {}
for c in geom.copper(t):
    u = geom.uuid_of(c)
    k = seg_key(c)
    if u: info[u] = (geom.net_of(c, nm), k in rkeys, u in base or k in ikeys)
r = drc.run(imp, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
cnt = collections.Counter(); ex = collections.Counter()
for v in r["report"]["violations"]:
    if v.get("type") != "shorting_items": continue
    its = [i["uuid"] for i in v["items"] if i.get("uuid") in info]
    ks = []
    for u in its:
        n, lane, b = info[u]; ks.append("lane" if lane else ("input" if b else "FR"))
    nets = {info[u][0] for u in its}
    cnt[("-".join(sorted(ks)), "samenet" if len(nets)==1 else "othernet")] += 1
    if "lane" in ks and len(nets)==1: ex[next(iter(nets))] += 1
    if "lane" in ks and len(nets)>1: ex["O:"+"|".join(sorted(map(str,nets)))]+=1
print(r["errors"], r["shorts"])
for k, n in cnt.items(): print(k, n)
print(ex.most_common(6))
json.dump({str(k): n for k, n in cnt.items()}, open(O/"table.json","w"))
print("-- all conflict types by pair/net")
c2 = collections.Counter()
from router.fr_keepout.legalize import CONFLICT_TYPES
for v in r["report"]["violations"]:
    if v.get("type") not in CONFLICT_TYPES or drc._is_excluded(v): continue
    its = [i["uuid"] for i in v["items"] if i.get("uuid") in info]
    ks = sorted("lane" if info[u][1] else ("input" if info[u][2] else "FR") for u in its)
    nets = {info[u][0] for u in its}
    c2[(v["type"], "-".join(ks), "same" if len(nets)==1 else "other")] += 1
for k, n in c2.most_common(14): print(k, n)
