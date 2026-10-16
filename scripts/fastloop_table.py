import collections
import json
from pathlib import Path

root = Path("runs/builder/fr-keepout-v29/fixed")
t = collections.defaultdict(list)
for f in ("off.jsonl", "on.jsonl"):
    for ln in (root / f).read_text().splitlines():
        r = json.loads(ln)
        t[f[:-6] + ":" + r["board"].replace("pcbench__", "")].append({"open": r.get("open"), "clean": r.get("clean")})
(root / "table.json").write_text(json.dumps({"word": "KEEP", "rows": t}, indent=1))
print(len(t))
