"""Print DRC violations and unconnected items of a board, one line each (informational helper, pcb-axb)."""
import json
import os
import subprocess
import sys

board = sys.argv[1]
out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "drc.json")
subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors",
                "-o", out, board], capture_output=True)
rep = json.load(open(out))
for key in ("violations", "unconnected_items"):
    for v in rep.get(key, []):
        items = [(i["description"][:40], i.get("pos")) for i in v["items"]][:3]
        print(key[:4], v["type"], v["severity"], v["description"][:80], items)
