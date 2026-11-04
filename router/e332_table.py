"""E332: per-board bundle score table on a scored run (measures only). usage: python -m router.e332_table"""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
EV = Path("runs/eval/fr-keepout@v57-e14-c2/dev-v2-rs2")
SF = Path("runs/structure-freeze/dev-v2-rs2")
AU = Path("runs/autopsy/fr-keepout@v57-e14-c2/dev-v2-rs2")
OUT = Path("runs/builder/e332")
OUT.mkdir(parents=True, exist_ok=True)
rows = []
for d in sorted(p for p in EV.iterdir() if p.is_dir()):
    n = d.name
    inp = d / "s0/input.kicad_pcb"
    rt = d / "s0/routed.kicad_pcb"
    ref = A._designer(Path("."), n) or SF / n / "reference.kicad_pcb"
    if not (inp.exists() and rt.exists() and ref.exists()):
        rows.append({"board": n, "err": "missing"})
        continue
    try:
        r = A.bundles_only(str(inp), str(rt), str(ref))
    except Exception as e:
        rows.append({"board": n, "err": str(e)[:80]})
        continue
    try:
        opens = json.load(open(AU / (n + ".json")))["opens"]
    except Exception:
        opens = None
    json.dump(r, open(OUT / (n + ".bundles.json"), "w"))
    scal = {k: v for k, v in r.items() if not isinstance(v, (list, dict))}
    rows.append({"board": n.replace("pcbench__", ""), "opens": opens, "scalars": scal})
json.dump(rows, open(OUT / "raw.json", "w"), indent=1)
print(len(rows), json.dumps(rows[0])[:700])
