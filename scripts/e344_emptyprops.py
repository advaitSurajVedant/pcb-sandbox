from pathlib import Path
r = Path(__file__).resolve().parents[1] / "runs/builder/e344/props"
(r / "search").mkdir(parents=True, exist_ok=True)
for f in (r / "rule").glob("*.json"):
    (r / "search" / f.name).write_text("{}")
print(len(list((r / "search").glob("*.json"))))
