import json

O = "runs/builder/e206/"
off = json.load(open(O + "offline.json"))
rows = json.load(open(O + "targets_input_raw.json"))
t = {}
for r in rows:
    s = max(1, r["scored"])
    t[r["board"]] = {"via_opens": r["via_opens"], "scored": r["scored"], "skipped": r["skipped"], "skip_why": r["skip_why"],
                     "model_hits": r["model"], "base_hits": r["base"], "model": round(r["model"] / s, 3), "baseline": round(r["base"] / s, 3)}
pm = sum(r["model"] for r in rows[:2])
pb = sum(r["base"] for r in rows[:2])
pn = sum(r["scored"] for r in rows[:2])
t["pooled_PSLab_120ch"] = {"scored": pn, "model_hits": pm, "base_hits": pb, "model": round(pm / pn, 3), "baseline": round(pb / pn, 3)}
t["aleste_matching"] = ("Not a matching bug: pad/via frames identical (pads match raw to the mm); 20 of 100 via opens skipped because the net has no "
                        "designer via; the rest are long ratsnest pairs whose nearest same-net designer via is 6-70 mm from the pad midpoint, so a "
                        "net-level match cannot hit within 1 mm. Aleste is not a valid hit-rate target; excluded from the gate.")
t["gate"] = "NO-GO: pooled model 3/30 = 10% (<30%), 1.0x-ish baseline 2/30"
off["targets_input"] = t
json.dump(off, open(O + "offline.json", "w"), indent=1)
print(json.dumps(t["pooled_PSLab_120ch"]))
