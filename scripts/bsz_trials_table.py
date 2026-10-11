"""pcb-bsz step 1: runs/builder/placement-v5-motor/trials.tsv, one row per routing, from TRIAL/place.json + routes.jsonl."""
import json
from pathlib import Path

D = Path("runs/builder/placement-v5-motor")
cols = ["trial", "flags", "sha256", "P0", "place_s", "rung", "U2_edge", "U3-U2", "P9-U2", "R17-U6", "R18-U6", "hpwl",
        "run", "wall_s", "fr_unrouted", "open", "T3", "T1", "deleted_copper", "load"]
out = ["\t".join(cols)]
means: dict = {}
for ln in open(D / "routes.jsonl"):
    r = json.loads(ln)
    p = json.load(open(D / r["trial"] / "place.json"))
    row = [r["trial"], p["flags"], p["sha"][:16], p["p0"], p.get("place_s", ""), p.get("rung", ""), p["U2_edge"],
           p["U3-U2"], p["P9-U2"], p["R17-U6"], p["R18-U6"], p["hpwl"], r["run"], r["wall_s"], r["fr_unrouted"],
           r["open"], r["T3"], r["T1"], r["deleted"], r["load"]]
    out.append("\t".join(map(str, row)))
    means.setdefault(r["trial"], []).append(r["open"])
(D / "trials.tsv").write_text("\n".join(out) + "\n")
print(json.dumps({t: v for t, v in means.items()}))
