"""pcb-c6x: for each scored board, count footprints with the all-zero uuid in input2 and whether T0 passed -> zero_uuid.json"""
import json
import re
from pathlib import Path

ROOT = Path("runs/builder/c6x")
out = []
for ln in (ROOT / "scored.jsonl").read_text().splitlines():
    r = json.loads(ln)
    txt = (ROOT / "b" / r["board"] / "input2.kicad_pcb").read_text()
    fp = len(re.findall(r"^\t\(footprint ", txt, re.M))
    z = len(re.findall(r"\(uuid \"?00000000-0000-0000-0000-000000000000", txt))
    out.append({"board": r["board"], "fp": fp, "zero_uuid": z, "T0": bool(r["fr"].get("T0")) and bool(r["v19"].get("T0"))})
json.dump(out, open(ROOT / "zero_uuid.json", "w"))
bad = [o for o in out if not o["T0"]]
print(len(bad), "T0-false;", sum(1 for o in bad if o["zero_uuid"] > 1), "with >1 zero uuid;",
      sum(1 for o in out if o["T0"] and o["zero_uuid"] > 1), "T0-ok with >1 zero uuid")
