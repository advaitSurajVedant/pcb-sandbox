"""E253 extra columns (informational).
usage: python3 scripts/e253_graft.py <arm dir>   (needs input.kicad_pcb; out.kicad_pcb optional)
Prints JSON: graft_done_in_input (connections joined in input), grafted_tracks, grafted_tracks_kept (same layer,
same ends) in out, done_in_out, and Freerouting violations at pass 1 from fr-work/freerouting.log."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
d = Path(sys.argv[1])
tmp = Path(os.environ.get("TMPDIR", tempfile.gettempdir()))


def done(board):
    j = tmp / "e253_g.json"
    subprocess.run(["python3", "tools/autopsy.py", "board", str(board), "--input", str(d / "input.kicad_pcb"),
                    "--json", str(j)], cwd=ROOT, capture_output=True)
    a = json.load(open(j))
    return 361 - a["opens"]  # 361 = open items of the start board (step1.md); joined = 361 - opens


def segs(p):
    t = open(p).read()
    out = set()
    for m in re.finditer(r"\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)[^()]*(?:\([^()]*\)\s*)*?\(layer \"?([\w.]+)\"?\)", t):
        x1, y1, x2, y2 = (round(float(v), 3) for v in m.groups()[:4])
        out.add((tuple(sorted([(x1, y1), (x2, y2)])), m.group(5)))
    return out


r = {"graft_done_in_input": done(d / "input.kicad_pcb")}
si = segs(d / "input.kicad_pcb")
r["grafted_tracks"] = len(si)
if (d / "out.kicad_pcb").exists():
    r["grafted_tracks_kept"] = len(si & segs(d / "out.kicad_pcb"))
    r["done_in_out"] = done(d / "out.kicad_pcb")
log = d / "fr-work/freerouting.log"
if log.exists():
    m = re.search(r"pass #1 .*?\((\d+) unrouted and (\d+) violations", log.read_text())
    if m:
        r["fr_pass1_unrouted"], r["fr_pass1_violations"] = int(m[1]), int(m[2])
print(json.dumps(r))
