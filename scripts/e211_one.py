"""E211: one board -> json of bundle rows. usage: e211_one.py <name>"""
import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
n = sys.argv[1]
inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
r = A.bundles_only(inp, designer_path="runs/fixtures/%s/raw.kicad_pcb" % n)
out = Path("runs/builder/e211"); out.mkdir(parents=True, exist_ok=True)
(out / (n + ".json")).write_text(json.dumps(r))
print(json.dumps({k: v for k, v in r.items() if k != "list"})[:600])
if r.get("list"):
    print(json.dumps(r["list"][0])[:600])
