"""pcb-msfx: from runs/builder/pool-v2-cands/rows.json write data/manifests/place-v2-candidates.json and
runs/builder/pool-v2-cands/summary.json (informational)."""
import json
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
O = R / "runs/builder/pool-v2-cands"
rows = json.load(open(O / "rows.json"))
by = {r["board"]: r for r in rows}
A = {r["board"] for r in rows if r["rule_A"]}
B = {r["board"] for r in rows if r["rule_B"]}
kA = sorted(r["board"] for r in rows if r["kept_A"])
kB = sorted(r["board"] for r in rows if r["kept_B"])
FIELDS = ["repository", "author", "footprints", "fixed", "copper_layers", "in_dev", "author_in_dev"]


def mf(b):
    r = by[b]
    d = {"id": b}
    d.update({k: r[k] for k in FIELDS})
    d["free"] = r["footprints"] - r["fixed"]
    d.update({"rule_A": r["rule_A"], "rule_B": r["rule_B"]})
    return d


def stats(ids):
    rs = [by[i] for i in ids]
    return {"n": len(rs), "ref_p0_yes": sum(r["ref_p0"] == "yes" for r in rs),
            "grid_pack_status": dict(Counter(("ok" if r["grid_pack_status"] == "ok" else
                                              "no fit" if str(r["grid_pack_status"]).startswith("no fit") else
                                              "not run" if r["grid_pack_status"] in ("not run", "None", None) else
                                              "other") for r in rs)),
            "in_dev_or_author_in_dev": sum(bool(r["in_dev"] or r["author_in_dev"]) for r in rs)}


lead = {x["board"]: x for x in json.load(open(R / "runs/lead/plan-111056/intr.json"))}
diff = []
for r in rows:
    if r["class"] == "INPUT ITEMS":
        li = lead[r["board"]]
        if (li["intrinsic"] > 0) != (r["intrinsic_items"] > 0) or li["intrinsic"] != r["intrinsic_items"]:
            diff.append({"board": r["board"], "lead_intrinsic": li["intrinsic"], "lead_placement": li["placement"],
                         "mine_intrinsic": r["intrinsic_items"], "mine_placement": r["placement_items"]})
ii = [r for r in rows if r["class"] == "INPUT ITEMS"]
nr = [r for r in rows if r["placer"] == "no room"]
S = {
    "note": "informational; no routing, no placer run; placement-v4 stored placements and grid packing only",
    "counts": {"rule_A": len(A), "rule_B": len(B), "kept_A": len(kA), "kept_B": len(kB)},
    "B_not_A": [{"board": b, "class": by[b]["class"], "placement_types": by[b]["placement_types"],
                 "intrinsic_items": by[b]["intrinsic_items"], "placement_items": by[b]["placement_items"]}
                for b in sorted(B - A)],
    "A_not_B": [{"board": b, "why": {k: by[b][k] for k in ("outline_closed", "free_parts", "has_split",
                                                          "intrinsic_items", "legal_known")}}
                for b in sorted(A - B)],
    "kept_A": stats(kA), "kept_B": stats(kB),
    "no_room_boards": {r["board"]: r["grid_pack_status"] for r in nr},
    "no_room_by_status": dict(Counter(("ok" if r["grid_pack_status"] == "ok" else "no fit")
                                      for r in nr)),
    "input_items_split": {"n": len(ii), "mine_intrinsic_gt0": sum(r["intrinsic_items"] > 0 for r in ii),
                          "mine_intrinsic_0": sum(r["intrinsic_items"] == 0 for r in ii),
                          "lead_intrinsic_gt0": sum(lead[r["board"]]["intrinsic"] > 0 for r in ii),
                          "lead_intrinsic_0": sum(lead[r["board"]]["intrinsic"] == 0 for r in ii),
                          "boards_that_differ": diff},
    "unmapped_total": sum(r["unmapped"] for r in rows),
    "item_uuids_total": sum(r["item_uuids"] for r in rows),
}
json.dump(S, open(O / "summary.json", "w"), indent=1)
ids = sorted(set(kA) | set(kB))
man = {"name": "place-v2-candidates",
       "note": "candidates only; no suite is official before the Referee's request is accepted",
       "rules": {"A": "placement-v4 places the board with no counted DRC item (class CAN BE CLEAN); one board per "
                      "source repository, repositories already in place-v1 left out, kept by more footprints",
                 "B": "outline closes AND free parts >= 3 AND a placed board exists (placement-v4, or grid packing "
                      "for no-room boards) AND no counted DRC item involving only fixed parts or a single part "
                      "AND a P0-passing placement known from files; same repository rule as A"},
       "ids_A": kA, "ids_B": kB,
       "counts": S["counts"], "boards": [mf(b) for b in ids]}
json.dump(man, open(R / "data/manifests/place-v2-candidates.json", "w"), indent=1)
print(json.dumps({"counts": S["counts"], "B_not_A": len(S["B_not_A"]), "A_not_B": len(S["A_not_B"]),
                  "kept_B": S["kept_B"], "kept_A": S["kept_A"], "differ": len(diff),
                  "split": {k: v for k, v in S["input_items_split"].items() if k != "boards_that_differ"},
                  "no_room": S["no_room_by_status"]}))
