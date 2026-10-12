"""pcb-mh3e: derive scripts/grid_v23_board.py (replay through the router's own gridroute; mode on/off) from grid_x_board.py."""
from pathlib import Path

R = Path(__file__).resolve().parents[1]
s = (R / "scripts/grid_x_board.py").read_text()
subs = [
    ('os.environ["GRIDX"] = sys.argv[6] if len(sys.argv) > 6 else os.environ.get("GRIDX", "")',
     'MODE = sys.argv[6] if len(sys.argv) > 6 else "off"'),
    ('fallback.GRIDROUTE = ROOT / "scripts/gridroute_x.py"', 'fallback.GRID_RULES = MODE == "on"'),
    ('OUT = ROOT / "runs/builder/grid-x"', 'OUT = ROOT / "runs/builder/grid-v23"'),
    ('(os.environ.get("GRIDX") or "stock").replace(",", "+")', 'MODE'),
    ('"gridx": os.environ.get("GRIDX", "")', '"gridx": MODE'),
]
for a, b in subs:
    assert a in s, a
    s = s.replace(a, b)
(R / "scripts/grid_v23_board.py").write_text(s)
print("ok")
