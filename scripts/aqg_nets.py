"""pcb-aqg: routable_nets by eval.suites.build.stats on input.kicad_pcb vs manifest, for a few lines (informational)."""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
from eval import sexpr
from eval.suites import build

L = [json.loads(x) for x in open("data/manifest.jsonl")]
n = 0
for x in L:
    if "routable_nets" in x and x.get("role") and n < 6:
        p = Path("data/boards") / x["id"] / "input.kicad_pcb"
        if p.exists():
            print(x["id"], x["routable_nets"], build.stats(sexpr.parse_file(p))["nets"])
            n += 1
