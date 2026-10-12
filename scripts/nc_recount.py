"""pcb-6nsn item 0: boards with open connections under placement-v4 in the two Referee runs of place-v2 (stored files)."""
import hashlib
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
RUNS = {r: R / ("runs/eval/placement-v4-place-v2-e7-%s/place-v2" % r) for r in ("r1", "r2")}
OUT = R / "runs/builder/near-clean"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for b in sorted(p.name for p in RUNS["r1"].iterdir() if p.is_dir()):
        rec = {"board": b}
        for r, d in RUNS.items():
            f = d / b / "routed_drc.json"
            if not f.exists():
                rec[r] = None
                continue
            j = json.load(open(f))
            un = j.get("unconnected_items", [])
            errs = [v for v in j.get("violations", []) if v.get("severity") == "error"]
            rec[r] = {"open": len(un), "errors": len(errs),
                      "nets": [[i["description"] for i in u["items"]] for u in un],
                      "sha": sha(d / b / "placed.kicad_pcb")}
        rows.append(rec)
    sel = [x for x in rows if any(x.get(r) and x[r]["open"] for r in RUNS)]
    json.dump(sel, open(OUT / "recount.json", "w"), indent=1)
    for x in sel:
        same = x["r1"] and x["r2"] and x["r1"]["sha"] == x["r2"]["sha"]
        print(x["board"][:40], [(x[r]["open"], x[r]["errors"]) if x[r] else None for r in RUNS],
              "same_placed" if same else "DIFF")
    print(len(rows), "boards;", len(sel), "with open")


main()
