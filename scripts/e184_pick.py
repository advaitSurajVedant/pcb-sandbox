"""E184 s2a: train-split boards with 1000+ connections (not dev-v2/place-v2). Prints name, conns, e14 budget (6 s/conn, 600..14400)."""
import importlib.util, json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e167", root / "scripts/e167_data.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
rows = []
for name in E.train_boards():
    p = E.DATA / name / "unrouted.kicad_pcb"
    if not p.exists():
        continue
    try:
        c = len(E.A.ratsnest(E.A.parse_board(p)))
    except Exception:
        continue
    if c >= 1000:
        rows.append((name, c, int(min(14400, max(600, 6 * c)))))
rows.sort(key=lambda r: r[1])
json.dump(rows, open(root / "runs/builder/e184/big_candidates.json", "w"))
for r in rows:
    print(r)
