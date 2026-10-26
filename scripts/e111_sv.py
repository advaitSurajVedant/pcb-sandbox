import json
for b in ("PSLab", "karabas-nano", "P8000"):
    d = json.load(open(f"runs/builder/e101/e111/{b}.json"))
    print(b, d["finish"].get("shift_vias"))
