"""E465 s7: fix arm only (with put-back), 13% budget, local. Then table via e465_s7_tab.py."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router import e465_launch as L
if __name__ == "__main__":
    bud = round(0.13 * json.load(open(R / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]["pcbench__" + L.B]["route_s"])
    r = L.job(("e465", bud, "s7", 0))
    json.dump(r, open(R / "runs/builder/e465/s7_row.json", "w"))
    print(r.get("status"), r.get("opens"), r.get("sbs_pass1"))
