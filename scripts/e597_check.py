import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e597_loop_launch as E
from router import e589_launch as L

out = ROOT / "runs/e597loop-dry2"
out.mkdir(parents=True, exist_ok=True)
L.OUT = out
mode = sys.argv[1]
for key, board in E.BOARDS.items():
    rec = ROOT / "runs/e595-repair/out" / board / "placed.kicad_pcb"
    if mode == "route" and key == "usb":
        r = E.route(board, "RECORD", 0, rec.parent, "free", out, 20)
        print(json.dumps({"sha": r["layout_sha"], "file_sha": E.sha(rec), "opens": r["opens"], "route_s": r["route_s"]}))
    if mode == "diff":
        own = out / "arms" / board / "OWN-state0" / "placed.kicad_pcb"
        if not own.is_file():
            L.build_layout(board, "OWN", "state0", {})
        a = L.poses(rec.read_text())
        b = L.poses(own.read_text())
        moved = [r for r in a if r in b and (abs(a[r][0] - b[r][0]) > 0.01 or abs(a[r][1] - b[r][1]) > 0.01)]
        print(json.dumps({"board": board, "sha_rec": E.sha(rec), "sha_own": E.sha(own), "parts": len(a), "moved": len(moved)}))
