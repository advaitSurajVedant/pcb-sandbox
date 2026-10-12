"""pcb-no12: print per-replay time, added, tried, after for rows of one tag prefix. usage: grid_h_rows.py <board-substring> [tag-substring]"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
for f in sorted((R / "runs/builder/grid-v23b/rows").glob("*.json")):
    if sys.argv[1] not in f.name or (len(sys.argv) > 2 and sys.argv[2] not in f.name):
        continue
    r = json.loads(f.read_text())
    print(r["tag"], r["deadline_s"], [(x["s"], x["added"], x["tried"], x["after"]) for x in r["replays"]])
