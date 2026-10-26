import json
d = "runs/builder/e125/"
a, b, t = (json.load(open(d + f"eval_{k}.json")) for k in ("ho0", "ho1", "train"))
def comb(k):
    x, y = a[k], b[k]
    n = x["n"] + y["n"]
    return {"n": n, "top40": round((x["top40"] * x["n"] + y["top40"] * y["n"]) / n, 3),
            "top200": round((x["top200"] * x["n"] + y["top200"] * y["n"]) / n, 3),
            "median_rank_halves": [x["median_rank"], y["median_rank"]]}
ho = {k: comb(k) for k in ("net", "rule_pad_line", "rule_nearest_pad")}
loss = json.load(open(d + "loss.json"))
json.dump({"loss_per_epoch": loss["loss_per_epoch"], "epochs": 8, "heldout_boxes": 331, "train_eval_boxes": 150,
           "heldout": ho, "train": t}, open(d + "train.json", "w"), indent=1)
print(json.dumps({"heldout": ho["net"], "plain": ho["rule_pad_line"]["top40"], "train": t["net"]}))
