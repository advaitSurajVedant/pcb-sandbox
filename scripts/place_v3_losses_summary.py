"""pcb-3wt: summary.json from runs/builder/place-v3-losses/{lost,boards}.jsonl (prints one line)."""
import collections
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "runs/builder/place-v3-losses"
rows = [json.loads(x) for x in open(D / "lost.jsonl")]
bds = [json.loads(x) for x in open(D / "boards.jsonl")]
mech = collections.Counter(r["mechanism"] for r in rows)
ref = collections.Counter(r["mechanism"] for r in rows if r["connected_on_reference"])
per = {}
for b in bds:
    per[b["board"]] = {
        "lost": b["lost"], "classes": b["classes"], "mechanisms": b["mechanisms"], "fr_stage_s": b["fr_stage_s"],
        "fr_final_unrouted": b["fr_final_unrouted"], "fr_timeout": b["fr_timeout"], "pass_tail": b["pass_tail"],
        "scorer_unconnected_legal": b["scorer_unconnected_legal"],
        "lost_rows_equal_scorer": b["lost"] == b["scorer_unconnected_legal"],
        "ref_unconnected": b["ref_unconnected"]}
out = {
    "informational": True,
    "boards_used": [b["board"] for b in bds],
    "source": "stored routed boards runs/builder/placement-v3/routed (v19, 300 s, seed 0); control runs/builder/pl/routed",
    "totals": {"lost": len(rows), "classes": dict(collections.Counter(r["class"] for r in rows)),
               "mechanisms": dict(mech)},
    "top_clusters": [{"mechanism": m, "n": n, "connected_on_reference": ref[m]} for m, n in mech.most_common(2)],
    "per_board": per,
    "thresholds": {"m1": "all 4 axis directions on every pad layer have a free gap < track+2*clearance to another-net pad box"
                         " (courtyards NOT used; default netclass track_width/clearance from the input .kicad_pro)",
                   "m2": "both layers: other-net copper within track/2+clearance of the straight a-b centre line (0.1 mm samples),"
                         " and no 0.25 mm-spaced point in the corridor (3 offsets) with via_d/2+clearance free on both layers",
                   "m3": "freerouting.log: stage ended with timeout AND unrouted at last pass < at the pass before",
                   "m4": "class D", "m5": "rest"},
    "class_def": {"D": "unconnected only after the scorer's pruning (not in the raw DRC); P: not D, exactly one pad end touches"
                       " copper of its net; U: rest (in raw DRC, 0 or 2 ends with copper)"},
}
(D / "summary.json").write_text(json.dumps(out, indent=1))
print(json.dumps({"totals": out["totals"], "clusters": out["top_clusters"]}))
