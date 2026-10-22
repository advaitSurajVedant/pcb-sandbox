"""pcb-b68j: print why the finisher made 0 paths (per board, trimmed)."""
import json
from pathlib import Path

for d in sorted(Path("runs/builder/pcb-b68j").glob("pcbench__*")):
    j = json.loads((d / "out/finisher.json").read_text())
    print("==", d.name[9:40])
    for k, v in j.items():
        if k in ("line", "before", "after"):
            continue
        print(" ", k, str(v)[:260])
