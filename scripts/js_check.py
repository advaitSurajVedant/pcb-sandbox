"""Informational check of joint-search outputs with eval.metrics.tiers (not the scorer's run).
usage: python3 scripts/js_check.py <outroot> <board_dir_name>:<subdir> ...   (prints one line each)"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from eval import metrics  # noqa: E402

root = sys.argv[1]
for a in sys.argv[2:]:
    b, sub = a.split(":")
    t = metrics.tiers(f"data/boards/{b}/input.kicad_pcb", f"{root}/{sub}/out.kicad_pcb")
    info = json.load(open(f"{root}/{sub}/info.json"))
    print(json.dumps({"board": sub, "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
                      "T3": t["T3_drc_errors"], "unc_legal": t["detail"].get("unconnected_legal"),
                      "sets": info.get("sets_planned"), "s0": info.get("state0_value")}))
