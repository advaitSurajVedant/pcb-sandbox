"""E582: our P0 legality check on every designer reference board of the end-to-end set."""
import json, sys, re
from pathlib import Path
sys.path.insert(0, ".")
from eval import placement
V = Path("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2")
rows = {}
for S in sorted(V.glob("*/place")):
    b = S.parent.name
    ref = Path("data/boards/placement") / b / "reference.kicad_pcb"
    try:
        r = placement.check(S / "input.kicad_pcb", ref, S / "fixed.json")
        rs = [str(x) for x in r["reasons"]]
        rows[b] = {"ok": bool(r["P0_ok"]), "n": len(rs), "reasons": [x[:160] for x in rs[:6]]}
    except Exception as e:
        rows[b] = {"ok": None, "err": str(e)[:200]}
Path("runs/e582").mkdir(exist_ok=True)
Path("runs/e582/p0_designer_all.json").write_text(json.dumps(rows, indent=1))
ok = sum(1 for v in rows.values() if v["ok"])
bad = sum(1 for v in rows.values() if v["ok"] is False)
err = sum(1 for v in rows.values() if v["ok"] is None)
print(json.dumps({"boards": len(rows), "ok": ok, "fail": bad, "err": err}))
