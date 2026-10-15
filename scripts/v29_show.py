import json
from pathlib import Path

rows = json.loads(Path("runs/builder/fr-keepout-v29/table.json").read_text())
for r in rows:
    f = r.get("fr_ripup") or {}
    at = [(a.get("ripped"), a.get("score"), a.get("result"), a.get("kept")) for a in f.get("attempts", [])][:3]
    print(r["board"][9:30], r["route"], "open", r.get("open"), "clean", r.get("clean"), f.get("before"), f.get("after"),
          "kept", f.get("kept"), at, f.get("error"))
