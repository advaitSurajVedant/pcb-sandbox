import importlib.util, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e167", root / "scripts/e167_data.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
import json
tb = E.train_boards(); out = []
for n in tb:
    p = E.DATA / n / "unrouted.kicad_pcb"
    if p.exists():
        try:
            c = len(E.A.ratsnest(E.A.parse_board(p)))
        except Exception:
            continue
        if c > 400: out.append((n, c))
print(len(tb), sorted(out, key=lambda r: r[1]))
