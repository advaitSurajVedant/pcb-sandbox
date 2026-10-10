"""pcb-9d1 item 2/3: add the filter's cause and suite screen counts to runs/builder/place-t3-split/summary.json."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
m = json.load(open(R / "data/manifests/place-v1.json"))
ids = {b["id"] for b in m["boards"]}
S = {}
for line in open(R / "runs/builder/c6x/screen.jsonl"):
    r = json.loads(line)
    S[r["board"]] = r
k = [S[i] for i in ids if i in S]
allr = list(S.values())
z = [r for r in allr if r["input_errors"] == 0]
p = R / "runs/builder/place-t3-split/summary.json"
s = json.load(open(p))
s["filter_cause"] = (
    "screen.jsonl input_errors (scripts/c6x_screen.py:41-48) = DRC (drc.run, no rules_from, no severity policy) of the "
    "resaved copper-stripped pcbench unrouted.kicad_pcb, summing error counts only over the 15 COPPER types "
    "(c6x_screen.py:17-20); solder_mask_bridge, malformed_courtyard and courtyards_overlap are not in that set, so they "
    "count in all_errors, not input_errors")
s["candidates_outside_suite"] = ("not measured: no placed-board DRC on file for the candidates not selected "
                                 "(screen all_errors is an unplaced-input DRC, not this)")
s["screen_on_suite"] = {"boards_found": len(k), "all_errors_gt0": sum(r["all_errors"] > 0 for r in k),
                        "input_errors_gt0": sum(r["input_errors"] > 0 for r in k)}
s["screen_all"] = {"boards": len(allr), "input_errors_0": len(z), "of_those_all_errors_gt0": sum(r["all_errors"] > 0 for r in z)}
json.dump(s, open(p, "w"), indent=1)
print(json.dumps({k2: s[k2] for k2 in ("screen_on_suite", "screen_all")}))
