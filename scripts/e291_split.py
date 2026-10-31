"""E291 part A: split legalize pass-1 violations on srambo 02-import (--lane-keep) by item class. informational."""
import sys, json, collections, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, sexpr, geom, metrics
from router.fr_keepout import legalize

W = ROOT / "runs/builder/e289/full/srambo/all"
inp = W / "input.kicad_pcb"
brd = W / "stages/02-import.kicad_pcb"
lanes = json.load(open(W / "fr-work/lanes.json"))
LK = set()
for l in lanes:
    p = l["pts"]
    for a, b in zip(p, p[1:]):
        pa, pb = (round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))
        LK.add((min(pa, pb), max(pa, pb)))
tree = sexpr.parse_file(brd)
base = legalize._uuids(sexpr.parse_file(inp))
info = {}
for c in tree:
    u = geom.uuid_of(c)
    if not u:
        continue
    k = legalize.seg_key(c)
    ln = 0.0
    if k:
        (x1, y1), (x2, y2) = k[1], k[2]
        ln = math.hypot(x2 - x1, y2 - y1)
    lane = bool(k and (k[1], k[2]) in LK)
    info[u] = ("input" if u in base else "lane" if lane else "fr", ln, sexpr.head(c))
r = drc.run(brd, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
cls = collections.Counter()
mm = collections.defaultdict(float)
seen = set()
for v in r["report"]["violations"]:
    if v.get("type") not in legalize.CONFLICT_TYPES or drc._is_excluded(v):
        continue
    items = [info.get(it.get("uuid"), ("pad/other", 0, "?")) for it in v.get("items") or []]
    key = v["type"] + ":" + "+".join(sorted(i[0] for i in items))
    cls[key] += 1
    for it in v.get("items") or []:
        i = info.get(it.get("uuid"))
        if i and i[0] == "lane" and (key, it["uuid"]) not in seen:
            seen.add((key, it["uuid"]))
            mm[key] += i[1]
out = {k: {"n": n, "lane_mm": round(mm[k], 1)} for k, n in cls.most_common()}
(ROOT / "runs/builder/e291").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e291/split.json").write_text(json.dumps(out, indent=1))
for k, v in list(out.items())[:15]:
    print(k, v)
