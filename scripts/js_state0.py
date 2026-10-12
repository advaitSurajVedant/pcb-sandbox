"""Collect step 1's stored state 0 (pin output) per board into runs/builder/js-v3/state0/<board>/ and write
state0.tsv: board, file, sha256, run_s, unconnected (eval.metrics.tiers detail.unconnected_legal).
usage: python3 scripts/js_state0.py   (informational)"""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from eval import metrics  # noqa: E402

BOARDS = ["pcbench__mearm-base-pcb_ServoPCB", "pcbench__deskbot_breakout",
          "pcbench__ThinkerShield_ThinkerShield", "pcbench__nunchuk_rf_hw_NunchukRF_V3"]
root = Path("runs/builder/js-v3")
rows = ["board\tfile\tsha256\trun_s\tunconnected"]
for b in BOARDS:
    src = root / "k1" / b / "js-work" / "s0"
    dst = root / "state0" / b
    if not dst.exists():
        shutil.copytree(src, dst)
    f = dst / "out.kicad_pcb"
    run_s = json.load(open(root / "k1" / b / "info.json"))["state0_s"]
    t = metrics.tiers(f"data/boards/{b}/input.kicad_pcb", str(f))
    rows.append("\t".join([b, str(f), hashlib.sha256(f.read_bytes()).hexdigest(), str(run_s),
                           str(t["detail"].get("unconnected_legal"))]))
(root / "state0.tsv").write_text("\n".join(rows) + "\n")
print("\n".join(r.split("\t")[0][-20:] + " " + r.split("\t")[3] + " " + r.split("\t")[4] for r in rows[1:]))
