"""E287 step 3 A+B: connection counts over the train+val pool; pick 6 boards with 300-1500 connections spread by size."""
import importlib.util, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
P = Path.home() / "pcb-data/pcbench"
names = [n for k in ("train", "val") for n in sp[k] if (P / n / "unrouted.kicad_pcb").exists()]
sizes = {}
for n in names:
    try:
        sizes[n] = len(ap.ratsnest(ap.parse_board(P / n / "unrouted.kicad_pcb"), max_pads=5000))
    except Exception:
        sizes[n] = None
ok = {n: c for n, c in sizes.items() if c is not None}
big = sorted(((c, n) for n, c in ok.items() if c >= 300))
mid = [(c, n) for c, n in big if c <= 1500]
pick = [mid[int(i * (len(mid) - 1) / 5)] for i in range(6)] if len(mid) >= 6 else mid
out = {"pool": len(names), "counted": len(ok), "ge300": len(big), "ge300_le1500": len(mid), "pick": [[n, c] for c, n in pick]}
(ROOT / "runs/builder/e287").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "runs/builder/e287/pool_sizes.json", "w"))
json.dump(sizes, open(ROOT / "runs/builder/e287/pool_all.json", "w"))
print(out)
