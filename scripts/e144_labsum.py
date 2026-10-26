import json
R = json.load(open("runs/builder/e144/label.json"))
err = [r for r in R if "error" in r]
R = [r for r in R if "error" not in r]
bands = {"0-50": (0, 50), "50-150": (50, 150), "150-400": (150, 400), "400+": (400, 10 ** 9)}
K = ("universe", "pos", "new_pred", "new_tp", "old_pred", "old_tp", "pos_missed_size2", "pos_missed_crosser")
out = {"errors": len(err)}
for name, (lo, hi) in [("all", (0, 10 ** 9))] + list(bands.items()):
    s = {k: sum(r[k] for r in R if lo <= r["conns"] < hi) for k in K}
    s["boards"] = sum(1 for r in R if lo <= r["conns"] < hi)
    s["new_prec"] = round(s["new_tp"] / max(1, s["new_pred"]), 3)
    s["new_rec"] = round(s["new_tp"] / max(1, s["pos"]), 3)
    s["old_prec"] = round(s["old_tp"] / max(1, s["old_pred"]), 3)
    s["old_rec"] = round(s["old_tp"] / max(1, s["pos"]), 3)
    s["base_rate"] = round(s["pos"] / max(1, s["universe"]), 3)
    out[name] = s
json.dump(out, open("runs/builder/e144/label_summary.json", "w"), indent=1)
for k in ("all",) + tuple(bands):
    print(k, {x: out[k][x] for x in ("boards", "universe", "pos", "base_rate", "new_prec", "new_rec", "old_prec", "old_rec", "pos_missed_size2", "pos_missed_crosser")})
