"""pcb-1kwl item 3 (informational): copper items deleted per stage (legalize, starved, legalize2) on the boards of
stage.tsv with deleted_a > 0, from router.log; DRC types of the route's stored routed_drc.json (the final board, not
the deleted items). Nothing is run. Writes runs/builder/pv2-budget-time/item3.tsv."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder"
OUT = B / "pv2-budget-time/item3.tsv"
SETS = {"pool31": B / "pool-v2-route", "b6": B / "pool-v2-b6/v4"}


def main():
    st = list(csv.DictReader(open(ROOT / "runs/lead/plan-053748/stage.tsv"), delimiter="\t"))
    setof = {r["board"]: r["set"] for r in csv.DictReader(open(B / "pool-open-stage/table.tsv"), delimiter="\t")}
    rows = []
    for r in st:
        if int(r["deleted_a"]) <= 0:
            continue
        d = SETS[setof[r["board"]]] / r["board"] / "wd"
        out = {"board": r["board"], "deleted_a": r["deleted_a"]}
        try:
            info = json.loads((d / "router.log").read_text().split("\n")[0])
            for k in ("legalize", "starved", "legalize2"):
                v = info.get(k)
                out[k] = v.get("deleted") if isinstance(v, dict) else "absent"
            out["legalize_errors_per_pass"] = ",".join(str(h.get("errors")) for h in (info.get("legalize") or {}).get("history", []))
        except (OSError, ValueError) as e:
            out["note"] = "router.log: %s" % type(e).__name__
        try:
            drc = json.loads((d / "routed_drc.json").read_text())
            c = Counter(v.get("type", "?") for v in drc.get("violations", []))
            c["unconnected"] = len(drc.get("unconnected_items", []))
            out["final_drc_by_type"] = ";".join("%s=%d" % kv for kv in sorted(c.items()))
        except (OSError, ValueError):
            out["final_drc_by_type"] = "not in the stored record"
        rows.append(out)
    cols = ["board", "deleted_a", "legalize", "starved", "legalize2", "legalize_errors_per_pass", "final_drc_by_type", "note"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", restval="")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "boards ->", OUT)


if __name__ == "__main__":
    main()
