"""pcb-w2nj helper: print deleted groups of detail-<run>.json and the table rows (<= 20 lines)."""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "runs/builder/led-open"
rn = sys.argv[1] if len(sys.argv) > 1 else "r2"
d = json.load(open(D / ("detail-%s.json" % rn)))
for g in d["deleted_groups"]:
    print(g["net"], g["n"], [(t, o[:1]) for t, o in g["errors"]][:4])
for ln in open(D / "table.tsv").read().splitlines()[1:]:
    c = ln.split("\t")
    if c[0] == rn:
        print(c[1], "|", c[2][:60], "|", c[3][:6], c[4], c[5][:50])
