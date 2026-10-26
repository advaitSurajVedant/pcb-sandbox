"""E149 step 1: collect runs/builder/e149/s1.json from thr.json and the karabas dry."""
import json
B = "runs/builder/e149/"
t = json.load(open(B + "thr.json"))
d = json.load(open(B + "dry_karabas-nano_karabas-nano-revB.json"))
s = {
    "overlap_check": {"training_boards": t["train_boards"],
                      "four_boards_in_train": [b for b, v in t["boards"].items() if v["in_train"]],
                      "note": "all 4 are excluded_eval in splits.json; same-author boards are out of train too"},
    "threshold": t["threshold"],
    "threshold_rule": "cut where 63% of held-out rows (126 boards, 5015 nets) are predicted one-layer; label rate 0.626, tpr 0.86, tnr 0.754",
    "net_share_at_or_above_threshold_per_board": {b: v["share_ge_thr"] for b, v in t["boards"].items()},
    "legacy_format_note": "PSLab and 120-channel are KiCad 2017 files the tool parser reads as empty; features come from pcbnew re-saves in runs/builder/e149/up/",
    "dry_karabas": {"plan_s": d["plan_s"], "planned_nets": d["take"]["planned_nets"], "taken_back_nets": d["take"]["sel_nets"],
                    "kept_share_nets": d["kept_share_nets"], "planned_connections": d["planned_connections"],
                    "taken_back_conn_share": d["taken_back_conn_share"], "left_before": d["take"]["left"],
                    "left_after_take": d["take"]["left_after"],
                    "note": "plan stage cut at 560 s (55 time fails), informational; no Freerouting run"},
    "code": "arm L in router/fr_keepout/e140_take.py (env PCB_E149_P, PCB_E149_THR), PCB_E140_ARM=L; scripts/e149_probs.py, e149_dry.py, e149_upgrade.py",
    "flag": "120-channel: every net is above the threshold, so nothing is taken back there; karabas takes back 86% of planned connections, more than the 72% arm",
}
json.dump(s, open(B + "s1.json", "w"), indent=1)
print(json.dumps(s["dry_karabas"]))
