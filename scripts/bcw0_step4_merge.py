"""pcb-bcw0 step 4: merge part 1 (block/designer) and part 2 (step4_run.json) into runs/builder/pcb-bcw0/step4.json."""
import json
from pathlib import Path

R = Path("runs/builder/pcb-bcw0")
bl = json.load(open(R / "step4_block.json"))
de = json.load(open(R / "step4_designer.json"))
rows = []
for b in bl:
    for x, y in zip(bl[b], de[b]):
        x = dict(x)
        x["board"] = b
        x["designer_join"] = y["designer_join"]
        x["zone_layer"] = y["designer_join"]["zones"]
        x["pads"] = {"a": x.pop("a"), "b": x.pop("b")}
        rows.append(x)
run = json.load(open(R / "step4_run.json")) if (R / "step4_run.json").exists() else []
out = {
    "opens": rows,
    "part2_open_first_ripup": run,
    "exg_zero_attempts_reason": "bundles.compute_sub(ExG) returned 0 bundles (bdata empty, bundle_ripup skipped "
                                "'no bundles'); not a size or time limit, blockers() never ran. Its wire rip-up ran "
                                "(1 attempt, kept 0, time-capped).",
    "scorer_counts_zones": {"answer": "yes", "where": "eval/metrics.py:594 det['zone_refill'] = "
                            "refill.refill_tree(tree, inp, td): zones present in the routed tree are refilled, "
                            "connectivity uses the fill"},
    "starter_has_zones": "no: input.kicad_pcb of mppt-2420-hc and pwm-2420-lus has 0 zone entries (designer raw.kicad_pcb "
                         "has 38 and 21); our routed output has 0",
    "majority_cause": "5 of 6 opens (all but pwm +3V3): the designer joined the net with a pour (GND Bottom, +3V3 on "
                      "layer 3V3) that the starter board lacks. We must route copper through a QFP pin field (U1/U2) "
                      "blocked by other nets' pads and single wires; no bundle in the way. Fix (a) is not allowed "
                      "(no starter zone); (b) single-wire rip-up with the open routed first was tried.",
}
json.dump(out, open(R / "step4.json", "w"), indent=1)
print(len(rows), "opens;", len(run), "part2 rows")
