import json
p = "runs/builder/e126/live.json"
d = json.load(open(p))
d["verdict"] = {
    "closed_by_arm": {"plain": {"PSLab": 17, "karabas-nano": 0, "120ch": 19, "total": 36},
                      "learned": {"PSLab": 18, "karabas-nano": 0, "120ch": 14, "total": 32}},
    "kicad_drc_errors_v40_plain_learned": {"PSLab": [8, 33, 33], "karabas-nano": [200, 200, 200], "120ch": [0, 0, 0]},
    "new_errors": "PSLab: +14 clearance +11 hole_clearance (plain) / +13 +12 (learned); others none",
    "partial_score_flat": "0.9292 / 0.9657 / 0.988 in all three arms (rounded); done counts as above",
    "gain": False,
}
json.dump(d, open(p, "w"), indent=1)
