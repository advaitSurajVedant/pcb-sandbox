"""pick the fast-loop boards: clean in all 3 v40 e11 runs; print 2 slowest + 3 more by runtime."""
import json
from pathlib import Path
runs = []
for r in (1, 2, 3):
    rows = {}
    for ln in Path(f"runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/results.jsonl").read_text().splitlines():
        j = json.loads(ln)
        rows[j.get("board") or j.get("id")] = j
    runs.append(rows)
print(len(runs[0]), list(runs[0].values())[0].keys())
