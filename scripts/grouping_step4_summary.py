import json
import statistics as st

D = "data/grouping/"
rows = [json.load(open(D + "step4_seed%d.json" % s)) for s in range(3)]
f = [r["model"]["F1"] for r in rows]
m, sd = st.mean(f), st.stdev(f)
base = rows[0]["baselines"]["same_part"]["F1"]
seeds = []
for s, r in enumerate(rows):
    mo = r["model"]
    seeds.append(dict(seed=s, F1=mo["F1"], P=mo["P"], R=mo["R"], thr=mo["threshold"], hold_F1=mo["hold_F1"]))
out = dict(
    seeds=seeds, mean_F1=round(m, 3), sd_F1=round(sd, 3), baselines=rows[0]["baselines"],
    lead_over_same_part=dict(mean=round(m - base, 3), sd=round(sd, 3), holds=bool(m - base > 2 * sd and m - base > 0.02)),
    part_B="not run: features/ hold no pin index; adding it needs a feature re-extract",
    leak_check="pads/parts/net names only; no tracks, vias or zones; labels = step 1 rule")
json.dump(out, open(D + "step4_seeds.json", "w"), indent=1)
print(json.dumps(dict(mean=out["mean_F1"], sd=out["sd_F1"], lead=out["lead_over_same_part"])))
