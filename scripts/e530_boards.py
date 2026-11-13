"""E530 step 1: which dev boards get a stored trunk plan in v69 (data/trunks, keyed by footprint hash)."""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import trunk_fix
plans = {}
for f in sorted((ROOT / "data/trunks").glob("*.json")):
    d = json.loads(f.read_text())
    segs = d.get("segments", [])
    mm = sum(math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]) for s in segs)
    plans[f.stem] = dict(n=len(segs), mm=round(mm) if mm is not None else None, vias=len(d.get("vias", [])),
                         nets=len({s.get("net") for s in segs}), keys=sorted(d)[:8])
rows = []
for b in sorted((ROOT / "data/boards").glob("*/input.kicad_pcb")):
    try:
        k = trunk_fix.board_key(str(b))
    except Exception as e:
        continue
    if k in plans:
        rows.append((b.parent.name, k, plans[k]))
out = ["# E530 trunk boards (v69 stored plans, data/trunks)", ""]
for n, k, p in rows:
    out.append("- %s: data/trunks/%s.json, %s" % (n, k, json.dumps(p)))
out.append("")
out.append("plans without a data/boards match: %s" % [k for k in plans if k not in {r[1] for r in rows}])
d = ROOT / "runs/builder/e530"
d.mkdir(parents=True, exist_ok=True)
(d / "trunk_boards.md").write_text("\n".join(out) + "\n")
print("\n".join(out)[:1800])
