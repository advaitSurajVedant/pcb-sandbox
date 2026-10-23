"""Scorer rows for Horticulture in the 6 stored runs. <=20 lines."""
import json
for v in ("v37-e10", "v40-e11"):
    for r in (1, 2, 3):
        p = f"runs/eval/fr-keepout@{v}-r{r}/dev-v2-rs2/results.jsonl"
        for l in open(p):
            if "Horticulture" in l:
                d = json.loads(l)
                det = d.get("detail", {})
                print(v, r, "clean", d.get("clean"), "unconn", det.get("unconnected_legal"), "T3", d.get("tiers", {}).get("T3_drc_errors"), "keys", sorted(d)[:12] if r == 1 and v == "v37-e10" else "")
