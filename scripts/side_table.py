"""pcb-6ba step 1: side table of the v1 pad conflicts (from runs/builder/placement-v1/pad_check.jsonl).
Writes runs/builder/placement-v2/side_table.txt, prints the file's first 12 lines."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
out = []
for line in open(R / "runs/builder/placement-v1/pad_check.jsonl"):
    r = json.loads(line)
    if not r["conflicts"]:
        continue
    kinds = {}
    for p in r["pairs"]:
        k = (p["type"], p["side_a"] + p["side_b"], "TH" if p["th_a"] or p["th_b"] else "smd")
        kinds.setdefault(k, []).append(f"{p['a']}/{p['b']}")
    out.append(f"{r['board']} ({r['conflicts']})")
    for (t, s, h), v in sorted(kinds.items()):
        out.append(f"   {t:15s} sides {s} {h:3s} n={len(v):2d} " + " ".join(v[:8]))
Path(R / "runs/builder/placement-v2/side_table.txt").write_text("\n".join(out) + "\n")
print("\n".join(out[:12]))
