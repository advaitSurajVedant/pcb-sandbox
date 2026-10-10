"""pcb-ho3: count placed.kicad_pcb of v4check with the sha256 of placement-v4's."""
import hashlib
import json
from pathlib import Path

R = Path("runs/builder")
ids = json.load(open("data/manifests/place-v1.json"))["ids"]
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
same = sum(h(R / "placement-rest/v4check" / b / "placed.kicad_pcb") == h(R / "placement-v4" / b / "placed.kicad_pcb") for b in ids)
print(json.dumps({"boards": len(ids), "same_sha": same}))
