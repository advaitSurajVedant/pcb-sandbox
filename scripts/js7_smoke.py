"""Smoke: real make_variants (pcbnew dump/write + P0) on a stored routed board. usage: js7_smoke.py BOARD_DIR WORKDIR"""
import json
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.search import open_moves as om, place_search as ps  # noqa: E402

d, wd = Path(sys.argv[1]), Path(sys.argv[2])
inp, placed, fx = d / "place/input.kicad_pcb", d / "place/placed.kicad_pcb", d / "place/fixed.json"
t0 = time.time()
vs = om.make_variants(inp, placed, fx, d / "routed.kicad_pcb", wd, lambda p: ps.p0_ok(inp, p, fx))
print(json.dumps({"n": len(vs), "names": [n for n, _ in vs], "s": round(time.time() - t0, 1)}))
