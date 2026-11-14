"""E537: KiCad DRC error types before/after. prints one line per board."""
import json, subprocess, collections
from pathlib import Path
W = Path(__file__).resolve().parents[1] / "runs/builder/e537"
for n in ("routed", "final"):
    o = W / (n + ".drc.json")
    subprocess.run([str(W.parents[2] / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "-o", str(o), str(W / (n + ".kicad_pcb"))], capture_output=True)
    d = json.load(open(o))
    print(n, dict(collections.Counter(v["type"] for v in d["violations"])), "unconn", len(d.get("unconnected_items", [])))
