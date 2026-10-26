"""E118: write the lone-net lanes of a run (all nets in one board), real KiCad DRC, new errors vs the input board.
usage: python3 scripts/e118_drc.py m6s8"""
import collections, json, subprocess, sys, shutil
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT))
from router.bundle_core import write
tag = sys.argv[1]
O = ROOT / "runs/builder/e118"
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
rows = json.load(open(O / f"exits_{tag}.json"))
lanes, vias = [], []
for n, r in rows.items():
    if r["laid_alone"] and r["exit_kind"] != "none":
        lanes += r["lanes"]
        vias += [(v[0], v[1], n) for v in r["via_pts"]]
dst = O / f"drc_{tag}.kicad_pcb"
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
write.write_lanes(src, dst, lanes, vias, (0.762, 0.381))


def drc(p):
    out = p.with_suffix(".drc.json")
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(p)],
                   capture_output=True, timeout=500)
    return json.load(open(out))["violations"]


def key(x):
    return (x["type"], tuple(sorted(i.get("description", "") for i in x.get("items", []))))


bf = O / "base.drc.json"
if not bf.exists():
    drc(src)
    shutil.copyfile(src.with_suffix(".drc.json"), bf)
base = json.load(open(bf))["violations"]
v = drc(dst)
b = collections.Counter(key(x) for x in base)
new = [x for x in v if b[key(x)] == 0]
bynet = collections.Counter()
bytype = collections.Counter()
names = set(rows)
for x in new:
    bytype[x["type"]] += 1
    for i in x.get("items", []):
        d = i.get("description", "")
        if "[" in d and d[d.index("[") + 1:d.rindex("]")] in names:
            bynet[d[d.index("[") + 1:d.rindex("]")]] += 1
            break
json.dump({"base": len(base), "after": len(v), "new_by_type": bytype, "new_by_net": bynet,
           "nets_laid": len({ln["net"] for ln in lanes})}, open(O / f"drc_{tag}.json", "w"), indent=1)
print("base", len(base), "after", len(v), "new", len(new), dict(bytype), "nets with new errors", len(bynet), "of", len({ln["net"] for ln in lanes}))
