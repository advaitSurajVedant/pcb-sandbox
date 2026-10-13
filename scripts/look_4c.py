import csv, json, collections
from pathlib import Path
rows = [r for r in csv.DictReader(open("runs/referee/pcb-bwt0/limits.tsv"), delimiter="\t") if r["suite"] == "place-v2"]
print(len(rows), collections.Counter(r["direction"] for r in rows), sum(int(r["under_min"]) for r in rows))
nav = [r for r in rows if r["board"] == "NavigationThing_NavigationThing"]
print(len(nav), nav[0])
B = Path("runs/eval/placement-v4-place-v2-e7-r1/place-v2")
p = json.loads((B / "NavigationThing_NavigationThing/placed.kicad_pro").read_text())
ns = p["net_settings"]
print([(c["name"], c["track_width"]) for c in ns["classes"]], (ns.get("netclass_patterns") or [])[:3])
print(p.get("board", {}).get("design_settings", {}).get("rules", {}).get("min_track_width"))
l = (B / "rows.jsonl").read_text().splitlines()[0]
print(l[:900])
