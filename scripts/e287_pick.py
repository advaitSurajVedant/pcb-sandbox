"""E287: pick 6 designers' boards (outside dev-v2/test; as e285_pick) with 50-300 connections. Prints names; writes runs/builder/e287/pick.json."""
import importlib.util, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
names = [n for k in ("train", "val") for n in sp[k] if (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
sz = sorted((((Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").stat().st_size), n) for n in names)
cand = [n for s, n in sz[len(sz) // 3: len(sz) // 3 + 90: 5]]
out = []
for n in cand:
    try:
        b = ap.parse_board(Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb")
        c = len(ap.ratsnest(b, max_pads=5000))
    except Exception:
        continue
    if 50 <= c <= 300:
        out.append((n, c))
    if len(out) == 6:
        break
(ROOT / "runs/builder/e287").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "runs/builder/e287/pick.json", "w"))
print(out)
